#!/usr/bin/env python3
"""规范地图对拍：`docs/reference/norm-map.md` ↔ 根 `AGENTS.md` §二 ↔ `norms/` 目录。

判据（change `align-norm-four-layers` design D8）：
1. 三方一致：§二 声明的每个 norms 成员在目录存在，且在地图出现且仅出现一次；
2. 地图不得引用不存在的文件；
3. 地图「层」标签与 §二 一致（core / flow / team / 取值面）；
4. 地图不得收非成员（README 等目录说明）。

用法：python skills/_shared/tests/check_norm_map.py [规范体系根，缺省 .]
退出码：0 = 绿；1 = 红（findings 打印）。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LAYER_LABEL = {"核心层": "core", "流程层": "flow", "团队层": "team"}
MAP_LAYERS = {"core", "flow", "team", "取值面"}
PATH_RE = re.compile(r"\.\/norms\/(?:core|flow|team)?\/?[A-Za-z0-9._<>-]+\.(?:md|yaml)")


def norm_members(root: Path):
    """norms 成员：排除目录说明 README。"""
    out = set()
    nd = root / "norms"
    for p in nd.rglob("*"):
        if not p.is_file() or p.suffix not in (".md", ".yaml"):
            continue
        if p.name == "README.md":
            continue
        out.add("./" + p.relative_to(root).as_posix())
    return out


def declared_layers(root: Path):
    """§二 声明：path -> 层。"""
    doc = root / "AGENTS.md"
    text = doc.read_text(encoding="utf-8")
    start = text.find("## 二、")
    end = text.find("## 三、")
    sec = text[start:end]
    layers = {}
    for line in sec.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if not cells:
            continue
        layer = None
        for c in cells:
            if c.startswith("取值面"):
                layer = "取值面"
            elif c in LAYER_LABEL:
                layer = LAYER_LABEL[c]
        if layer is None:
            continue
        for c in cells:
            m = PATH_RE.search(c)
            if m and '<' not in m.group(0):
                layers[m.group(0)] = layer
                break
    # <lang> 占位展开
    for p in (root / "norms" / "team").glob("AGENTS-code-*.md"):
        layers.setdefault("./" + p.relative_to(root).as_posix(), "team")
    return layers


def map_entries(root: Path):
    """地图条目：path -> 层（重复出现记入 duplicates）。"""
    path = root / "docs" / "reference" / "norm-map.md"
    if not path.is_file():
        return {}, []
    entries, dup = {}, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        m = PATH_RE.search(line)
        if not m:
            continue
        p = m.group(0)
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        layer = None
        for c in cells:
            if c in MAP_LAYERS:
                layer = c
                break
        if p in entries:
            dup.append(p)
        entries[p] = layer
    return entries, dup


def main(argv: list[str]) -> int:
    root = Path(argv[0]).resolve() if argv else Path(".").resolve()
    findings: list[str] = []
    members = norm_members(root)
    declared = declared_layers(root)
    entries, dup = map_entries(root)

    for p in sorted(members - set(declared)):
        findings.append(f"{p}：目录存在但 §二 未声明")
    for p in sorted(set(declared) - members):
        findings.append(f"{p}：§二 声明但目录不存在")
    for p in sorted(members - set(entries)):
        findings.append(f"{p}：目录存在但 norm-map 未收录")
    for p in sorted(set(entries) - members):
        findings.append(f"{p}：norm-map 收录但目录不存在（或为目录说明）")
    for p, layer in sorted(entries.items()):
        want = declared.get(p)
        if want and layer != want:
            findings.append(f"{p}：层标签 {layer} ≠ §二 {want}")
        if layer is None:
            findings.append(f"{p}：norm-map 行缺层标签（core / flow / team / 取值面）")
    for p in dup:
        findings.append(f"{p}：norm-map 重复收录")

    for item in findings:
        print(f"[norm-map] {item}")
    if findings:
        return 1
    print(f"[norm-map] OK（成员 {len(members)} 件；地图 {len(entries)} 行）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
