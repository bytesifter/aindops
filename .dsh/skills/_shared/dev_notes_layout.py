#!/usr/bin/env python3
"""迭代层（dev-notes）布局与三件套模板判据的共享实现。

单一权威分工：
- 三件套的**结构**以 `templates/dev-notes/*.md` 的列为准（本模块只解析，不定义小节）；
- 三件套的**落点**以 `norms/core/AGENTS-docs.md` §1.8 为准（迭代目录 `dev-notes/feature/YYYY.MM.DD-<feat_dir>`，
  顶层动作分类学：迭代收进 `feature/`，每类动作一个目录、每次动作一个子目录）；
- 本模块供门禁（`worktree_merge_check.py`）与契约测试共用，避免两份解析实现漂移。

模板三段契约（见模板自身说明）：
1. fence 外说明与规则，不参与判据；
2. 顶层 `markdown` / 4 反引号 `markdown` fence 内的骨架，判据只取骨架的二级标题；
3. `<占位>` 角括号表示未填——某节去掉纯占位行后为空即判该节未填。
"""
import re
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates" / "dev-notes"

# 三件套文件名（迭代目录内固定名）：requirements / design / test-plan
DOC_FILES = (
    ("requirements", "requirements.md"),
    ("design", "design.md"),
    ("test-plan", "test-plan.md"),
)

# 迭代目录基路径（AGENTS-docs.md §1.8 顶层动作分类学）：迭代动作收进 `dev-notes/feature/`
ITER_BASE = ("dev-notes", "feature")

# 迭代目录名 `<YYYY.MM.DD>-<feat_dir>`；前缀是受理日批次，不是发布版本
_ITER_RE = re.compile(r"^(?P<batch>\d{4}\.\d{2}\.\d{2})-(?P<feat>.+)$")

# 迭代 README.md 页脚形态声明（AGENTS-docs.md §1.8「纯文档迭代豁免」）：`**形态**：纯文档`；
# 只认「纯文档」为有效豁免声明，其他取值由调用方判未知（fail-closed）
RE_FOOTER_FORM = re.compile(r"\*\*形态\*\*\s*[：:]\s*(\S+)")
FORM_PURE_DOC = "纯文档"

# 页脚 `**change 清单**` 的合法分隔符闭集（AGENTS-docs.md §1.8「逗号分隔」）：
# 半角逗号 / 全角逗号 / 顿号。`/` 与 `|` 是**非法**分隔符（会把一个名字切成两个解读），
# 由 split_change_list 显式拒绝（change unify-change-list-separator，F-150）。
RE_CHANGE_LIST_SEP = re.compile(r"[,，、]")
CHANGE_LIST_SEP_HINT = "逗号（`,` / `，`）或顿号（`、`）"

# 骨架 fence：`markdown` 或 4 反引号 `markdown`（骨架内含 test-stances 时必须用 4）
_OPEN_RE = re.compile(r"^(`{3,})markdown$")

_PLACEHOLDER_RE = re.compile(r"<[^<>]*>")
# 行内非内容修饰：列表符 / 表格线 / 粗体星号 / 冒号 / 常见标点与空白
_NOISE_RE = re.compile(r"[ \t>*|:$`~\-—…、，。；;()（）\[\]{}.]+")
# 只剩序号 / 标签（如 R-1、D1、YYYY.MM.DD）而无正文：视同占位（槽位标识不是内容）
_SLOT_RE = re.compile(r"^[A-Za-z0-9_./-]+$")
# 表格分隔行（`|---|---|`）
_TABLE_SEP_RE = re.compile(r"^\|(\s*:?-{2,}\s*\|)+\s*$")


def iter_dir_name(batch, feat_dir):
    """迭代目录名 = `<YYYY.MM.DD>-<feat_dir>`。"""
    return f"{batch}-{feat_dir}"


def split_change_list(raw):
    """切分迭代页脚 `**change 清单**`：返回 `(items, error)`（单一实现，F-150）。

    闭集 `,` / `，` / `、`（AGENTS-docs.md §1.8「逗号分隔」）；名字两侧空白与反引号 / 引号剥除。
    含 `/` 或 `|` -> `([], 错误串)`：非法分隔符 [禁止] 静默容忍（同一文本两消费方会得出不同集合）。
    门禁（`worktree_merge_check`）与携带集（`worktree_branch_changes`）[必须] 都调本函数。
    """
    text = str(raw or "").strip()
    if not text:
        return [], None
    if "/" in text or "|" in text:
        return [], (
            "页脚 change 清单含非法分隔符（`/` 或 `|`）："
            f"请改用{CHANGE_LIST_SEP_HINT}分隔"
        )
    items = [x.strip().strip("`'\"") for x in RE_CHANGE_LIST_SEP.split(text)]
    return [x for x in items if x], None


def iter_base_dir(dirpath):
    """迭代目录扫描基路径：`<dirpath>/dev-notes/feature`（§1.8 顶层动作分类学）。"""
    return Path(dirpath).joinpath(*ITER_BASE)


def parse_form_declaration(readme_text):
    """读迭代 README 页脚 `**形态**` 行；返回声明值，未声明返回 None。

    未声明从严（调用方视同三件套照旧）；返回值只有等于 `FORM_PURE_DOC`
    才构成纯文档豁免声明，其他取值原样交调用方判未知（fail-closed）。
    """
    m = RE_FOOTER_FORM.search(readme_text or "")
    return m.group(1) if m else None


def split_iter_dir(name):
    """解析目录名，返回 (batch, feat_dir)；不符合命名规则返回 None。"""
    m = _ITER_RE.match(str(name))
    if not m:
        return None
    return m.group("batch"), m.group("feat")


def template_path(name):
    """三件套模板路径（读执行引擎旁，不读被判 worktree）。"""
    return TEMPLATE_DIR / f"{name}.md"


def parse_skeleton(text):
    """提取模板顶层 `markdown` fence 内的骨架。

    返回 (skeleton, error)：error 非空即 fail-closed 信号（未找到 / 未闭合 / 多个）。
    关闭 fence 必须是**恰好 N 个反引号**——这使骨架内可安全嵌套 3 反引号的
    `test-stances` 表态段。
    """
    lines = text.splitlines()
    found = []
    i = 0
    while i < len(lines):
        m = _OPEN_RE.match(lines[i].strip())
        if not m:
            i += 1
            continue
        ticks = m.group(1)
        n = len(ticks)
        close = "`" * n
        start = i + 1
        j = start
        while j < len(lines) and lines[j].strip() != close:
            j += 1
        if j >= len(lines):
            return None, (
                f"第 {i + 1} 行起的 `markdown` fence 未闭合"
                f"（缺恰好 {n} 个反引号收尾）"
            )
        found.append("\n".join(lines[start:j]))
        i = j + 1
    if not found:
        return None, "未找到顶层 `markdown` fence 骨架"
    if len(found) > 1:
        return None, f"顶层 `markdown` fence 不止一个（{len(found)} 个），骨架必须唯一"
    return found[0], None


def h2_set(text):
    """返回二级标题（`## `）集合，保持出现顺序、去重。"""
    out = []
    for line in text.splitlines():
        if line.startswith("## ") and not line.startswith("###"):
            title = line[3:].strip()
            if title and title not in out:
                out.append(title)
    return out


def section_bodies(text):
    """按二级标题切正文：`## X` 的正文到下一个 `## ` / `# ` 为止（不含标题行）。"""
    bodies, cur = {}, None
    for line in text.splitlines():
        if line.startswith("## ") and not line.startswith("###"):
            cur = line[3:].strip()
            bodies.setdefault(cur, [])
            continue
        if line.startswith("# "):
            cur = None
            continue
        if cur is not None:
            bodies[cur].append(line)
    return {k: "\n".join(v) for k, v in bodies.items()}


# 只有结构、没有值的行（fence / yaml 结构键）——不构成内容
_STRUCT_ONLY_RE = re.compile(r"^(?:`{3,}.*|layer_stances:|-? layer:|-? stance:|-? reason:)$")


def is_placeholder_line(line):
    """纯占位行：无占位符且无结构，即内容。

    规则（防两类误判）：
    - 含 `<...>` 的行：去掉占位符与结构符后只剩槽位标识（R-1 / D1 / 层级名）或空 -> 占位；
    - 不含 `<...>` 的行：有实义即内容；只有 fence / yaml 结构键（`layer_stances:` 等）-> 占位。
    """
    s = line.strip()
    if not s:
        return True
    if _STRUCT_ONLY_RE.match(s):
        return True
    if not _PLACEHOLDER_RE.search(s):
        return False
    rest = _NOISE_RE.sub("", _PLACEHOLDER_RE.sub("", s)).strip()
    return not rest or bool(_SLOT_RE.match(rest))


def section_filled(body):
    """某节去掉纯占位行后是否仍有内容。

    表格行按「表头 + 分隔行」豁免：只有**数据行**有实体内容才算该节已填，
    防止「照抄表头即视为已填」。
    """
    in_table = False
    header_skipped = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("|"):
            if not in_table:
                in_table, header_skipped = True, False
            if _TABLE_SEP_RE.match(s):
                continue
            if not header_skipped:
                header_skipped = True
                continue
            if not is_placeholder_line(s):
                return True
            continue
        in_table, header_skipped = False, False
        if not is_placeholder_line(line):
            return True
    return False


def check_doc(doc_text, skeleton_text, label="文档"):
    """判一份文档是否满足模板骨架；返回 reasons（空 = 合格）。"""
    reasons = []
    sk_h2 = h2_set(skeleton_text)
    if not sk_h2:
        return [f"{label}：模板骨架无二级标题——fail-closed（模板不可用作判据）"]
    doc_h2 = h2_set(doc_text)
    missing = [h for h in sk_h2 if h not in doc_h2]
    if missing:
        reasons.append(f"{label}：缺少骨架小节 {missing}")
    bodies = section_bodies(doc_text)
    empty = [h for h in sk_h2 if h in doc_h2 and not section_filled(bodies.get(h, ""))]
    if empty:
        reasons.append(f"{label}：小节只有占位、未填内容 {empty}")
    return reasons
