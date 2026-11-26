"""空壳工作树目录清理（只读诊断 + 仅删空目录；change retry-empty-worktree-dir）。

判据权威：
    - `norms/core/reclaim-contract.md` §三（「失败」态子因 `blocked-shell`）
    - `norms/core/safety-redlines.md` §三「删除终态四项核查」

用法：
    python skills/_shared/worktree_shell_clean.py <目录> [--repo <主仓目录>] [--dry-run]

语义：
    1. 目录不存在 → 已收敛（rc=0，状态 `reclaimed`）。
    2. 目录非空 → 拒绝（rc=2，`refused-nonempty`）；[禁止] 递归删除。
    3. 给了 --repo 且该目录仍在 `git worktree list` 中 → 拒绝（rc=2，`refused-registered`）。
    4. 退避重试删除（空目录 `os.rmdir`，3 次）；成功 → `reclaimed`（rc=0）。
    5. 全部失败 → `blocked-shell`（rc=1），输出诊断（是否本进程 cwd 在目录内 / 最后错误 / 持有者探测结果）。

输出：stdout 单个 JSON 对象；退出码见上。--dry-run 只诊断与判定，不删除。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ATTEMPTS = 3
BACKOFF_SECONDS = (0.2, 0.5, 1.0)


def _registered(repo: str, directory: Path) -> bool:
    """目录是否仍被主仓的 git worktree 注册。"""
    proc = subprocess.run(
        ["git", "-C", repo, "worktree", "list", "--porcelain"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git worktree list 失败（rc={proc.returncode}）：{(proc.stderr or '').strip()}")
    target = directory.resolve().as_posix().lower()
    for line in proc.stdout.splitlines():
        if line.startswith("worktree "):
            if line[len("worktree "):].strip().as_posix().lower() == target:
                return True
    return False


def _diagnostics(directory: Path, last_error: str) -> dict:
    """锁诊断：自带 cwd 占用 + 持有者探测（工具缺失记 unknown）。"""
    try:
        cwd_inside = Path.cwd().resolve().is_relative_to(directory.resolve())
    except (OSError, ValueError):
        cwd_inside = False
    return {
        "cwd_inside": cwd_inside,
        "last_error": last_error,
        "holders": [] if cwd_inside else "unknown",
    }


def clean(directory: Path, *, repo: str | None = None, dry_run: bool = False) -> dict:
    directory = Path(directory)
    if not directory.exists():
        return {"status": "reclaimed", "dir": str(directory), "attempts": 0,
                "diagnostics": {"reason": "目录不存在（已收敛）"}}
    if not directory.is_dir():
        return {"status": "refused-nonempty", "dir": str(directory), "attempts": 0,
                "diagnostics": {"reason": "路径不是目录"}}
    if any(directory.iterdir()):
        return {"status": "refused-nonempty", "dir": str(directory), "attempts": 0,
                "diagnostics": {"reason": "目录非空：[禁止] 递归删除"}}
    if repo is not None:
        try:
            if _registered(repo, directory):
                return {"status": "refused-registered", "dir": str(directory), "attempts": 0,
                        "diagnostics": {"reason": "目录仍被 git worktree 注册（先走载体删除）"}}
        except RuntimeError as error:
            return {"status": "blocked-shell", "dir": str(directory), "attempts": 0,
                    "diagnostics": {"reason": str(error)}}
    if dry_run:
        return {"status": "dry-run", "dir": str(directory), "attempts": 0,
                "diagnostics": {"reason": "只诊断，不删除"}}
    last_error = ""
    for attempt in range(ATTEMPTS):
        try:
            os.rmdir(directory)
            return {"status": "reclaimed", "dir": str(directory), "attempts": attempt + 1,
                    "diagnostics": {"reason": "空目录已删除"}}
        except OSError as error:
            last_error = f"{type(error).__name__}: {error}"
            if attempt + 1 < ATTEMPTS:
                time.sleep(BACKOFF_SECONDS[attempt])
    return {"status": "blocked-shell", "dir": str(directory), "attempts": ATTEMPTS,
            "diagnostics": _diagnostics(directory, last_error)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="空壳工作树目录清理（只删空目录）")
    parser.add_argument("directory", help="待清理的空目录路径")
    parser.add_argument("--repo", default=None, help="主仓目录（给定时校验 worktree 注册）")
    parser.add_argument("--dry-run", action="store_true", help="只诊断，不删除")
    args = parser.parse_args(argv)
    result = clean(Path(args.directory), repo=args.repo, dry_run=args.dry_run)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return {"reclaimed": 0, "dry-run": 0, "blocked-shell": 1}.get(result["status"], 2)


if __name__ == "__main__":
    sys.exit(main())
