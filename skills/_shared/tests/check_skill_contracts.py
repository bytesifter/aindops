#!/usr/bin/env python3
"""skill 契约守卫：五面一致性 + 旧名扫描 + 指针式 spec + 模态统一 + 章结构 + frontmatter 许可集。

五条不变式（均不写死具体 skill 清单，按目录与台账推导）：

- I1 五面：`skills/<s>/` = `SKILL.md` 的 `name` = `openspec/specs/<s>/` =
  `.opencode/commands/<s>.md` = `.opencode/skills/<s>/`。
- I2 旧名：`norms/retired-names.yaml` 的 `retired` 不得出现在活跃面；
  `allow` 中的路径豁免（必须带 reason）。
- I3 指针式：每份 `openspec/specs/and-*/spec.md` 含
  `### Requirement: 行为标准权威指针` 与「不复述行为规则正文」；
  Purpose 含「行为标准唯一权威」或「采用声明与指针」。
- I4 模态：`skills/**/*.md` 与 `skills/**/*.py` 无 `SHALL` / `MUST`
  （大小写敏感，正则与 check_norms #14 同源）；md 侧 fenced code block
  与行内代码豁免；`skills/_shared/tests/` 豁免（守卫脚本词表 / 用例自指）。
- I5 对齐：`openspec/specs/and-*/spec.md` 携带「对齐版本:」行时，
  其值必须等于对应 `SKILL.md` frontmatter 的 `version`；
  requirement 数 >1 的行为契约式 spec 必须携带该行。
- I6 章结构：`SKILL.md` 正文必含九章概念章（`norms/AGENTS-skill.md` §三「正文必须含章」）；
  概念→标题包含模式匹配，flow 家族变体标题（如 `停止（目标塌）`、`需要做的事（义务）`）合法。
- I7 frontmatter：字段许可集（§三：必含 `name`/`version`/`description`，可含 `metadata`；
  metadata 子键 `requires` / `distribute`——后者为 §二「仅本仓」正式标记）；超集报错。

豁免：占位 skill 以 description 含「占位」「未实现」自我声明，豁免 I4-I7
（I1-I3 沿用既有 `PLACEHOLDER` 常量机制）。`_shared` 非 skill，天然不在扫描面。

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
LEDGER = ROOT / "norms" / "retired-names.yaml"
TAG = "[skill-contracts]"
PLACEHOLDER = "and-version-release"
NON_SKILL = "_shared"

# I4 模态：与 check_norms.py RE_SHALL_MUST 同源（大小写敏感，NOT 变体在前）
RE_MODAL_BAN = re.compile(r"\b(SHALL NOT|SHALL|MUST NOT|MUST)\b")
# I4 豁免：守卫脚本自身的词表定义 / 正则字面量 / 测试用例（自指内容）
I4_EXEMPT_PREFIX = "skills/_shared/tests/"
# I5 对齐：spec 内「对齐版本: <v>」行与 requirement 标题
ALIGN_LINE_RE = re.compile(r"^对齐版本:\s*(\S+)\s*$", re.M)
REQUIREMENT_HEAD_RE = re.compile(r"^### Requirement:", re.M)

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
    "openspec/specs/**/*.md",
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


def skill_dirs() -> list[Path]:
    base = ROOT / "skills"
    if not base.is_dir():
        return []
    return [
        entry
        for entry in sorted(base.iterdir())
        if entry.is_dir() and entry.name.startswith("and-")
    ]


def five_surface_issues() -> list[str]:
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
        if name != PLACEHOLDER and not (ROOT / "openspec" / "specs" / name).is_dir():
            issues.append(f"openspec/specs/{name}/（缺对应 spec）")
        command = ROOT / ".opencode" / "commands" / f"{name}.md"
        if not command.is_file():
            issues.append(f"{rel(command)}（缺 command）")
        copy = ROOT / ".opencode" / "skills" / name
        if not copy.is_dir():
            issues.append(f"{rel(copy)}/（缺副本）")

    # 反向：spec 有、skill 无
    specs = ROOT / "openspec" / "specs"
    if specs.is_dir():
        for entry in sorted(specs.iterdir()):
            if entry.is_dir() and entry.name.startswith("and-"):
                if not (ROOT / "skills" / entry.name / "SKILL.md").is_file():
                    issues.append(f"openspec/specs/{entry.name}/（无对应 skill）")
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


def pointer_issues() -> list[str]:
    issues: list[str] = []
    specs = ROOT / "openspec" / "specs"
    if not specs.is_dir():
        return issues
    for entry in sorted(specs.iterdir()):
        if not entry.is_dir() or not entry.name.startswith("and-"):
            continue
        if entry.name == PLACEHOLDER:
            continue
        spec = entry / "spec.md"
        if not spec.is_file():
            issues.append(f"openspec/specs/{entry.name}/spec.md（缺 spec）")
            continue
        text = spec.read_text(encoding="utf-8", errors="replace")
        has_pointer = any(
            phrase in text
            for phrase in ("行为标准唯一权威", "唯一权威标准", "行为标准权威指针", "采用声明与指针")
        )
        has_no_restate = any(
            phrase in text
            for phrase in ("不复述行为规则正文", "不复述行为正文")
        )
        if not has_pointer:
            issues.append(f"openspec/specs/{entry.name}/spec.md：未声明行为标准权威 / 采用声明与指针")
        if not has_no_restate:
            issues.append(f"openspec/specs/{entry.name}/spec.md：缺「不复述行为规则正文」声明")
    return issues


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


def spec_alignment_issues() -> list[str]:
    """I5：and-* spec 的对齐版本声明与 SKILL.md version 等值校验。"""
    issues: list[str] = []
    specs = ROOT / "openspec" / "specs"
    if not specs.is_dir():
        return issues
    for entry in sorted(specs.iterdir()):
        if not entry.is_dir() or not entry.name.startswith("and-"):
            continue
        if entry.name == PLACEHOLDER:
            continue
        spec = entry / "spec.md"
        if not spec.is_file():
            issues.append(f"openspec/specs/{entry.name}/spec.md（缺 spec，无法校验对齐版本）")
            continue
        text = spec.read_text(encoding="utf-8", errors="replace")
        req_count = len(REQUIREMENT_HEAD_RE.findall(text))
        align = ALIGN_LINE_RE.search(text)
        if align is None:
            if req_count > 1:
                issues.append(
                    f"openspec/specs/{entry.name}/spec.md：契约式 spec"
                    f"（requirement {req_count} 条）缺「对齐版本:」行"
                )
            continue  # 纯指针式 spec 可不携带
        declared = align.group(1)
        skill_md = ROOT / "skills" / entry.name / "SKILL.md"
        if not skill_md.is_file():
            issues.append(
                f"openspec/specs/{entry.name}/spec.md：无对应 SKILL.md，无法比对对齐版本 {declared}"
            )
            continue
        version = frontmatter_field(skill_md, "version")
        if version is None:
            issues.append(
                f"skills/{entry.name}/SKILL.md：frontmatter 缺 version，"
                f"无法比对 spec 对齐版本 {declared}"
            )
        elif version != declared:
            issues.append(
                f"openspec/specs/{entry.name}/spec.md：对齐版本 {declared} 不等于 "
                f"SKILL.md version {version}"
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
        metadata = data.get("metadata")
        if metadata is not None and not isinstance(metadata, dict):
            issues.append(f"{rel(skill_md)}：metadata 非映射")
        elif isinstance(metadata, dict):
            for field in sorted(set(metadata) - METADATA_FIELDS):
                issues.append(f"{rel(skill_md)}：metadata 子键 `{field}` 不在许可集")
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

    five = five_surface_issues()
    names = old_name_hits(ledger)
    pointers = pointer_issues()
    modal = modality_issues()
    sync = spec_alignment_issues()
    chapters = chapter_issues()
    frontmatter = frontmatter_issues()

    for issue in five:
        print(f"{TAG} 五面：{issue}")
    for issue in names:
        print(f"{TAG} 旧名：{issue}")
    for issue in pointers:
        print(f"{TAG} 指针式：{issue}")
    for issue in modal:
        print(f"{TAG} 模态：{issue}")
    for issue in sync:
        print(f"{TAG} 对齐：{issue}")
    for issue in chapters:
        print(f"{TAG} 章结构：{issue}")
    for issue in frontmatter:
        print(f"{TAG} frontmatter：{issue}")

    total = (len(five) + len(names) + len(pointers) + len(modal) + len(sync) + len(chapters) + len(frontmatter))
    print(
        f"{TAG} 契约守卫：{total} 处命中（五面 {len(five)} / 旧名 {len(names)} / "
        f"指针式 {len(pointers)} / 模态 {len(modal)} / 对齐 {len(sync)} / "
        f"章结构 {len(chapters)} / frontmatter {len(frontmatter)}）"
    )
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
