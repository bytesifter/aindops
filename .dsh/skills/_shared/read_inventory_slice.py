#!/usr/bin/env python3
"""按对象读盘点索引（纯文件读取面）。

契约：`references/inventory-contract.md`「范围过滤与分片输出」节。

- 入参校验通过后读 `--index-dir/objects/<type>/<anchor>.json` 入 stdout 立即退出；
- [禁止] 发起任何数据源查询（本工具不触碰 opencode db / API / git / ssh）；
- 锚点落盘名由 `worktree_inventory.sanitize_anchor` 复算，与写入侧同源。

退出码：0 成功；2 参数错误 / 索引目录不存在 / 对象文件不存在（均带原因）。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import worktree_inventory  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="按对象读盘点索引（纯文件读取面）")
    ap.add_argument("--index-dir", required=True, help="分片输出目录（worktree_inventory.py --output-dir）")
    ap.add_argument("--type", required=True, help="对象类型（闭集见 inventory-contract.md「范围过滤」节）")
    ap.add_argument("--anchor", required=True, help="对象锚点原值（目录 / 分支名 / id / sha / ref）")
    a = ap.parse_args(argv)

    if a.type not in worktree_inventory.FILTER_TYPES:
        print(f"read_inventory_slice：未知对象类型 {a.type}（闭集见 inventory-contract.md「范围过滤」节）",
              file=sys.stderr)
        return 2
    if worktree_inventory.FILTER_TYPES[a.type]["anchor"] is None:
        print(f"read_inventory_slice：{a.type} 无对象锚点，不支持按对象读", file=sys.stderr)
        return 2

    index_dir = Path(a.index_dir)
    if not index_dir.is_dir():
        print(f"read_inventory_slice：索引目录不存在：{index_dir}（先跑 worktree_inventory.py --output-dir）",
              file=sys.stderr)
        return 2

    slice_path = index_dir / "objects" / a.type / (worktree_inventory.sanitize_anchor(a.anchor) + ".json")
    if not slice_path.is_file():
        print(f"read_inventory_slice：对象 {a.type}:{a.anchor} 不存在（索引内无该对象文件：{slice_path}）",
              file=sys.stderr)
        return 2

    sys.stdout.write(slice_path.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
