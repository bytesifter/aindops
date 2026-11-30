#!/usr/bin/env python3
"""宿主边界表行集守卫（对象行集 ≡ A 表闭集 ∪ 预留白名单；格值闭集校验）。

用法：python check_host_boundary_rows.py [root]
- 解析 `skills/_shared/references/lifecycle-object-contract.md` A 表 object_type 闭集；
- 解析 `skills/_shared/references/host-boundary.md` 触达区 / 非触达区行（种类：对象 / 预留 / 设施）；
- 断言：A 表每行在边界表有行；边界表对象行不出闭集 ∪ 白名单（child-session，F-151 合并后摘除）；
  设施行 [禁止] 与 A 表对象重名；触达 / 非触达区机械归属格 ∈ 格值闭集（宿主通道 / AINDops面 / 双轨 / N/A（理由））。
rc=0 通过；任何违例 rc=1。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_lifecycle_object_list import parse_contract  # noqa: E402

TAG = "[host-boundary-rows]"

RESERVED = {"child-session"}  # 预留白名单（F-151 落地后摘除）
FACILITY_KIND = {"设施"}
CELL_VALUES = ("宿主通道", "AINDops面", "双轨")
CELL_NA = "N/A（"


def _is_table_row(line: str) -> bool:
    return line.strip().startswith("|") and not re.match(r"^\s*\|[\s:|-]+\|\s*$", line)


def _split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_boundary(path: Path) -> tuple[dict, list[str], list[str]]:
    """返回 (rows: name->{kind, cells}, issues, facility_names)。"""
    rows: dict[str, dict] = {}
    issues: list[str] = []
    section = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("## 三、"):
            section = "touch"
            continue
        if line.startswith("## 四、"):
            section = "untouched"
            continue
        if line.startswith("## ") and section is not None and not (
            line.startswith("## 三、") or line.startswith("## 四、")
        ):
            section = None
        if not _is_table_row(line):
            continue
        cells = _split_row(line)
        if section == "touch":
            if len(cells) >= 9 and cells[0] != "行":
                rows[cells[0]] = {"kind": cells[1], "cells": cells[2:], "section": "touch"}
        elif section == "untouched":
            if len(cells) >= 8 and cells[0] != "行":
                rows[cells[0]] = {"kind": "对象", "cells": cells[1:], "section": "untouched"}
    if not rows:
        issues.append("边界表未解析到任何行（触达区 / 非触达区为空）")
    facility = [n for n, r in rows.items() if r["kind"] in FACILITY_KIND]
    return rows, issues, facility


def check_cells(name: str, row: dict, issues: list[str]) -> None:
    cells = row["cells"]
    if row["section"] == "touch":
        action_cells = cells[:6]
        base = r"^(宿主通道|AINDops面|双轨|N/A（[^）]+）)(（[^）]+）)?$"  # 触达区闭集；N/A 必带理由
    else:
        action_cells = cells[:6]
        base = r"^(AINDops面|N/A)(（[^）]+）)?$"  # 非触达区：宿主无通道区，[禁止] 宿主通道 / 双轨漏入
        if len(cells) >= 7 and "零例外确认" not in cells[6]:
            issues.append(f"`{name}` 非触达区注记未履行确认义务（须含「零例外确认」或记例外）")
    for idx, cell in enumerate(action_cells):
        if re.match(base, cell):
            continue
        issues.append(
            f"`{name}` 第 {idx + 1} 动作格非法：{cell}"
            f"（口径：{'宿主通道 / AINDops面 / 双轨（可带括注）' if row['section'] == 'touch' else 'AINDops面 / N/A（可带括注）'}）"
        )


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) >= 2 else Path(__file__).resolve().parents[3]
    contract = root / "skills" / "_shared" / "references" / "lifecycle-object-contract.md"
    boundary = root / "skills" / "_shared" / "references" / "host-boundary.md"
    issues: list[str] = []
    for label, path in (("契约", contract), ("边界表", boundary)):
        if not path.is_file():
            print(f"{TAG} {label}缺失：{path}")
            return 1
    objects, _, parse_issues, _ = parse_contract(contract)
    issues.extend(parse_issues)
    rows, boundary_issues, facility = parse_boundary(boundary)
    issues.extend(boundary_issues)
    if issues:
        for item in issues:
            print(f"{TAG} - {item}")
        return 1

    object_rows = {n for n, r in rows.items() if r["kind"] not in FACILITY_KIND}
    reserved_in_table = object_rows & RESERVED
    for otype in sorted(objects):
        if otype not in object_rows:
            issues.append(f"A 表对象 `{otype}` 未在边界表立行")
    extra = sorted(object_rows - set(objects) - RESERVED)
    for name in extra:
        issues.append(f"边界表行 `{name}` 不在 A 表闭集且不在预留白名单")
    for name in sorted(facility):
        if name in objects:
            issues.append(f"设施行 `{name}` 与 A 表对象重名（升格对象须改种类并移出设施）")

    for name, row in sorted(rows.items()):
        check_cells(name, row, issues)

    if issues:
        print(f"{TAG} {len(issues)} 处问题：")
        for item in issues:
            print(f"{TAG} - {item}")
        return 1
    print(
        f"{TAG} OK（A={len(objects)} 对象 / 边界表对象行={len(object_rows)}"
        f"（预留 {len(reserved_in_table)}）/ 设施行={len(facility)}）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
