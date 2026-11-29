"""仓库根解析（共享原语，唯一实现）：`resolve(anchor) -> Path | None`。

判据来源：台账 F-173 / change `align-fingerprint-scheme-replica-root`。
[禁止] 用 `Path(__file__).resolve().parents[2]` 推根：分发副本位于 `<repo>/.dsh/skills/_shared/`，
该写法会解析到 `<repo>/.dsh/`、读不到 `norms/agents-defaults.yaml`，调用方静默回落内置兜底，
导致同一引擎在源面与分发面算出两个不同的指纹口径（伪阻断）。

解析次序（两途皆不可得返回 `None`，调用方按各自内置兜底记因）：

1. `git rev-parse --show-toplevel`——给出**工作树边界**的权威答案（批次 worktree 内副本解析到
   该 worktree 根，而非主树）；
2. 沿父链找含 `norms/agents-defaults.yaml` 的目录——覆盖无 git 的分发目录 / 裸拷贝场景。

只用第 2 步的 marker 作判据：无关仓库通常没有 `norms/agents-defaults.yaml`，因此不会误认根。
"""
from __future__ import annotations

import subprocess
from pathlib import Path

DEFAULTS_REL = Path("norms") / "agents-defaults.yaml"


def _git_toplevel(anchor: Path) -> Path | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(anchor), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    return Path(proc.stdout.strip())


def resolve(anchor) -> Path | None:
    """按 `anchor`（目录或文件）解析仓库根；`None` = 两途皆不可得。"""
    anchor = Path(anchor).resolve()
    start = anchor if anchor.is_dir() else anchor.parent
    top = _git_toplevel(start)
    candidates = ([top] if top else []) + [start] + list(start.parents)
    for cand in candidates:
        if (cand / DEFAULTS_REL).is_file():
            return cand
    return None
