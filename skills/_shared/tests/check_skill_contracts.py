#!/usr/bin/env python3
"""skill 契约守卫：四面一致性 + 旧名扫描 + 模态统一 + 章结构 + frontmatter 许可集 + 模板受众声明。

不变式（均不写死具体 skill 清单，按目录与台账推导）：

- I1 宿主相关面：`skills/<s>/` = `SKILL.md` 的 `name` = 各已装宿主的技能副本
  （`.opencode/skills/<s>/`、`.dsh/skills/<s>/`）；命令面 `host/commands/<s>.md` 只在
  有命令面的宿主要求（`.opencode` 与「存在 `commands/` 目录的宿主」；`dsh` 无命令面）。
  （原第五面 spec 目录已随 specs 机制退役——change `remove-specs` 删除全部能力
  spec，采用登记由本面 + `skills/` 目录存在性承接。）
- I2 旧名：`norms/core/retired-names.yaml` 的 `retired` 不得出现在活跃面；
  `allow` 中的路径豁免（必须带 reason）。
- I3 指针式 spec 声明：**已退役**（specs 机制整体删除，无对象可查）。
- I4 模态：`skills/**/*.md` 与 `skills/**/*.py` 无 `SHALL` / `MUST`
  （大小写敏感，正则与 check_norms #14 同源）；md 侧 fenced code block
  与行内代码豁免；`skills/_shared/tests/` 豁免（守卫脚本词表 / 用例自指）。
- I5 对齐版本：**已退役**（随 specs 机制删除；版本唯一锚 =
  `SKILL.md` frontmatter `version`，分发副本一致性由 check_skill_copy_sync 守护）。
- I6 章结构：`SKILL.md` 正文必含九章概念章（`norms/core/AGENTS-skill.md` §三「正文必须含章」）；
  概念→标题包含模式匹配，flow 家族变体标题（如 `停止（目标塌）`、`需要做的事（义务）`）合法。
- I6d 入参说明行：入参章第一张表**上方最近非空行** [必须] 含「加载面零参数」
  （判据 = `norms/core/AGENTS-skill.md` §三「入参说明行」；样例见 `_shared/references/skill-input-contract.md` §一）。
- I7 frontmatter：字段许可集（§三：必含 `name`/`version`/`description`，可含 `metadata`；
  metadata 子键 `requires` / `distribute`——后者为 §二「仅本仓」正式标记）；超集报错。
- I8 模板受众声明：两个模板根（`skills/_shared/templates/` + `cli/templates/`）每份模板
  [必须] 含受众面声明行（fence 外；cli 分发模板按各自注释形态，渲染产物无污染），
  权威 = `norms/core/AGENTS-writing.md` §11.1；`README.md` 为目录说明，不在检查面。
  I8 扫描面独立于 I1-I7 的 skill 扫描面（`_shared` 与 `cli/` 均不在后者内）。

豁免：占位 skill 以 description 含「占位」「未实现」自我声明，豁免 I4-I7
（占位自我声明豁免见 `is_placeholder_skill()`：description 含「占位」与「未实现」即跳过结构断言）。`_shared` 非 skill，天然不在扫描面。

用法：
    python check_skill_contracts.py
    python check_skill_contracts.py --check-allow
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
LEDGER = ROOT / "norms" / "core" / "retired-names.yaml"
TAG = "[skill-contracts]"
NON_SKILL = "_shared"

# I8 模板根（受众面声明检查面；README.md 为目录说明，不在检查面）
TEMPLATE_ROOTS = (ROOT / "skills" / "_shared" / "templates", ROOT / "cli" / "templates")

# 宿主装配面（I1 按宿主面判；与 cli/src/hosts.ts 同数据）
HOST_DIRS = (".opencode", ".dsh")
# 有命令面的宿主：opencode 恒有；任何存在 `commands/` 目录的宿主也算
COMMAND_HOSTS = (".opencode",)

# I4 模态：与 check_norms.py RE_SHALL_MUST 同源（大小写敏感，NOT 变体在前）
RE_MODAL_BAN = re.compile(r"\b(SHALL NOT|SHALL|MUST NOT|MUST)\b")
# I4 豁免：守卫脚本自身的词表定义 / 正则字面量 / 测试用例（自指内容）
I4_EXEMPT_PREFIX = "skills/_shared/tests/"

# I6 概念 → 标题包含模式（§三「正文必须含章」；变体标题合法，模式表即规范口径的机器化）
CHAPTER_PATTERNS = (
    ("执行入口", ("执行入口",)),
    ("入参", ("入参",)),
    ("安全红线", ("安全红线",)),
    ("义务", ("义务", "需要做的事")),
    ("停止纪律", ("停止",)),
    ("标准驱动", ("标准驱动",)),
    ("反触发", ("反触发",)),
    ("与共享模块协作边界", ("协作边界",)),
)
# I7 frontmatter 许可集（§三 必含/可含 + §二 distribute 标记）
TOP_LEVEL_FIELDS = {"name", "version", "description", "metadata"}
METADATA_FIELDS = {"requires", "distribute"}
# I7 版本形态（台账 F-123；`version` 是行为契约的唯一版本锚，须为三段 x.y.z）
_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")

# I6a / I6b / I6c / I6d 入参表形态（判据：`norms/core/AGENTS-skill.md` §三；样例：`_shared/references/skill-input-contract.md`）
INPUT_TABLE_COLUMNS = ("参数", "必填", "默认", "类型", "引擎绑定", "缺席行为")
INPUT_REQUIRED_VALUES = ("必填", "可选")
INPUT_ABSENCE_VALUES = ("停止并报原因", "取声明默认")
INPUT_NOT_APPLICABLE = "不适用（无引擎消费面）"

# I9 执行入口锚点（权威：`_shared/references/safety-redlines.md` §一 全 skill 权威表）
ANCHOR_TABLE_FILE = "skills/_shared/references/safety-redlines.md"
ANCHOR_TABLE_COLUMNS = ("skill", "锚点域", "入口判定", "机械面", "指纹要求")
ANCHOR_DOMAINS = ("governance", "object", "host")
ANCHOR_MECH_FACES = ("G1", "Step 0", "无（仅指认 + 指纹）")
ANCHOR_NO_MECH = "无（仅指认 + 指纹）"

SCAN_GLOBS = (
    "AGENTS.md",
    "README.md",
    "cli/README.md",
    "norms/**/*.md",
    "norms/**/*.yaml",
    "docs/**/*.md",
    "skills/**/*.md",
    "skills/**/*.py",
    "skills/**/*.sh",
    ".dsh/aindops.yaml",
    ".dsh/andops.yaml",
    ".dsh/machines/**/*.env",
    "deploy/**/*.md",
    "deploy/**/*.sh",
    "cli/templates/**/*.md",
    "cli/templates/**/*.template",
    "cli/src/**/*.ts",
)
SKIP_PREFIXES = (
    ".git/",
    ".opencode/",
    ".pytest_cache/",
    "node_modules/",
    "__pycache__/",
    "cli/dist/",
    "openspec/changes/",
    "dev-notes/",
    "articles/",
)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_ledger(path: Path | None = None) -> dict:
    path = path or LEDGER
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        return {"retired": [], "allow": []}
    return {
        "retired": data.get("retired") or [],
        "allow": data.get("allow") or [],
    }


def retired_ledger_structure_issues(path: Path | None = None) -> list[str]:
    """I2b 旧名台账结构守卫（F-197）：重复键 / retired 项缺必填键。

    `yaml.safe_load` 对重复键静默取末值，会把「and-tidy → and-env-tidy」错读成
    末个 `new`；本函数用 `yaml.compose` 走原始节点树，先于语义消费发现结构损伤。
    """
    path = path or LEDGER
    try:
        node = yaml.compose(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [f"{path.name}：YAML 解析失败（{exc}）"]
    issues: list[str] = []

    def walk(current, where: str) -> None:
        if isinstance(current, yaml.MappingNode):
            seen: set[str] = set()
            values: dict[str, yaml.Node] = {}
            for key_node, value_node in current.value:
                key = key_node.value if isinstance(key_node, yaml.ScalarNode) else "?"
                if key in seen:
                    issues.append(f"{where} 重复键 `{key}`（解析会静默丢失前值）")
                seen.add(key)
                values[key] = value_node
                walk(value_node, f"{where}/{key}")
            if "old" in values:
                old_node = values["old"]
                old = old_node.value if isinstance(old_node, yaml.ScalarNode) else "?"
                for need in ("new", "since"):
                    if need not in values:
                        issues.append(f"{where} retired 项 {old} 缺 `{need}` 键")
        elif isinstance(current, yaml.SequenceNode):
            for item in current.value:
                walk(item, where)

    walk(node, path.name)
    return issues


def skill_dirs() -> list[Path]:
    base = ROOT / "skills"
    if not base.is_dir():
        return []
    return [
        entry
        for entry in sorted(base.iterdir())
        if entry.is_dir() and entry.name.startswith("aind-")
    ]


def host_dirs() -> list[str]:
    """已装宿主装配面（候选目录；与 cli/src/hosts.ts 同数据，仅取仓库内存在的）。"""
    return [h for h in HOST_DIRS if (ROOT / h).is_dir()]


def four_surface_issues() -> list[str]:
    issues: list[str] = []
    for skill_dir in skill_dirs():
        name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            issues.append(f"{rel(skill_dir)}/（缺 SKILL.md）")
            continue
        header = skill_md.read_text(encoding="utf-8", errors="replace").split("---", 2)
        declared = ""
        for line in (header[1] if len(header) > 1 else "").splitlines():
            match = re.match(r"^\s*name:\s*(.+?)\s*$", line)
            if match:
                declared = match.group(1).strip().strip("'\"")
                break
        if declared != name:
            issues.append(f"{rel(skill_md)}：name={declared or '(缺失)'} 与目录 {name} 不一致")
        for host in host_dirs():
            host_dir = ROOT / host
            if host in COMMAND_HOSTS or (host_dir / "commands").is_dir():
                command = host_dir / "commands" / f"{name}.md"
                if not command.is_file():
                    issues.append(f"{rel(command)}（缺 command）")
            copy = host_dir / "skills" / name
            if not copy.is_dir():
                issues.append(f"{rel(copy)}/（缺副本）")
    return issues


def allow_paths(ledger: dict) -> tuple[set[str], list[str]]:
    allowed: set[str] = set()
    issues: list[str] = []
    for item in ledger.get("allow", []):
        path = str(item.get("path", "")).strip() if isinstance(item, dict) else ""
        reason = str(item.get("reason", "")).strip() if isinstance(item, dict) else ""
        if not path:
            issues.append("allow 条目缺 path")
            continue
        if not reason:
            issues.append(f"allow 条目缺 reason：{path}")
        if not (ROOT / path).exists():
            issues.append(f"allow 路径不存在：{path}")
        allowed.add(path)
    return allowed, issues


def old_name_hits(ledger: dict) -> list[str]:
    allowed, _ = allow_paths(ledger)
    retired = ledger.get("retired", [])
    patterns = []
    for item in retired:
        old = str(item.get("old", "")).strip() if isinstance(item, dict) else ""
        new = str(item.get("new", "")).strip() if isinstance(item, dict) else ""
        if not old:
            continue
        regex = re.compile(
            rf"(?<![a-z0-9-]){re.escape(old)}(?![a-z0-9-])"
        )
        patterns.append((old, new, regex))

    hits: list[str] = []
    seen: set[Path] = set()
    for pattern in SCAN_GLOBS:
        for path in ROOT.glob(pattern):
            if not path.is_file() or path in seen:
                continue
            seen.add(path)
            if path.resolve() == LEDGER.resolve():
                continue
            key = rel(path)
            if any(key.startswith(prefix) for prefix in SKIP_PREFIXES):
                continue
            if key in allowed:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            for line_no, line in enumerate(text.splitlines(), start=1):
                found = []
                for old, new, regex in patterns:
                    if regex.search(line):
                        found.append(f"`{old}` → `{new}`")
                if found:
                    hits.append(f"{key}:{line_no}：{'；'.join(found)}")
    return hits


def frontmatter_field(skill_md: Path, field: str) -> str | None:
    """解析 SKILL.md frontmatter 的单值字段（与五面检查的 name 解析同法）。"""
    header = skill_md.read_text(encoding="utf-8", errors="replace").split("---", 2)
    for line in (header[1] if len(header) > 1 else "").splitlines():
        match = re.match(rf"^\s*{field}:\s*(.+?)\s*$", line)
        if match:
            return match.group(1).strip().strip("'\"")
    return None


def modality_issues() -> list[str]:
    """I4：skills/**/*.md 与 skills/**/*.py 无 SHALL/MUST（tests 豁免）。"""
    issues: list[str] = []
    base = ROOT / "skills"
    if not base.is_dir():
        return issues
    for path in sorted(base.rglob("*")):
        if path.suffix not in (".md", ".py") or not path.is_file():
            continue
        key = rel(path)
        if key.startswith(I4_EXEMPT_PREFIX):
            continue
        in_fence = False
        text = path.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(text.splitlines(), start=1):
            if path.suffix == ".md":
                stripped = line.strip()
                if stripped.startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                # 反引号 token 提及豁免（对齐 check_norms #14 口径）
                line = re.sub(r"`[^`]*`", "", line)
            match = RE_MODAL_BAN.search(line)
            if match:
                issues.append(
                    f"{key}:{line_no}：出现 {match.group(0)}，应改用 [必须]/[禁止]/[推荐]"
                )
    return issues


def parse_frontmatter(skill_md: Path) -> tuple[dict | None, str]:
    """解析 SKILL.md 的 YAML frontmatter；返回 (映射或 None, 正文)。"""
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    parts = text.split("---", 2)
    body = parts[2] if len(parts) > 2 else ""
    if len(parts) < 3:
        return None, body
    try:
        data = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return None, body
    return (data if isinstance(data, dict) else None), body


def is_placeholder_skill(data: dict | None) -> bool:
    """占位自我声明豁免：description 含「占位」与「未实现」（D4：守卫不维护硬编码名单）。"""
    if not data:
        return False
    description = str(data.get("description", ""))
    return "占位" in description and "未实现" in description


CLOSEOUT_SKILLS = (
    "aind-feature-qualify",
    "aind-feature-admit",
    "aind-env-tidy",
    "aind-feature-discard",
)


def closeout_reference_issues() -> list[str]:
    """I9 收口链钩子：四个收口 skill 各自 [必须] 引用 closeout-orchestration.md 与 safety-redlines.md。

    守的纪律：`norms/core/AGENTS-skill.md` §四「skill 标准不复述规范正文」+ change
    `closeout-residue-surface` design D7——跨 skill 编排事实收敛到
    `_shared/references/closeout-orchestration.md` 单一正文、安全地板只留指针；
    钩子缺失即意味着正文回流进 SKILL（漂移起点）。
    """
    issues: list[str] = []
    for skill_dir in skill_dirs():
        if skill_dir.name not in CLOSEOUT_SKILLS:
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, body = parse_frontmatter(skill_md)
        if is_placeholder_skill(data):
            continue
        for needle in ("closeout-orchestration.md", "safety-redlines.md"):
            if needle not in body:
                issues.append(f"{rel(skill_md)}：缺收口链钩子（未引用 {needle}）")
    return issues


def _chapter_section(body: str, concept: str) -> str | None:
    """取指定二级标题下的正文（到下一个二级标题为止）；章不存在 -> None。"""
    m = re.search(rf"^##\s+.*{re.escape(concept)}.*$", body, re.M)
    if not m:
        return None
    rest = body[m.end():]
    m2 = re.search(r"^##\s", rest, re.M)
    return rest[:m2.start()] if m2 else rest


def _md_table_rows(section: str) -> list[list[str]]:
    """解析节内第一张 Markdown 表：返回 [表头行, 数据行...]；无表 -> []。"""
    rows: list[list[str]] = []
    for line in section.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(c and set(c) <= set("-: ") for c in cells):
                continue  # 分隔行
            rows.append(cells)
        elif rows:
            break  # 第一张表结束
    return rows


def input_table_issues() -> list[str]:
    """I6a / I6b：入参章须含结构化表（列闭集 + 取值闭集）。

    判据权威：`norms/core/AGENTS-skill.md` §三「入参表」；样例：`_shared/references/skill-input-contract.md`；本守卫是其实现面之一。
    """
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, body = parse_frontmatter(skill_md)
        if is_placeholder_skill(data):
            continue
        section = _chapter_section(body, "入参")
        if section is None:
            continue  # 章缺失由 chapter_issues 的章断言覆盖
        rows = _md_table_rows(section)
        if not rows:
            issues.append(
                f"{rel(skill_md)}：入参章缺结构化表（六列闭集见 references/skill-input-contract.md）")
            continue
        header, data_rows = rows[0], rows[1:]
        missing = [c for c in INPUT_TABLE_COLUMNS if c not in header]
        if missing:
            issues.append(f"{rel(skill_md)}：入参表缺列 {'、'.join(missing)}")
            continue
        col = {c: header.index(c) for c in INPUT_TABLE_COLUMNS}
        for row in data_rows:
            if len(row) <= max(col.values()):
                issues.append(f"{rel(skill_md)}：入参表行列数不足（表头 {len(header)} 列，行 {len(row)} 列）")
                continue
            required = row[col["必填"]].strip()
            absence = row[col["缺席行为"]].strip()
            if required not in INPUT_REQUIRED_VALUES:
                issues.append(
                    f"{rel(skill_md)}：入参表「必填」列取值 `{required}` 不在闭集"
                    f"（{ ' / '.join(INPUT_REQUIRED_VALUES) }）")
            if absence not in INPUT_ABSENCE_VALUES:
                issues.append(
                    f"{rel(skill_md)}：入参表「缺席行为」列取值 `{absence}` 不在闭集"
                    f"（{' / '.join(INPUT_ABSENCE_VALUES)}）")
    return issues


def binding_issues() -> list[str]:
    """I6c：引擎绑定可解析（脚本存在 + 参数解析段命中，或显式「不适用」）。

    判定口径见 `norms/core/AGENTS-skill.md` §三「参数解析段判据」。
    """
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, body = parse_frontmatter(skill_md)
        if is_placeholder_skill(data):
            continue
        section = _chapter_section(body, "入参")
        if section is None:
            continue
        rows = _md_table_rows(section)
        if not rows or "引擎绑定" not in rows[0]:
            continue  # 表 / 列缺失由 I6a / I6b 报
        col = rows[0].index("引擎绑定")
        for row in rows[1:]:
            if len(row) <= col:
                continue
            binding = row[col].strip().strip("`").strip()
            if not binding:
                issues.append(
                    f"{rel(skill_md)}：入参表「引擎绑定」列留空"
                    f"（[必须] 显式写绑定或「{INPUT_NOT_APPLICABLE}」）")
                continue
            if binding == INPUT_NOT_APPLICABLE:
                continue
            if binding.startswith("不适用"):
                issues.append(
                    f"{rel(skill_md)}：引擎绑定 `{binding}` 措辞非法（须精确写「{INPUT_NOT_APPLICABLE}」）")
                continue
            ok, why = _binding_ok(binding)
            if not ok:
                issues.append(f"{rel(skill_md)}：引擎绑定 `{binding}` 不可解析（{why}）")
    return issues


def input_note_issues() -> list[str]:
    """I6d：入参表上方须有一行说明（含「加载面零参数」）。

    判据：`norms/core/AGENTS-skill.md` §三「入参表」缓解条款（表上方 [必须] 一行说明）。
    位置判定：入参章第一张表（非分隔行的首个 `|` 行）之上、最近的非空行即为说明行。
    """
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, body = parse_frontmatter(skill_md)
        if is_placeholder_skill(data):
            continue
        section = _chapter_section(body, "入参")
        if section is None:
            continue  # 章缺失由 I6 章断言覆盖
        lines = section.splitlines()
        table_start = None
        for i, line in enumerate(lines):
            s = line.strip()
            if s.startswith("|") and s.endswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if all(c and set(c) <= set("-: ") for c in cells):
                    continue  # 分隔行不作表起点
                table_start = i
                break
        if table_start is None:
            continue  # 缺表由 I6a 报
        note = ""
        for j in range(table_start - 1, -1, -1):
            if lines[j].strip():
                note = lines[j]
                break
        if "加载面零参数" not in note:
            issues.append(
                f"{rel(skill_md)}：入参表上方缺说明行（I6d；须含「加载面零参数」，"
                f"判据见 norms/core/AGENTS-skill.md §三）")
    return issues


def _binding_ok(binding: str) -> tuple[bool, str]:
    """绑定 `<脚本路径> <参数串>` 可解析判定。"""
    tokens = binding.split()
    if not tokens:
        return False, "空绑定"
    script = ROOT / tokens[0]
    if not script.is_file():
        return False, f"脚本不存在：{tokens[0]}"
    try:
        text = script.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False, f"脚本不可读：{tokens[0]}"
    for tok in tokens[1:]:
        if tok.startswith("<") and tok.endswith(">"):
            continue  # 位置参数占位（<仓库根> / <change目录>）
        if tok.startswith("--"):
            if _flag_in_parsing_section(text, tok):
                continue
            return False, f"{tokens[0]} 参数解析段无 {tok}"
        if re.search(rf"^verb_{re.escape(tok)}\s*\(\)", text, re.M):
            continue
        return False, f"{tokens[0]} 无 verb_{tok}() 声明"
    return True, ""


def _flag_in_parsing_section(text: str, flag: str) -> bool:
    """参数是否出现在解析面：argparse 声明 / shell case 分支 / 字面比较。"""
    esc = re.escape(flag)
    patterns = (
        rf"add_argument\s*\(\s*['\"]{esc}",          # argparse
        rf"^\s*{esc}\s*[)|]",                        # case --x)  /  --x|--y)
        rf"(?:=|==)\s*['\"]{esc}['\"]",              # [ "$1" = "--x" ]
    )
    return any(re.search(p, text, re.M) for p in patterns)


def entry_anchor_issues() -> list[str]:
    """I9：执行入口锚点完整性（28 个 skill 全覆盖 / 域闭集 / 机械面最低线 / 指针不悬空）。

    权威表落 `_shared/references/safety-redlines.md` §一；成员集按 `skills/aind-*/` 目录推导，
    [禁止] 在本守卫写死清单。
    """
    issues: list[str] = []
    path = ROOT / ANCHOR_TABLE_FILE
    if not path.is_file():
        return [f"{ANCHOR_TABLE_FILE}：缺文件（执行入口权威表唯一落点）"]
    text = path.read_text(encoding="utf-8")
    section = _chapter_section(text, "执行入口")
    rows = _md_table_rows(section or "")
    if not rows:
        return [f"{ANCHOR_TABLE_FILE}：§一 缺「执行入口」权威表"]
    header = rows[0]
    missing = [c for c in ANCHOR_TABLE_COLUMNS if c not in header]
    if missing:
        return [f"{ANCHOR_TABLE_FILE}：权威表缺列 {'、'.join(missing)}"]
    col = {c: header.index(c) for c in ANCHOR_TABLE_COLUMNS}
    table: dict[str, dict[str, str]] = {}
    maxcol = max(col.values())
    for row in rows[1:]:
        if len(row) <= maxcol:
            issues.append(f"{ANCHOR_TABLE_FILE}：权威表行列数不足（表头 {len(header)} 列，行 {len(row)} 列）")
            continue
        name = row[col["skill"]].strip().strip("`")
        table[name] = {k: row[col[k]].strip().strip("`") for k in ANCHOR_TABLE_COLUMNS[1:]}

    dirs = {d.name: d for d in (ROOT / "skills").glob("aind-*")}
    for name in sorted(set(table) - set(dirs)):
        issues.append(f"{ANCHOR_TABLE_FILE}：权威表收录 `{name}` 但 skills/ 下无该目录")
    for name in sorted(set(dirs) - set(table)):
        body = ""
        md = dirs[name] / "SKILL.md"
        if md.is_file():
            _, body = parse_frontmatter(md)
        if "safety-redlines.md" in body and "§一" in body:
            issues.append(f"{ANCHOR_TABLE_FILE}：悬空指针——`{name}` 入口章引用 §一，但权威表不含自身")
        else:
            issues.append(f"{ANCHOR_TABLE_FILE}：`{name}` 未入权威表（执行入口无权威）")

    for name, row in sorted(table.items()):
        domain, mech = row["锚点域"], row["机械面"]
        if domain not in ANCHOR_DOMAINS:
            issues.append(f"{ANCHOR_TABLE_FILE}：`{name}` 锚点域 `{domain}` 不在闭集（{' / '.join(ANCHOR_DOMAINS)}）")
        if mech not in ANCHOR_MECH_FACES:
            issues.append(f"{ANCHOR_TABLE_FILE}：`{name}` 机械面 `{mech}` 不在闭集（{' / '.join(ANCHOR_MECH_FACES)}）")
        if domain == "governance" and mech == ANCHOR_NO_MECH:
            issues.append(f"{ANCHOR_TABLE_FILE}：`{name}` 属 governance 域，机械面 [必须] 为 G1 或 Step 0")
        if mech == ANCHOR_NO_MECH and name in dirs:
            md = dirs[name] / "SKILL.md"
            if md.is_file():
                data, body = parse_frontmatter(md)
                if not is_placeholder_skill(data):
                    entry = _chapter_section(body, "执行入口") or ""
                    if "entry_fingerprint" not in entry and "执行指纹" not in entry:
                        issues.append(
                            f"{rel(md)}：机械面为「{ANCHOR_NO_MECH}」但入口章缺指纹义务句"
                            f"（[必须] 落 `entry_fingerprint` 或被指认判据写明）")
    return issues


def chapter_issues() -> list[str]:
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, body = parse_frontmatter(skill_md)
        if is_placeholder_skill(data):
            continue
        headings = [
            line.strip()[2:].strip()
            for line in body.splitlines()
            if re.match(r"^##\s+\S", line)
        ]
        for concept, patterns in CHAPTER_PATTERNS:
            if not any(pattern in heading for heading in headings for pattern in patterns):
                issues.append(f"{rel(skill_md)}：缺「{concept}」章")
    issues.extend(input_table_issues())
    issues.extend(input_note_issues())
    return issues


def frontmatter_issues() -> list[str]:
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        data, _ = parse_frontmatter(skill_md)
        if data is None:
            issues.append(f"{rel(skill_md)}：frontmatter 缺失或非映射")
            continue
        if is_placeholder_skill(data):
            continue
        for field in sorted(set(data) - TOP_LEVEL_FIELDS):
            issues.append(f"{rel(skill_md)}：frontmatter 顶层字段 `{field}` 不在许可集")
        version = data.get("version")
        if version in (None, ""):
            issues.append(f"{rel(skill_md)}：frontmatter 缺 version")
        elif not _VERSION_RE.match(str(version).strip()):
            issues.append(f"{rel(skill_md)}：version 形态非法（须 x.y.z）：{version}")
        metadata = data.get("metadata")
        if metadata is not None and not isinstance(metadata, dict):
            issues.append(f"{rel(skill_md)}：metadata 非映射")
        elif isinstance(metadata, dict):
            for field in sorted(set(metadata) - METADATA_FIELDS):
                issues.append(f"{rel(skill_md)}：metadata 子键 `{field}` 不在许可集")
    return issues


def fence_outside_text(text: str) -> str:
    """取顶层 fence 开始前的说明区（按行首匹配——说明区内含反引号示例不误切）。"""
    return re.split(r"(?m)^`{3,}\S*\s*$", text)[0]


def template_audience_issues() -> list[str]:
    """I8：每份模板 [必须] 含受众面声明行（fence 外，见 norms/core/AGENTS-writing.md §11.1）。"""
    issues: list[str] = []
    for root in TEMPLATE_ROOTS:
        if not root.is_dir():
            issues.append(f"{rel(root)}：模板根缺失")
            continue
        files = sorted(root.rglob("*.md")) + sorted(
            p for p in root.iterdir() if p.is_file() and p.suffix == ".template"
        )
        for path in files:
            if path.name == "README.md":
                continue
            outside = fence_outside_text(path.read_text(encoding="utf-8"))
            if "受众面" not in outside:
                issues.append(f"{rel(path)}：模板缺受众面声明行（fence 外，见 norms/core/AGENTS-writing.md §11.1）")
    return issues


MODE_HEADER = "| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |"
VALID_LINES = {"交付", "环境", "知识", "治理", "分发"}
VALID_POWERS = {"observe", "assess", "prepare", "execute", "gate", "destroy"}
VALID_CONTRACTS = {
    "report",
    "evidence",
    "declaration",
    "ledger",
    "reclaim",
    "safety",
    "verification",
    "norm-ownership",
    "readiness",
}
SKILL_TYPE_LABELS = ("流程类", "能力类", "入口层")


def mode_issues() -> list[str]:
    """I9：每个 skill 至少一个 mode；类型逐 mode 声明；flow 有终态与门，capability 无门；
    线 / 路径 token / 契约族 / 禁 skill 级类型标签。"""
    issues: list[str] = []
    for skill_dir in skill_dirs():
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            continue
        text = skill_md.read_text(encoding="utf-8")
        for label in SKILL_TYPE_LABELS:
            if label in text:
                issues.append(f"{rel(skill_md)}：出现 skill 级类型标签「{label}」")
        if "**模式**" not in text:
            if "【占位·未实现】" in text:
                continue
            issues.append(f"{rel(skill_md)}：缺「模式」表")
            continue
        lines = text.splitlines()
        header_index = next((i for i, line in enumerate(lines) if line.strip() == MODE_HEADER), None)
        if header_index is None:
            issues.append(f"{rel(skill_md)}：模式表头不合规")
            continue
        rows: list[list[str]] = []
        for line in lines[header_index + 2 :]:
            if not line.startswith("|"):
                break
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) != 7:
                issues.append(f"{rel(skill_md)}：模式行列数 {len(cells)} ≠ 7")
                continue
            rows.append(cells)
        if not rows:
            issues.append(f"{rel(skill_md)}：模式表为空")
            continue
        ids: set[str] = set()
        for cells in rows:
            mode_id, mode_type, line, path, terminal, gate, contracts = cells
            mode_id = mode_id.strip("` ")
            if not mode_id:
                issues.append(f"{rel(skill_md)}：mode id 为空")
            if mode_id in ids:
                issues.append(f"{rel(skill_md)}：mode id 重复 {mode_id}")
            ids.add(mode_id)
            if mode_type not in {"流程", "能力"}:
                issues.append(f"{rel(skill_md)}：{mode_id} 类型非法 {mode_type}")
                continue
            line_root = line.split(".", 1)[0].strip()
            if line_root not in VALID_LINES:
                issues.append(f"{rel(skill_md)}：{mode_id} 线非法 {line}")
            if not path:
                issues.append(f"{rel(skill_md)}：{mode_id} 路径为空")
            else:
                tokens = [token.strip().strip("`") for token in path.split("→") if token.strip()]
                invalid = [token for token in tokens if token not in VALID_POWERS]
                if invalid:
                    issues.append(f"{rel(skill_md)}：{mode_id} 路径 token 非法 {invalid}")
            if contracts != "—":
                items = [item.strip() for item in contracts.split(",") if item.strip()]
                invalid_contracts = [item for item in items if item not in VALID_CONTRACTS]
                if invalid_contracts:
                    issues.append(f"{rel(skill_md)}：{mode_id} 契约非法 {invalid_contracts}")
            if mode_type == "流程":
                if terminal == "—" or gate == "—":
                    issues.append(f"{rel(skill_md)}：{mode_id} 流程缺终态或门")
            else:
                if terminal != "—" or gate != "—":
                    issues.append(f"{rel(skill_md)}：{mode_id} 能力不应有终态或门")
                if "gate" in path:
                    issues.append(f"{rel(skill_md)}：{mode_id} 能力路径不应含 gate")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="skill 契约守卫")
    parser.add_argument("--check-allow", action="store_true", help="只校验旧名台账的 allow 条目")
    args = parser.parse_args()

    ledger = load_ledger()
    if args.check_allow:
        _, allow_problems = allow_paths(ledger)
        for issue in allow_problems:
            print(f"{TAG} {issue}")
        print(f"{TAG} allow 校验：{len(allow_problems)} 处问题")
        return 1 if allow_problems else 0

    surfaces = four_surface_issues()
    names = old_name_hits(ledger) + retired_ledger_structure_issues()
    modal = modality_issues()
    chapters = chapter_issues()
    bindings = binding_issues()
    anchors = entry_anchor_issues()
    frontmatter = frontmatter_issues()
    templates = template_audience_issues()
    modes = mode_issues()
    closeout = closeout_reference_issues()

    for issue in surfaces:
        print(f"{TAG} 四面：{issue}")
    for issue in names:
        print(f"{TAG} 旧名：{issue}")
    for issue in modal:
        print(f"{TAG} 模态：{issue}")
    for issue in chapters:
        print(f"{TAG} 章结构：{issue}")
    for issue in bindings:
        print(f"{TAG} 引擎绑定：{issue}")
    for issue in anchors:
        print(f"{TAG} 入口锚点：{issue}")
    for issue in frontmatter:
        print(f"{TAG} frontmatter：{issue}")
    for issue in templates:
        print(f"{TAG} 模板声明：{issue}")
    for issue in modes:
        print(f"{TAG} 模式：{issue}")
    for issue in closeout:
        print(f"{TAG} 收口链：{issue}")

    total = (
        len(surfaces)
        + len(names)
        + len(modal)
        + len(chapters)
        + len(bindings)
        + len(anchors)
        + len(frontmatter)
        + len(templates)
        + len(modes)
        + len(closeout)
    )
    print(
        f"{TAG} 契约守卫：{total} 处命中（四面 {len(surfaces)} / 旧名 {len(names)} / "
        f"模态 {len(modal)} / 章结构 {len(chapters)} / 引擎绑定 {len(bindings)} / 入口锚点 {len(anchors)} / "
        f"frontmatter {len(frontmatter)} / "
        f"模板声明 {len(templates)} / 模式 {len(modes)} / 收口链 {len(closeout)}）"
    )
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
