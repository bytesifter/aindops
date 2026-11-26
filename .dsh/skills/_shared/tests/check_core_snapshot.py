"""核心层快照校验：`norms/core/`（权威）与 `skills/_shared/references/`（快照）双向对拍。

判据（change `align-norm-tiers` design D3 / D4）：
1. 权威存在 -> 快照必须存在，且头行记录的文件名与源哈希必须与权威一致；
2. 快照正文（去掉头行）必须与权威逐字节一致；
3. 快照不得手改：哈希不符即报「快照被手改 / 快照过期」；
4. 快照目录不得出现无对应权威的孤儿文件。

用法：
  python skills/_shared/tests/check_core_snapshot.py            # 双向对拍（默认）
  python skills/_shared/tests/check_core_snapshot.py --snapshot-only
      # 目标项目跨机、权威不可达时的降级口径：只校快照自洽（头行 + 正文），不比权威

退出码：0 = 绿；1 = 红（findings 打印）。
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CORE = ROOT / "norms" / "core"
SNAP = ROOT / "skills" / "_shared" / "references"
HEADER_RE = re.compile(rb"^<!-- andops:snapshot from (norms/core/[^ ]+) @ ([0-9a-f]{12}) -->\r?\n")


def sha12(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def split_snapshot(data: bytes):
    match = HEADER_RE.match(data)
    if not match:
        return None, None, None
    return match.group(1).decode("utf-8"), match.group(2).decode("utf-8"), data[match.end():]


def core_authority_files() -> dict[str, Path]:
    """核心层契约集：`norms/core/*.md` 中排除 `AGENTS-*.md`（规范正文不参与快照）。"""
    if not CORE.is_dir():
        return {}
    return {
        path.name: path for path in CORE.glob("*.md")
        if path.is_file() and not path.name.startswith("AGENTS-")
    }


def main(argv: list[str]) -> int:
    snapshot_only = "--snapshot-only" in argv
    findings: list[str] = []

    authority = core_authority_files()
    snapshots = {p.name: p for p in SNAP.glob("*.md")} if SNAP.is_dir() else {}

    if not snapshot_only and not authority:
        findings.append(f"权威目录缺失或无 .md：{CORE}")

    for name, path in sorted(snapshots.items()):
        data = path.read_bytes()
        source, declared_sha, body = split_snapshot(data)
        if source is None:
            findings.append(f"{name}：缺快照头行（[禁止] 手写快照；改 norms/core/ 后跑 sync_core_snapshot.py）")
            continue
        if source != f"norms/core/{name}":
            findings.append(f"{name}：快照头源路径不符（{source}）")
        if snapshot_only:
            if sha12(body) != declared_sha:
                findings.append(f"{name}：快照正文与头行哈希不符（快照被手改）")
            continue
        src = authority.get(name)
        if src is None:
            findings.append(f"{name}：孤儿快照（norms/core/ 无同名权威）")
            continue
        src_data = src.read_bytes()
        if sha12(src_data) != declared_sha:
            findings.append(f"{name}：快照过期（头行哈希 {declared_sha} ≠ 权威 {sha12(src_data)}）")
        if body != src_data:
            findings.append(f"{name}：快照正文与权威不一致（[禁止] 手改快照；重跑 sync_core_snapshot.py）")

    if not snapshot_only:
        for name in sorted(set(authority) - set(snapshots)):
            findings.append(f"{name}：权威存在但快照缺失（跑 sync_core_snapshot.py）")

    for item in findings:
        print(f"[core-snapshot] {item}")
    if findings:
        return 1
    mode = "snapshot-only" if snapshot_only else "权威对拍"
    print(f"[core-snapshot] OK（{mode}；快照 {len(snapshots)} 件）")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
