#!/usr/bin/env python3
"""volume_report.py —— 仓库体积预算测量（change repo-volume-budget 任务 4.1，软监控）

四分项（budget 取 `agents-defaults.yaml` 的 `volume` 段，缺省内置兜底）：
runs / raw+manifest / events / changes-archive。输出 JSON（字节 / 件数 / 30 天净增），
消费方 = 治理轮报告「体积预算」小节。软线超限只在输出里标 `over: true`，不阻断。
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_BUDGET = {
    "runs_max_bytes": 12 * 1024 * 1024,
    "raw_manifest_max_bytes": 1 * 1024 * 1024,
    "events_max_bytes": 2 * 1024 * 1024,
    "archive_max_bytes": 8 * 1024 * 1024,
}


def _dir_stats(base: Path, pattern: str) -> dict:
    total = 0
    count = 0
    newest_mtime = 0.0
    if base.is_dir():
        for f in base.rglob(pattern):
            if f.is_file():
                total += f.stat().st_size
                count += 1
                newest_mtime = max(newest_mtime, f.stat().st_mtime)
    return {"bytes": total, "files": count, "last_write": newest_mtime}


def _git_tree_stats(root: Path, pathspec: str, rev: str = "HEAD", contains: str | None = None) -> dict | None:
    """git 跟踪面（指定 rev 的树）字节 / 件数；git 失败 -> None（调用方回退工作树）。"""
    out = subprocess.run(
        ["git", "-C", str(root), "ls-tree", "-r", "-l", rev, "--", pathspec],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if out.returncode != 0:
        return None
    total = count = 0
    for line in (out.stdout or "").splitlines():
        try:
            meta, path = line.split("\t", 1)
            if contains and contains not in path:
                continue
            parts = meta.split()
            if len(parts) >= 4 and parts[1] == "blob":
                total += int(parts[3])
                count += 1
        except (ValueError, IndexError):
            continue
    return {"bytes": total, "files": count}


def _tree_stats_for(root: Path, rev: str | None, pathspec: str, contains: str | None = None) -> dict | None:
    if not rev:
        return None
    return _git_tree_stats(root, pathspec, rev=rev, contains=contains)


def _thirty_day_growth(root: Path, path_rel: str, contains: str | None = None) -> int:
    """近 30 天该路径的净增行数（git log --numstat 数值列之和；行数口径保留）。"""
    out = subprocess.run(
        ["git", "-C", str(root), "log", "--since=30.days", "--numstat", "--format=", "--", path_rel],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    added = 0
    deleted = 0
    for line in (out.stdout or "").splitlines():
        parts = line.split("\t")
        if contains and len(parts) >= 3 and contains not in parts[2]:
            continue
        if len(parts) >= 3 and parts[0] != "-":
            added += int(parts[0])
        if len(parts) >= 3 and parts[1] != "-":
            deleted += int(parts[1])
    return max(0, added - deleted) * 1  # 行数字节近似（每行 ~1 字节下限），供趋势参考


def _git_commit_before(root: Path, rev: str) -> str | None:
    out = subprocess.run(
        ["git", "-C", str(root), "rev-list", "-1", "--before=30 days ago", rev],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if out.returncode != 0:
        return None
    return (out.stdout or "").strip() or None


def measure(root: Path, budget: dict | None = None) -> dict:
    budget = {**DEFAULT_BUDGET, **(budget or {})}
    dev = root / "dev-notes"
    sections = {
        "runs": {"path": "dev-notes/**/runs/**", "_dir": dev,
                 "_pattern": "runs/**/*", "_git": "dev-notes", "_contains": "/runs/"},
        "raw_manifest": {"path": "dev-notes/raw", "_dir": root / "dev-notes" / "raw",
                         "_pattern": "**/*", "_git": "dev-notes/raw"},
        "events": {"path": "dev-notes/ledger/events", "_dir": root / "dev-notes" / "ledger" / "events",
                   "_pattern": "**/*", "_git": "dev-notes/ledger/events"},
        "archive": {"path": "openspec/changes/archive",
                    "_dir": root / "openspec" / "changes" / "archive",
                    "_pattern": "**/*", "_git": "openspec/changes/archive"},
    }
    keys = {"runs": "runs_max_bytes", "raw_manifest": "raw_manifest_max_bytes",
            "events": "events_max_bytes", "archive": "archive_max_bytes"}
    base_rev = _git_commit_before(root, "HEAD")
    result: dict[str, dict] = {}
    for name, spec in sections.items():
        git_stats = _git_tree_stats(root, spec["_git"], contains=spec.get("_contains"))
        if git_stats is not None:
            stats, basis = git_stats, "git-head"
        else:
            stats, basis = _dir_stats(spec["_dir"], spec["_pattern"]), "worktree"
        limit = budget[keys[name]]
        base_stats = _tree_stats_for(root, base_rev, spec["_git"], contains=spec.get("_contains")) if base_rev else None
        growth_bytes = (stats["bytes"] - base_stats["bytes"]) if base_stats else None
        result[name] = {
            "path": spec["path"],
            "bytes": stats["bytes"],
            "files": stats["files"],
            "budget_bytes": limit,
            "over": stats["bytes"] > limit,
            "growth_30d_lines": _thirty_day_growth(root, spec["_git"], contains=spec.get("_contains")),
            "growth_30d_bytes": growth_bytes,
            "basis": basis,
        }
    return {"sections": result, "any_over": any(v["over"] for v in result.values())}


def load_budget(root: Path) -> dict | None:
    """从 agents-defaults.yaml 读 volume 段（极简解析：volume: 下两层键值）。"""
    path = root / "norms" / "agents-defaults.yaml"
    if not path.is_file():
        return None
    in_volume = False
    budget: dict = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("volume:"):
            in_volume = True
            continue
        if in_volume:
            if raw and not raw.startswith(" ") and not raw.startswith("#"):
                break
            line = raw.strip()
            if line and not line.startswith("#") and ":" in line:
                key, _, value = line.partition(":")
                try:
                    budget[key.strip()] = int(str(value.strip()).strip("'\""))
                except ValueError:
                    pass
    return budget or None


def _atomic_write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="仓库体积预算测量")
    ap.add_argument("root", nargs="?", default=".", help="仓库根（缺省当前目录）")
    ap.add_argument("--out", default=None, help="完整 JSON 落盘；stdout 仍输出摘要 + detail_path")
    a = ap.parse_args(argv)
    root = Path(a.root)
    result = measure(root, load_budget(root))
    payload = {
        "schema": "volume-report/v1",
        "engine": "volume_report",
        "as_of": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "root": str(root.resolve()),
        **result,
    }
    if a.out:
        _atomic_write_json(a.out, payload)
        payload["detail_path"] = str(Path(a.out))
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
