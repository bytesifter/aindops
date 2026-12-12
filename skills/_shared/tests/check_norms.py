#!/usr/bin/env python3
"""规范体系确定性一致性检查器（规范体系自带）

归属：本脚本是「规范体系自带的一致性校验脚本」，供 aind-project-audit Step 1 与收口套件
      按绝对路径调用。其位置由根 AGENTS.md §六 的一行声明**唯一指定**（单一权威）。
      物理落点 `skills/_shared/tests/` 与既有守卫 `check_*.py` 同类（独立脚本、收口可跑）。

治理约束：**每条检查必引一条规范依据**（见下方 CHECKS 映射表），不得存在只活在脚本里的
隐性规则。旧 `.githooks/check-spec-consistency.sh` 的 #15「skills 不得硬编码 AGENTS 文件名」
因现有 norms 无对应条款，**未**纳入（待规则裁决）。

用法:
    python3 check_norms.py <规范体系根目录> [--format json|text]

输出 JSON 字段名英文，问题描述值中文。exit: 存在 error -> 1，否则 0。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---- 检查 ↔ 规范依据 映射（治理约束：每条检查必引规范条款；本表即覆盖清单）----
CHECKS = [
    ("norm-layer-membership", "① 层归属双向一致", "根 AGENTS.md §六.1 层归属单一权威"),
    ("norm-ref-exists", "② 规范引用目标存在", "根 AGENTS.md §六.4 引用格式"),
    ("norm-anchor-resolves", "② 章节锚可解析", "根 AGENTS.md §六.4 引用格式"),
    ("norm-chapter-number", "④ 章号连续性", "④ 内部一致性（审计通用项口径，见 aind-project-audit references/norm-face.md）"),
    ("norm-metadata", "⑥ 元数据齐全且不重复", "根 AGENTS.md §六.2 元数据标准"),
    ("norm-type-metadata", "⑥ 类型元数据齐备（v3.0 类型面）", "根 AGENTS.md §六.2 元数据标准"),
    ("norm-bold-modal", "⑦ 无加粗承担模态", "根 AGENTS.md §六.3 模态标记统一"),
    ("norm-shall-must", "⑦ 散文无 SHALL/MUST", "根 AGENTS.md §六.3 模态标记统一"),
    ("norm-en-emphasis", "⑦ 无中英夹杂强调词", "语言政策 §四 禁止中英文夹杂"),
    ("norm-platform-hint", "⑤ 环境示例平台提示（advisory）", "根 AGENTS.md §六.6 规范事实纪律"),
    ("norm-path-existence", "⑫ 规范事实断言（仓内路径存在性）", "根 AGENTS.md §六.6 规范事实纪律 + §六.4 引用格式"),
    ("norm-ref-direction", "⑪ 跨层承载引用清单（v1 半机械，advisory）", "根 AGENTS.md §六.4 引用格式（引用方向条件）"),
    ("skill-discipline-header", "⑧ skill 标准文件纪律头完整性", "AGENTS-skill.md §四 references/ 定位（操作面 + 私有标准随包 + 指针/活读引用）"),
    ("skill-restatement", "⑨ skill 复述回潮（关键词行须同现指针句）", "项目 openspec/config.yaml context 跨体系引用白名单（skills → norms 指针消费，禁止复述规范正文）"),
    ("skill-pointer-health", "⑩ skill 规范指针链健康（文件与锚可达）", "根 AGENTS.md §六.4 引用格式 + config.yaml context 引用白名单"),
    ("skill-count-consistency", "④ 文档声明计数与目录数一致", "norms/core/AGENTS-skill.md §7.2（mode-matrix 为唯一投影，[禁止] 维护第二份计数）"),
]

CN_DIGITS = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
             "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}

RE_FENCE = re.compile(r"^\s*```")
RE_CN_HEADING = re.compile(r"^#{2,4}\s*([一二三四五六七八九十]+)、")
RE_NUM_HEADING = re.compile(r"^#{2,4}\s*(\d+(?:\.\d+)*)\b")
RE_SEC6_ITEM = re.compile(r"^(\d+)\.\s+\*\*", re.M)
RE_LAYER_REF = re.compile(r"\.\/norms\/(?:core|flow|team)\/AGENTS-[a-z0-9<>-]+\.md|\.\/AGENTS\.md")
RE_LAYER_MEMBER = re.compile(r"\.\/norms\/(?:(?:core|flow|team)\/)?[A-Za-z0-9._<>-]+\.(?:md|yaml)|\.\/AGENTS\.md")
RE_NORM_REF = re.compile(
    r"(?:\.\./AGENTS\.md|\./AGENTS\.md"
    r"|(?:\.\./)?norms\/(?:core|flow|team)\/AGENTS-[a-z0-9-]+\.md"
    r"|\.\.\/(?:core|flow|team)\/AGENTS-[a-z0-9-]+\.md"
    r"|\.\/(?:core|flow|team)\/AGENTS-[a-z0-9-]+\.md)"
)
RE_MD_REF = re.compile(r"[\w./-]+\.md")
RE_ANCHOR = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[一二三四五六七八九十]+(?:\.[0-9]+)*)")
# 加粗承担模态：加粗片段**以模态词开头**（`**必须**`、`**禁止使用 X**`）。
# §六.3 明示「未使用标记的普通陈述不属本条范围」——句中含模态词的整句加粗（如
# `**新增元规则必须先归族**`）与 `**[必须] ...**`（方括号承担模态）均不命中。
RE_BOLD_MODAL = re.compile(r"\*\*\s*(必须|禁止|推荐|应该|应当|不得)")
RE_SHALL_MUST = re.compile(r"\b(SHALL NOT|SHALL|MUST NOT|MUST)\b")
RE_EN_EMPHASIS = re.compile(r"\b(CRITICAL|IMPORTANT|WARNING)\b")
RE_HEREDOC = re.compile(r"<<\s*'EOF'")
RE_PLATFORM_NOTE = re.compile(r"(Unix|PowerShell|Windows|平台)")
RE_MD_HEADING = re.compile(r"^#{1,6}\s+")

# SHALL/MUST 豁免文件：语言与文风规范的 RFC2119 翻译对照表（被翻译对象）
SHALL_MUST_EXEMPT_FILES = {"AGENTS-writing.md"}

# ---- skill 侧受管清单（align-skill-norm-pointer design D3/D6）----
# 受管 standards/references 文件与档位：full = 纪律四件套（唯一权威 / 引用基准 /
# 禁复述边界 / 相关文件尾注）；lite = 活读机制档轻量头（引用基准 + 相关文件）。
# 治理约束：清单显式维护（自动发现会误伤纯契约文档）；每条变更随 L1 任务同步。
SKILL_STANDARDS = [
    ("aind-article-validate/references/red-lines.md", "lite"),
    ("aind-project-audit/references/docs-face.md", "lite"),
    ("aind-env-diagnose/references/readiness-standards.md", "full"),
    ("aind-env-fix/references/readiness-standards.md", "full"),
    ("aind-env-warm/references/readiness-standards.md", "full"),
    ("aind-env-tidy/references/governance-standards.md", "full"),
    ("aind-feature-admit/references/integration-standards.md", "full"),
    ("aind-feature-abandon/references/abandon-standards.md", "full"),
    ("aind-feature-discard/references/discard-standards.md", "full"),
    ("aind-feature-qualify/references/verify-standards.md", "full"),
    ("aind-project-audit/references/change-face.md", "lite"),
    ("aind-localenv-clean/references/cleanup-standards.md", "full"),
    ("aind-localenv-migrate/references/migration-standards.md", "full"),
    ("aind-machine-provision/references/machine-standards.md", "full"),
    ("aind-project-audit/references/code-face.md", "full"),
    ("aind-project-audit/references/norm-face.md", "lite"),
    # _shared 契约文档（align-skill-norm-pointer 任务 3.3 纳管）
    ("_shared/references/base-definition.md", "lite"),
    ("_shared/references/safety-redlines.md", "lite"),
    ("_shared/references/classify-contract.md", "lite"),
    ("_shared/references/gate-contract.md", "lite"),
    ("_shared/references/inventory-contract.md", "lite"),
    ("_shared/references/verification-pipeline.md", "lite"),
]

# 纪律四件套判据（正则）：与探索轮实测的达标样本（machine-standards.md）口径一致
RE_DISC_AUTHORITY = re.compile(r"唯一权威")
RE_DISC_BASIS = re.compile(r"引用基准|按仓库根解析|规范语义依赖")
RE_DISC_NO_RESTATE = re.compile(r"[禁止].{0,12}复述|不复述|只可指针|指针消费")
RE_DISC_RELATED = re.compile(r"相关文件")
# 复述回潮豁免：关键词出现行含指针句（规范文件引用 / norms 路径 / §锚）即视为指针消费
RE_POINTER_SENT = re.compile(r"AGENTS-[a-z]+\.md|AGENTS\.md|norms/|§")
# 规范引用提取（指针链健康检查对象）：norms 文件引用与根路由表引用
RE_SKILL_NORM_REF = re.compile(r"(?:\./norms/|\.\./norms/)?(AGENTS-[a-z]+\.md)")
RE_SKILL_ROOT_REF = re.compile(r"(?:\.\./|\'|\")?AGENTS\.md")
# skill 计数声明（mode-matrix.md 导语形态：「N 个 `aind-*` skill」）
SKILL_COUNT_DECLARATION = "docs/reference/mode-matrix.md"
RE_SKILL_COUNT = re.compile(r"([0-9]+)\s*个\s*`aind-\*`\s*skill")
# 规范正文的仓内路径断言（§六.6 规范事实纪律）：只认明确仓内前缀，外置层 / 示例 / 退役层另档
_PATH_PREFIXES = ("norms/", "skills/", "docs/", "cli/", "deploy/", "dev-notes/", "openspec/")
_PATH_EXTERNAL_LAYERS = ("norms/project/",)                      # 落点在项目仓，不在本仓
_PATH_DOWNSTREAM_LAYOUTS = ("docs/api-reference/",)              # 下游项目文档类型落点（非本仓产物）
_PATH_LEGACY_NAMES = ("deploy/.env",)                            # 已删除的第二配置源别名（历史说明）
_PATH_LEGACY_LAYERS = ("norms/business/", "norms/defaults/")     # 退役层名（只允许迁移记录）
_RE_PATH_EXAMPLE = re.compile(r"示例|示范|例如|如\s|如`")
_RE_PATH_TOKEN = re.compile(r"`([^`\n]{3,140})`")
_RE_PATH_LINE_SUFFIX = re.compile(r":[0-9-]+$")
NORM_PATH_SEVERITY = "error"  # 首版 warning 已收敛（白名单外 0 条），见 guard-norm-fact-claims 4.3
# 复述回潮的标题豁免：标题行是主题命名，非判据正文（复用上方 RE_MD_HEADING 定义）


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def iter_lines(text: str):
    """迭代 (行号, 行内容, 是否位于 fenced code block 内)。围栏定界行本身标为 fenced。"""
    infence = False
    for i, line in enumerate(text.splitlines(), 1):
        if RE_FENCE.match(line):
            yield i, line, True
            infence = not infence
            continue
        yield i, line, infence


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def norm_files(root: Path):
    """规范检查对象：根路由表 + `norms/**/*.md`（README 为目录说明、不属层成员）。

    v3.0 起选区不再按 `AGENTS-*` 前缀：类型由文件内 `> 类型：` 元数据表达
    （规范正文 / 契约 / 标准 / 取值），目录编码层（core / flow / team）。
    """
    files = [root / "AGENTS.md"]
    nd = root / "norms"
    if nd.is_dir():
        files += sorted(
            p for p in nd.rglob("*.md")
            if p.is_file() and p.name != "README.md"
        )
    return [p for p in files if p.is_file()]


def section(text: str, start_marker: str, end_marker: str | None) -> str:
    idx = text.find(start_marker)
    if idx < 0:
        return ""
    body = text[idx + len(start_marker):]
    if end_marker is not None:
        j = body.find(end_marker)
        if j >= 0:
            body = body[:j]
    return body


def norm_num(raw: str) -> str:
    """§锚归一：中文数字前缀转阿拉伯，保留点分。"""
    parts = raw.split(".")
    head = parts[0]
    if head in CN_DIGITS:
        head = CN_DIGITS[head]
    else:
        head = head
    return ".".join([head] + parts[1:])


def heading_index(path: Path):
    """文件章节号集合：## 中文序号 / ### 阿拉伯点分 / 根 AGENTS.md §六 编号列表。"""
    keys = set()
    if not path.is_file():
        return keys
    text = read_text(path)
    for _, line, infence in iter_lines(text):
        if infence:
            continue
        m = RE_CN_HEADING.match(line)
        if m:
            keys.add(norm_num(m.group(1)))
            continue
        m = RE_NUM_HEADING.match(line)
        if m:
            keys.add(m.group(1))
    if path.name == "AGENTS.md":
        body = section(text, "## 六、", None)
        for m in RE_SEC6_ITEM.finditer(body):
            keys.add("6." + m.group(1))
    return keys


def resolve_ref(root: Path, ref: str) -> Path:
    """规范引用路径归一：`./norms/X` 按仓库根解析（§六.4 引用基准）。"""
    r = ref.strip("`").lstrip("./")
    return (root / r).resolve()


def _candidates(root: Path, base_file: Path, ref: str):
    """ref 的候选落点：仓库根相对（主口径）、文件目录相对（兄弟引用）、norms 下同名。"""
    raw = ref.strip("`")
    norm = raw.lstrip("./")
    cands = [resolve_ref(root, ref), (base_file.parent / raw).resolve()]
    if norm and not norm.startswith("norms/"):
        cands.append((root / "norms" / norm).resolve())
    return cands


def check_layer_membership(root: Path, findings):
    doc = root / "AGENTS.md"
    if not doc.is_file():
        add(findings, "norm-layer-membership", doc, root, 1,
            "根 AGENTS.md 不存在，无法校验层归属", "error")
        return
    sec2 = section(read_text(doc), "## 二、", "## 三、")
    if not sec2:
        add(findings, "norm-layer-membership", doc, root, 1,
            "无法定位 §二 层归属表（缺少「## 二、」小节）", "error")
        return
    declared = set(RE_LAYER_MEMBER.findall(sec2))
    # 语言族占位展开：AGENTS-code-<lang>.md -> 目录实有 6 份
    if "./norms/team/AGENTS-code-<lang>.md" in declared:
        declared.discard("./norms/team/AGENTS-code-<lang>.md")
        for p in (root / "norms" / "team").glob("AGENTS-code-*.md"):
            declared.add("./" + rel(root, p).replace("\\", "/"))
    actual = {"./AGENTS.md"} | {
        "./" + rel(root, p).replace("\\", "/")
        for p in norm_files(root)
        if p.name != "AGENTS.md"
    }
    yaml = sorted((root / "norms").rglob("*.yaml"))
    for p in yaml:
        actual.add("./" + rel(root, p).replace("\\", "/"))
    for p in sorted(actual - declared):
        add(findings, "norm-layer-membership", doc, root, 1,
            f"目录成员未在 §二 声明：{p}", "error")
    for p in sorted(declared - actual):
        add(findings, "norm-layer-membership", doc, root, 1,
            f"§二 声明但目录不存在：{p}", "error")


def check_ref_exists(root: Path, files, findings):
    for f in files:
        text = read_text(f)
        for n, line, infence in iter_lines(text):
            if infence:
                continue
            for ref in RE_NORM_REF.findall(line):
                if ref.endswith("AGENTS-x.md"):
                    continue  # 元规则里的占位符
                if not any(c.is_file() for c in _candidates(root, f, ref)):
                    add(findings, "norm-ref-exists", f, root, n,
                        f"引用不存在的规范文件：{ref}", "error")


def check_anchor_resolves(root: Path, files, findings):
    cache = {}

    def keys_for(path: Path):
        if path not in cache:
            cache[path] = heading_index(path)
        return cache[path]

    for f in files:
        text = read_text(f)
        for n, line, infence in iter_lines(text):
            if infence:
                continue
            for m in RE_ANCHOR.finditer(line):
                key = norm_num(m.group(1))
                sent_start = line.rfind("。", 0, m.start()) + 1
                head = line[sent_start:m.start()]
                refs = RE_MD_REF.findall(head)
                # 候选目标：同句最近 .md 引用 + 本文件（裸自指兜底）+ 根 AGENTS.md
                # （§六 家族兜底）。锚点为「目标存在」判定，任一候选含该章节号即通过。
                # 报错列全部候选——同句恰有其他 .md 引用时不得误导排查（F-210 线）。
                cands = []
                if refs:
                    cands.extend(_candidates(root, f, refs[-1]))
                cands.append(f)
                cands.append(root / "AGENTS.md")
                seen = set()
                cands = [c for c in cands if not (str(c) in seen or seen.add(str(c)))]
                if any(c.is_file() and key in keys_for(c) for c in cands):
                    continue
                locs = "、".join(rel(root, c) for c in cands)
                add(findings, "norm-anchor-resolves", f, root, n,
                    f"章节锚 §{m.group(1)} 在 {locs} 中均不存在", "error")


def check_chapter_number(root: Path, files, findings):
    for f in files:
        chapter = None
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            m = RE_CN_HEADING.match(line)
            if m:
                chapter = CN_DIGITS.get(m.group(1), None)
                continue
            m = re.match(r"^###\s*(\d+)\.", line)
            if m and chapter is not None and m.group(1) != chapter:
                add(findings, "norm-chapter-number", f, root, n,
                    f"子节号 {m.group(1)} 与所属章 {chapter} 不符", "error")


def check_metadata(root: Path, files, findings):
    types = {"规范正文", "契约", "标准", "取值"}
    for f in files:
        text = read_text(f)
        upd = len(re.findall(r"^\*\*最后更新\*\*\s*[:：]", text, re.M))
        ver = len(re.findall(r"^\*\*版本\*\*\s*[:：]", text, re.M))
        ok_upd = upd == 1 and re.search(r"^\*\*最后更新\*\*\s*[:：]\s*\d{4}-\d{2}-\d{2}\s*$", text, re.M)
        ok_ver = ver == 1 and re.search(r"^\*\*版本\*\*\s*[:：]\s*\d+\.\d+\s*$", text, re.M)
        if not ok_upd or not ok_ver:
            add(findings, "norm-metadata", f, root, 1,
                f"元数据不合规（最后更新={upd}，版本={ver}）", "error")
        # 类型面（v3.0）：每份规范恰一行 `> 类型：`，值属闭集
        tl = [line for line in text.splitlines() if line.startswith("> 类型：")]
        if len(tl) != 1:
            add(findings, "norm-type-metadata", f, root, 1,
                f"类型元数据应恰一行（实际 {len(tl)} 行）", "error")
        else:
            m = re.match(r"^> 类型：\*\*(.+?)\*\*", tl[0])
            if not m or m.group(1) not in types:
                add(findings, "norm-type-metadata", f, root, 1,
                    f"类型值不在闭集：{tl[0]}", "error")


def check_bold_modal(root: Path, files, findings):
    for f in files:
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            for m in RE_BOLD_MODAL.finditer(line):
                add(findings, "norm-bold-modal", f, root, n,
                    f"加粗承担模态：{m.group(0).strip()}", "error")


def check_shall_must(root: Path, files, findings):
    for f in files:
        if f.name in SHALL_MUST_EXEMPT_FILES:
            continue
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            stripped = re.sub(r"`[^`]*`", "", line)  # 反引号 token 提及豁免
            m = RE_SHALL_MUST.search(stripped)
            if m:
                add(findings, "norm-shall-must", f, root, n,
                    f"散文出现 {m.group(1)}，应改用 [必须]/[禁止]/[推荐]", "error")


def check_en_emphasis(root: Path, files, findings):
    for f in files:
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            m = RE_EN_EMPHASIS.search(line)
            if m:
                add(findings, "norm-en-emphasis", f, root, n,
                    f"中英夹杂强调词：{m.group(1)}", "error")


def check_platform_hint(root: Path, files, findings):
    for f in files:
        text = read_text(f)
        if not RE_HEREDOC.search(text):
            continue
        if RE_PLATFORM_NOTE.search(text):
            continue
        add(findings, "norm-platform-hint", f, root, 1,
            "存在 heredoc 示例但未见平台标注（advisory）", "warning")


# ---- 引用方向检查（M9 引用方向条件，fill-concept-doc-norm-gaps 任务 5.3）----
# 触发型加载文件名集合从根 AGENTS.md §二「触发层」子节解析（层归属唯一权威，不硬编码清单）。
RE_H3_HEADING = re.compile(r"^###\s")
RE_MODAL_TOKEN = re.compile(r"\[(?:必须|禁止|推荐)\]")
# 合规豁免注记：「本地完整表述 + 权威/分工注记」形态（出处闸门先例）——行级豁免。
RE_DIR_EXEMPT = re.compile(r"本地完整表述|产物分工|互不替代|唯一权威|只指针")
# 导航豁免：引用紧邻前缀为「见/参见/详见」（ref 级，义务句与导航引用同行并存时各归各）。
RE_DIR_NAV_TAIL = re.compile(r"(?:见|参见|详见)$")


def _in_paren(line: str, pos: int) -> bool:
    """ref 是否处于未闭合括号内（全角/半角）：括号内引用按条款定位附注豁免（v1 宁漏勿误）。"""
    opens = max(line.rfind("（", 0, pos), line.rfind("(", 0, pos))
    closes = max(line.rfind("）", 0, pos), line.rfind(")", 0, pos))
    return opens > closes


def _trigger_layer_names(root: Path):
    """根 AGENTS.md §二 表内「加载条件」为触发型的规范文件名集合（解析失败返回空集，检查 no-op）。"""
    doc = root / "AGENTS.md"
    if not doc.is_file():
        return set()
    sec2 = section(read_text(doc), "## 二、", "## 三、")
    if not sec2:
        return set()
    trigger = set()
    for line in sec2.splitlines():
        if "触发：" not in line:
            continue
        for ref in RE_LAYER_REF.findall(line):
            trigger.add(ref.rsplit("/", 1)[-1])
    return trigger


def check_ref_direction(root: Path, files, findings):
    """跨层承载引用清单化（根 AGENTS.md §六.4 引用方向条件）。

    v1 半机械：以「模态 token + 触发型加载文件引用 + 无豁免注记」作承载式引用的机械
    代理，命中记 warning 供 AI 复核，不硬阻断（design D9：承载 vs 导航是语义判定，
    机械硬判会误伤出处闸门式合法注记）；豁免三形态——「本地完整表述 / 产物分工」
    行级注记、「见 X」ref 级导航前缀、根 AGENTS.md §二层归属声明面（路由表行的
    引用是加载条件声明本身，正是 M9「加载 ⇒ 加载」的声明处而非义务承载）。行级
    粒度与 anchor 检查同款：一行内注记与模态并存按该行豁免（如 §1.3 出处闸门行）。
    """
    trigger = _trigger_layer_names(root)
    if not trigger:
        return
    for f in files:
        if f.name in trigger:
            continue  # 触发型加载文件自身引用不属「非触发层 → 触发层」方向
        in_sec2 = False
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            if f.name == "AGENTS.md":
                if re.match(r"^## 二、", line):
                    in_sec2 = True
                    continue
                if re.match(r"^## 三、", line):
                    in_sec2 = False
                    continue
                if in_sec2:
                    continue
            if RE_DIR_EXEMPT.search(line):
                continue
            if not RE_MODAL_TOKEN.search(line):
                continue  # 无模态 token：纯导航（「见 X」）或普通陈述，不属承载式
            for m in RE_NORM_REF.finditer(line):
                ref = m.group(0)
                if ref.endswith("AGENTS-x.md"):
                    continue  # 元规则里的占位符
                if ref.rsplit("/", 1)[-1] not in trigger:
                    continue
                prefix = line[:m.start()].rstrip("（(「` \t")
                if RE_DIR_NAV_TAIL.search(prefix):
                    continue  # 「见 X」导航前缀（ref 级豁免）
                if _in_paren(line, m.start()):
                    continue  # 括号内条款定位引用（附注地位，义务主体在正文）
                add(findings, "norm-ref-direction", f, root, n,
                    f"跨层承载引用嫌疑（v1 清单，供 AI 复核）：{ref}"
                    f"（触发型加载文件，未加载时义务断链；若义务已本地完整表述，"
                    f"请补「本地完整表述 / 产物分工」注记，否则改为纯导航引用）",
                    "warning")


# ---- skill 侧三检查（align-skill-norm-pointer 任务 2.2；治理约束：检查对象与判据见上）----

def _keywords_path(self_path: Path) -> Path:
    return self_path.parent / "norm_keywords.yaml"


def load_keywords(path: Path):
    """受限 YAML 子集自解析（纯标准库，无 PyYAML 依赖）：仅支持本清单的行格式。"""
    items = []
    row = re.compile(
        r"-\s*\{\s*keyword:\s*(?P<kw>.+?),\s*source:\s*(?P<src>.+?),\s*anchor:\s*\"?(?P<anch>[^\"}]+?)\"?\s*\}\s*$"
    )
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = row.match(line)
        if m:
            items.append({
                "keyword": m.group("kw").strip(),
                "source": m.group("src").strip(),
                "anchor": m.group("anch").strip(),
            })
    return items


def skill_md_files(skills_dir: Path):
    """skill 侧检查对象：受管 standards 清单 + 各 skill 的 SKILL.md（templates/tests 豁免）。"""
    targets = []
    for rel_path, _tier in SKILL_STANDARDS:
        p = skills_dir / rel_path
        if p.is_file():
            targets.append(p)
    targets += sorted(skills_dir.glob("*/SKILL.md"))
    return targets


def check_discipline_header(skills_dir: Path, findings):
    """①③档查四件套、②档查轻量头（判据见 SKILL_STANDARDS 注释与 design D3）。"""
    for rel_path, tier in SKILL_STANDARDS:
        p = skills_dir / rel_path
        if not p.is_file():
            add(findings, "skill-discipline-header", p, skills_dir, 1,
                f"受管标准文件缺失（清单登记但不存在，档位={tier}）", "error")
            continue
        text = read_text(p)
        missing = []
        if not RE_DISC_AUTHORITY.search(text):
            missing.append("唯一权威声明")
        if not RE_DISC_BASIS.search(text):
            missing.append("引用基准")
        if not RE_DISC_NO_RESTATE.search(text):
            missing.append("禁复述边界")
        if not RE_DISC_RELATED.search(text):
            missing.append("相关文件尾注")
        if tier == "lite":
            missing = [x for x in missing if x in ("引用基准", "相关文件尾注")]  # lite 仅要求这两件
        if missing:
            add(findings, "skill-discipline-header", p, skills_dir, 1,
                f"纪律头缺失（档位={tier}）：{'、'.join(missing)}", "error")


def check_restatement(skills_dir: Path, findings, keywords_path: Path):
    """关键词行未同现指针句 → 复述回潮（可判代理，design D2；templates/tests/scripts 豁免）。"""
    if not keywords_path.is_file():
        add(findings, "skill-restatement", keywords_path, skills_dir, 1,
            "判据关键词清单不存在（norm_keywords.yaml）", "error")
        return
    keywords = load_keywords(keywords_path)
    if not keywords:
        add(findings, "skill-restatement", keywords_path, skills_dir, 1,
            "判据关键词清单为空（治理约束：清单不得为空）", "error")
        return
    for f in skill_md_files(skills_dir):
        text = read_text(f)
        # frontmatter（YAML description）是路由元数据，非判据正文——与标题行同理由豁免
        lines = text.splitlines()
        fm_end = 0
        if lines and lines[0].strip() == "---":
            for i in range(1, len(lines)):
                if lines[i].strip() == "---":
                    fm_end = i + 1
                    break
        for n, line, infence in iter_lines(text):
            if infence:
                continue
            if n <= fm_end:
                continue
            if RE_MD_HEADING.match(line):
                continue  # 标题行是主题命名，不是判据正文（如「# 发布红线 → hard-fail 映射机制」）
            for kw in keywords:
                if kw["keyword"] in line and not RE_POINTER_SENT.search(line):
                    add(findings, "skill-restatement", f, skills_dir, n,
                        f"复述回潮嫌疑：`{kw['keyword']}`（判据属 {kw['source']} {kw['anchor']}）"
                        f"出现于无指针句的行", "error")


def check_pointer_health(skills_dir: Path, norm_root: Path, findings):
    """skill 文件中的规范引用须文件可达且锚存在（复用 norms_resolver 解析文件；
    锚验证沿用本脚本 heading_index——其覆盖根 AGENTS.md §六 列表特例，比 resolver 的
    通用标题匹配更强，两处职责分工在 align-skill-norm-pointer design D6）。
    锚归属粒度与 check_anchor_resolves 同款：句级最近 .md 引用（句界=上一句号），
    [禁止] 行级全锚×单文件交叉误配——一行多文件引用时锚各归其主。"""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    try:
        import norms_resolver
    except ImportError as exc:  # pragma: no cover
        add(findings, "skill-pointer-health", skills_dir, norm_root, 1,
            f"无法导入 norms_resolver（指针链健康检查依赖它）：{exc}", "error")
        return
    cache = {}
    for f in skill_md_files(skills_dir):
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            # 文件可达性：行内全部 norms 引用逐一解析（占位符豁免）
            for ref in RE_SKILL_NORM_REF.findall(line):
                if ref.endswith("AGENTS-x.md"):
                    continue
                try:
                    norms_resolver.resolve(norm_root, ref)
                except norms_resolver.NormUnreachableError as exc:
                    add(findings, "skill-pointer-health", f, skills_dir, n,
                        f"规范指针不可达：{ref}（{exc}）", "error")
            # 锚可达性：句级最近引用归属（无引用的锚不属指针链检查射程）
            for m in RE_ANCHOR.finditer(line):
                sent_start = line.rfind("。", 0, m.start()) + 1
                head = line[sent_start:m.start()]
                refs = [r for r in RE_SKILL_NORM_REF.findall(head)
                        if not r.endswith("AGENTS-x.md")]
                if not refs:
                    continue
                try:
                    target = norms_resolver.resolve(norm_root, refs[-1])
                except norms_resolver.NormUnreachableError:
                    continue  # 文件级已报，锚不再重复报
                key = norm_num(m.group(1))
                if target not in cache:
                    cache[target] = heading_index(target)
                cands = [target, norm_root / "AGENTS.md"]
                if any(c.is_file() and key in cache.get(c, set()) for c in cands):
                    continue
                add(findings, "skill-pointer-health", f, skills_dir, n,
                    f"锚不可达：§{m.group(1)} 于 {rel(norm_root, target)}", "error")


def check_skill_count_consistency(norm_root: Path, skills_dir: Path, findings):
    """文档声明的 skill 计数须等于 `skills/aind-*/` 目录数。

    判据：`norms/core/AGENTS-skill.md` §7.2（`docs/reference/mode-matrix.md` 是唯一投影，
    [禁止] 在规范文件维护第二份清单或计数）。声明位取 mode-matrix 导语的「N 个 `aind-*` skill」。
    """
    mm = norm_root / SKILL_COUNT_DECLARATION
    if not mm.is_file():
        add(findings, "skill-count-consistency", mm, norm_root, 1,
            "skill 计数声明位缺失（降级为 note：本仓之外的规范体系可不带该声明）", "note")
        return
    m = RE_SKILL_COUNT.search(read_text(mm))
    if not m:
        add(findings, "skill-count-consistency", mm, norm_root, 1,
            "声明位存在但未声明 skill 计数（降级为 note；声明形态 = 「N 个 `aind-*` skill」）",
            "note")
        return
    declared = int(m.group(1))
    actual = 0
    if skills_dir.is_dir():
        actual = sum(1 for p in skills_dir.iterdir() if p.is_dir() and p.name.startswith("aind-"))
    if declared != actual:
        add(findings, "skill-count-consistency", mm, norm_root, 1,
            f"skill 计数不一致：文档声明 {declared} 个，实际目录 {actual} 个", "error")


_MAPPED = {c[0] for c in CHECKS}


def _norm_path_bases(root: Path):
    return [root, root / "norms", root / "norms" / "core", root / "norms" / "flow",
            root / "norms" / "team", root / "skills" / "_shared"]


def _norm_path_exists(root: Path, rel: str) -> bool:
    return any((base / rel).exists() for base in _norm_path_bases(root))


def check_norm_path_existence(root: Path, files, findings):
    """规范正文列出的仓内产物路径 [必须] 存在（判据 §六.6 规范事实纪律）。

    只断言明确仓内前缀（norms / skills / docs / cli / deploy / dev-notes / openspec）
    的反引号 token；外置层（`norms/project/`）跳过；退役层名（`norms/business/`、
    `norms/defaults/`）只记 note（迁移记录合法）；行内含「示例 / 示范 / 例如 / 如」
    按示例豁免。解析基址：仓根 / norms / 各层 / skills/_shared。
    """
    for path in files:
        for no, line, infence in iter_lines(read_text(path)):
            if infence or _RE_PATH_EXAMPLE.search(line):
                continue
            for token in _RE_PATH_TOKEN.findall(line):
                raw = token.strip()
                if "#" in raw:
                    raw = raw.split("#")[0]
                raw = _RE_PATH_LINE_SUFFIX.sub("", raw).strip()
                if not raw.startswith(_PATH_PREFIXES):
                    continue
                if ".." in raw:
                    continue  # 省略号 / 路径穿越形态（`skills/...` 之类占位），非可断言路径
                if any(ch in raw for ch in ("<", ">", "*", "…", "{", "}", "$")) or " " in raw:
                    continue
                rel = raw.lstrip("./")
                if rel.startswith(_PATH_LEGACY_LAYERS):
                    add(findings, "norm-path-existence", path, root, no,
                        f"退役层名仍在引用（仅允许作迁移记录）：{raw}", "note")
                    continue
                if rel.startswith(_PATH_EXTERNAL_LAYERS) or rel.startswith(_PATH_DOWNSTREAM_LAYOUTS):
                    continue
                if rel in _PATH_LEGACY_NAMES:
                    continue
                if _norm_path_exists(root, rel):
                    continue
                add(findings, "norm-path-existence", path, root, no,
                    f"规范正文引用的仓内路径不存在：{raw}", NORM_PATH_SEVERITY)


def add(findings, check_id, path: Path, root: Path, line: int, issue: str, severity: str):
    if check_id not in _MAPPED:
        findings.append({
            "rule": check_id, "dim": "未映射", "clause": "",
            "file": rel(root, path), "line": line,
            "issue": f"检查未在 CHECKS 映射表登记（治理约束违规）：{check_id}",
            "severity": "error",
        })
        return
    clause = dict((c[0], c[2]) for c in CHECKS)[check_id]
    dim = dict((c[0], c[1]) for c in CHECKS)[check_id]
    findings.append({
        "rule": check_id,
        "dim": dim,
        "clause": clause,
        "file": rel(root, path),
        "line": line,
        "issue": issue,
        "severity": severity,
    })


def main() -> int:
    ap = argparse.ArgumentParser(description="规范体系确定性一致性检查器")
    ap.add_argument("norm_root", help="规范体系根目录（含根 AGENTS.md）")
    ap.add_argument("--format", choices=["json", "text"], default="json")
    ap.add_argument("--skills-dir", default=None,
                    help="skill 源根目录（默认 <norm_root>/skills；skill 侧三检查对象）")
    ap.add_argument("--keywords", default=None,
                    help="复述回潮关键词清单（默认本脚本同目录 norm_keywords.yaml）")
    ap.add_argument("--skip-skill-checks", action="store_true",
                    help="跳过 skill 侧三检查（仅跑 norms 内部检查时用）")
    args = ap.parse_args()

    root = Path(args.norm_root).resolve()
    files = norm_files(root)

    # 根目录形态前置断言（F-63 / F-163）：位置参数是「规范体系根」——含根 AGENTS.md
    # 与 norms/ 的那一级。传 norms/ 子目录时必须报一条可执行的用法错误（rc=2），
    # 而不是把「路径错」伪装成 22+ 条「规范文件缺失」（2026-11-25 实测 23 条误报）。
    if not (root / "AGENTS.md").is_file():
        issue = (
            "给定根不含根 AGENTS.md（疑似传了 norms/ 子目录）："
            "请传仓库根（含根 AGENTS.md 与 norms/ 的那一级）"
        )
        finding = {
            "rule": "norm-root",
            "dim": "输入",
            "clause": "用法：check_norms.py <规范体系根目录>",
            "file": "",
            "line": 0,
            "issue": issue,
            "severity": "error",
        }
        result = {
            "normRoot": str(root),
            "checks": [],
            "findings": [finding],
            "summary": {"errors": 1, "warnings": 0},
        }
        if args.format == "text":
            print(f"  [error] {issue}  ({finding['clause']})")
            print("规范一致性：errors=1 warnings=0")
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"[check_norms] 用法错误：{issue}", file=sys.stderr)
        return 2

    findings = []
    assert len({c[0] for c in CHECKS}) == len(CHECKS), "CHECKS 映射表存在重复登记"

    check_layer_membership(root, findings)
    check_ref_exists(root, files, findings)
    check_anchor_resolves(root, files, findings)
    check_chapter_number(root, files, findings)
    check_metadata(root, files, findings)
    check_bold_modal(root, files, findings)
    check_shall_must(root, files, findings)
    check_en_emphasis(root, files, findings)
    check_platform_hint(root, files, findings)
    check_ref_direction(root, files, findings)
    check_norm_path_existence(root, files, findings)

    if not args.skip_skill_checks:
        skills_dir = Path(args.skills_dir).resolve() if args.skills_dir else root / "skills"
        kw_path = Path(args.keywords).resolve() if args.keywords else _keywords_path(Path(__file__).resolve())
        check_discipline_header(skills_dir, findings)
        check_restatement(skills_dir, findings, kw_path)
        check_pointer_health(skills_dir, root, findings)
        check_skill_count_consistency(root, skills_dir, findings)

    errors = sum(1 for x in findings if x["severity"] == "error")
    warnings = sum(1 for x in findings if x["severity"] == "warning")
    result = {
        "normRoot": str(root),
        "checks": [{"rule": c[0], "dim": c[1], "clause": c[2]} for c in CHECKS],
        "findings": findings,
        "summary": {"errors": errors, "warnings": warnings},
    }

    if args.format == "text":
        for x in findings:
            print(f"  [{x['severity']}] {x['file']}:{x['line']}: {x['issue']}  ({x['clause']})")
        print(f"规范一致性：errors={errors} warnings={warnings}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
