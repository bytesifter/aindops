#!/usr/bin/env python3
"""BOM 守卫：受管面无 UTF-8 BOM（首 3 字节 `EF BB BF`）。

受管面是**白名单**（只扫 `MANAGED_DIRS`）；新增受管目录 [必须] 同轮加入该清单。
排除面不靠黑名单：`dev-notes/`（治理证据与冻结迭代报告）与 `openspec/`（变更工作台，归档工件冻结）
不在白名单内，天然不被扫描——改写它们会撞「[禁止] 历史重写」与「冻结报告不回改」。

用法：python check_bom_free.py [仓库根]（缺省当前目录）
"""
import sys
from pathlib import Path

BOM = b"\xef\xbb\xbf"
MANAGED_DIRS = ("norms", "skills", "cli", "deploy", "docs", "articles", "scripts")
SUFFIXES = (".md", ".py", ".sh", ".yaml", ".yml", ".json", ".ps1", ".mjs", ".js")


def iter_managed(root: Path):
    for name in MANAGED_DIRS:
        base = root / name
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.suffix in SUFFIXES:
                yield path


def check(root: Path):
    findings = []
    for path in iter_managed(root):
        try:
            with path.open("rb") as handle:
                head = handle.read(3)
        except OSError:
            continue
        if head == BOM:
            findings.append(str(path.relative_to(root)).replace("\\", "/"))
    return findings, (1 if findings else 0)


def main(argv):
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(".").resolve()
    findings, rc = check(root)
    for item in findings:
        print(f"[bom] 受管面带 BOM：{item}")
    print(f"[bom] 受管面 BOM 校验：{len(findings)} 处")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
