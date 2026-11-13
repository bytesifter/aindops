#!/usr/bin/env python3
"""check_docs.py —— 2.x 文档地图 / 元数据 / 链接 / 旧 taxonomy 残留校验（纯标准库）

判据：
  - `docs/README.md` 含 6 类文档行；
  - `docs/**/*.md` 均有 `**最后更新**` 与 `**版本**`；
  - 相对链接可达；
  - 不含旧 taxonomy 残留（business.md / application.md / data.md / skill-system / ops-skills-manual / 四业务域 / 13 skill / 三时间线）。

用法：python check_docs.py [root]
退出码：0 通过；1 findings；2 根/地图缺失。
"""

import re
import sys
from pathlib import Path

DOC_TYPES = ("charter", "architecture", "technical", "guide", "reference", "getting-started")
LEGACY = (
    "business.md",
    "application.md",
    "data.md",
    "skill-system/",
    "ops-skills-manual",
    "四业务域",
    "13 skill",
    "三时间线",
)
LINK_RE = re.compile(r"\]\(([^)]+)\)")


def check(root: Path) -> tuple[list[str], int]:
    docs = root / "docs"
    readme = docs / "README.md"
    findings: list[str] = []
    if not docs.is_dir():
        return [f"docs 目录缺失：{docs}"], 2
    if not readme.is_file():
        return [f"文档地图缺失：{readme}"], 2
    readme_text = readme.read_text(encoding="utf-8")
    for doc_type in DOC_TYPES:
        if f"| **{doc_type}** |" not in readme_text:
            findings.append(f"docs/README.md：缺文档类型行 {doc_type}")

    for path in sorted(docs.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "**最后更新**" not in text:
            findings.append(f"{path.relative_to(root)}：缺「最后更新」")
        if "**版本**" not in text:
            findings.append(f"{path.relative_to(root)}：缺「版本」")
        for match in LINK_RE.finditer(text):
            link = match.group(1).strip()
            if link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = link.split("#", 1)[0]
            if not target:
                continue
            if not (path.parent / target).resolve().exists():
                findings.append(f"{path.relative_to(root)}：链接不可达 {link}")
        for legacy in LEGACY:
            if legacy in text:
                findings.append(f"{path.relative_to(root)}：旧 taxonomy 残留 {legacy}")
    return findings, (1 if findings else 0)


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) >= 2 else Path(__file__).resolve().parents[3]
    findings, rc = check(root)
    for finding in findings:
        print(f"[docs] {finding}")
    if rc == 0:
        print("[docs] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
