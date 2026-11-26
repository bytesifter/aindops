"""核心层快照生成：norms/core/ -> skills/_shared/references/ 同名只读快照。

权威只在 `norms/core/`；`skills/_shared/references/` 的同名文件是生成物（skill 运行时
按原相对路径读取，因此文件名与路径保持不变）。快照头行记录源文件名与源哈希，供
`check_core_snapshot.py` 双向对拍。

用法：python skills/_shared/sync_core_snapshot.py [--check]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "norms" / "core"
SNAP = ROOT / "skills" / "_shared" / "references"
HEADER = "<!-- andops:snapshot from norms/core/{name} @ {sha} -->\n"


def sha12(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def build_snapshot(name: str, data: bytes) -> bytes:
    return HEADER.format(name=name, sha=sha12(data)).encode("utf-8") + data


def core_authority_files() -> list[Path]:
    """核心层契约集：`norms/core/*.md` 中排除 `AGENTS-*.md`（规范正文不参与快照）。"""
    return sorted(
        path for path in CORE.glob("*.md")
        if path.is_file() and not path.name.startswith("AGENTS-")
    )


def main(argv: list[str]) -> int:
    if not CORE.is_dir():
        print(f"[core-snapshot] 权威目录不存在：{CORE}", file=sys.stderr)
        return 1
    authority = core_authority_files()
    if not authority:
        print("[core-snapshot] norms/core/ 下没有权威文件", file=sys.stderr)
        return 1
    check_only = "--check" in argv
    changed = 0
    for src in authority:
        data = src.read_bytes()
        snapshot = build_snapshot(src.name, data)
        dst = SNAP / src.name
        if dst.is_file() and dst.read_bytes() == snapshot:
            continue
        changed += 1
        if check_only:
            print(f"[core-snapshot] 快照与权威不一致：{src.name}", file=sys.stderr)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(snapshot)
        print(f"[core-snapshot] 已生成 {src.name}")
    if check_only and changed:
        return 1
    if not check_only:
        print(f"[core-snapshot] 权威 {len(authority)} 件，更新 {changed} 件")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
