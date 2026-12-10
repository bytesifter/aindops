#!/usr/bin/env python3
"""skill 加载面预算守卫（D-45，基线棘轮 + 新 skill 上限）。

判据：
  - 存量 skill：`SKILL.md` 字节数 ≤ 基线；frontmatter `description` 字符数 ≤ 基线。
  - 新增 skill（基线无）：`SKILL.md` ≤ NEW_SKILL_MAX_BYTES；`description` ≤ NEW_SKILL_MAX_DESC。
  - 总量：全部 `SKILL.md` 字节和 ≤ 基线总量。
  - 有意增改：`--update` 重写基线（须在 change 中说明理由）。

用法：
    python check_skill_budget.py [root]
    python check_skill_budget.py --update [root]

退出码：0 通过；1 超预算 / 结构问题；2 基线缺失或非法。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASELINE = Path(__file__).resolve().parent / "skill_surface_budget.json"
DESC_RE = re.compile(r"^\s*description:\s*(.*)$", re.M)
NEW_SKILL_MAX_BYTES = 3072
NEW_SKILL_MAX_DESC = 200
TAG = "[skill-budget]"


def scan(root: Path) -> dict:
    """扫描 `<root>/skills/aind-*`，返回 {skill: {skill_md_bytes, description_chars}}。"""
    rows: dict[str, dict] = {}
    for skill_dir in sorted((Path(root) / "skills").glob("aind-*")):
        md = skill_dir / "SKILL.md"
        if not md.is_file():
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        desc = ""
        parts = text.split("---", 2)
        if len(parts) > 1:
            match = DESC_RE.search(parts[1])
            if match:
                desc = match.group(1).strip().strip('"').strip("'")
        rows[skill_dir.name] = {
            "skill_md_bytes": md.stat().st_size,
            "description_chars": len(desc),
        }
    return rows


def check(root: Path, baseline: dict) -> list[str]:
    findings: list[str] = []
    current = scan(root)
    base_skills = baseline.get("skills") or {}
    for name, row in current.items():
        base = base_skills.get(name)
        if base is None:
            if row["skill_md_bytes"] > NEW_SKILL_MAX_BYTES:
                findings.append(
                    f"{name} 新增 skill SKILL.md {row['skill_md_bytes']}B > {NEW_SKILL_MAX_BYTES}B"
                )
            if row["description_chars"] > NEW_SKILL_MAX_DESC:
                findings.append(
                    f"{name} 新增 skill description {row['description_chars']} 字 > {NEW_SKILL_MAX_DESC}"
                )
            continue
        if row["skill_md_bytes"] > base["skill_md_bytes"]:
            findings.append(
                f"{name} SKILL.md 增长 {base['skill_md_bytes']}→{row['skill_md_bytes']}B"
            )
        if row["description_chars"] > base["description_chars"]:
            findings.append(
                f"{name} description 增长 {base['description_chars']}→{row['description_chars']} 字"
            )
    total = sum(r["skill_md_bytes"] for r in current.values())
    if total > baseline.get("total_skill_md_bytes", 0):
        findings.append(f"SKILL.md 总量 {baseline.get('total_skill_md_bytes')}→{total}B")
    return findings


def write_baseline(root: Path) -> Path:
    rows = scan(root)
    data = {
        "schema": "skill-surface-budget/v1",
        "total_skill_md_bytes": sum(r["skill_md_bytes"] for r in rows.values()),
        "skills": rows,
    }
    BASELINE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return BASELINE


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="skill 加载面预算守卫（D-45）")
    ap.add_argument("root", nargs="?", default=str(ROOT))
    ap.add_argument("--update", action="store_true", help="按当前状态重写基线")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if args.update:
        print(f"{TAG} 基线已更新：{write_baseline(root)}")
        return 0
    if not BASELINE.is_file():
        print(f"{TAG} 基线缺失：{BASELINE}", file=sys.stderr)
        return 2
    try:
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"{TAG} 基线非法：{error}", file=sys.stderr)
        return 2
    findings = check(root, baseline)
    if findings:
        print(f"{TAG} 超预算：")
        for finding in findings:
            print(f"  - {finding}")
        return 1
    print(f"{TAG} OK（{len(baseline.get('skills') or {})} 个 skill）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
