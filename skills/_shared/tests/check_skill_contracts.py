#!/usr/bin/env python3
"""skill 契约守卫：五面一致性 + 旧名扫描 + 指针式 spec。

三条不变式（均不写死具体 skill 清单，按目录与台账推导）：

- I1 五面：`skills/<s>/` = `SKILL.md` 的 `name` = `openspec/specs/<s>/` =
  `.opencode/commands/<s>.md` = `.opencode/skills/<s>/`。
- I2 旧名：`norms/retired-names.yaml` 的 `retired` 不得出现在活跃面；
  `allow` 中的路径豁免（必须带 reason）。
- I3 指针式：每份 `openspec/specs/and-*/spec.md` 含
  `### Requirement: 行为标准权威指针` 与「不复述行为规则正文」；
  Purpose 含「行为标准唯一权威」或「采用声明与指针」。

跳过：`_shared`（非 skill）、`and-version-release`（占位、无 spec）。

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

    for issue in five:
        print(f"{TAG} 五面：{issue}")
    for issue in names:
        print(f"{TAG} 旧名：{issue}")
    for issue in pointers:
        print(f"{TAG} 指针式：{issue}")

    total = len(five) + len(names) + len(pointers)
    print(f"{TAG} 契约守卫：{total} 处命中（五面 {len(five)} / 旧名 {len(names)} / 指针式 {len(pointers)}）")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
