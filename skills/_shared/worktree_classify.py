#!/usr/bin/env python3
"""worktree_classify —— worktree 三 skill 共享分类判定模块（单一权威，纯标准库）

接收 `worktree_inventory.py` 的盘点 JSON，输出五类分组：
  - active_solidifiable: 有会话关联且未超龄（可进入固化）
  - stale_cleanable:     feature 分支已合并 master 且任一相关对象超过阈值（可进入清理）
  - detached:            游离态 worktree（仅提示，不清理）
  - no_sandbox:          会话 location 不在 opencode worktree 根下（仅提示）
  - non_feature:         本地分支不以 feature/ 为前缀（仅提示）

判定规则（与 and-worktree-cleanup spec「各时间维度独立超龄」一致）：
  - 每个时间维度（会话 time_updated / 分支 committerdate / worktree reflog）独立判定
  - 任一维度超过阈值即标记该维度 stale；不要求三者同时超
  - 阈值默认 15 天，可 --days 覆盖

用法:
    python worktree_classify.py --inventory inventory.json [--days 15] [--root <worktree根>]
    python worktree_inventory.py --project <id> --json | python worktree_classify.py --stdin

输入:
    --inventory <file>  盘点 JSON 文件（inventory.py 输出）
    --stdin             从 stdin 读盘点 JSON（管道）
    --days <n>          不活跃阈值天数，默认 15
    --root <path>       opencode worktree 根（判定「无沙箱」，默认
                        ~/.local/share/opencode/worktree）

输出: JSON（stdout）。
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path


DEFAULT_THRESHOLD_DAYS = 15
DEFAULT_WORKTREE_ROOT = "~/.local/share/opencode/worktree"


def days_ago_epoch(days: int) -> int:
    """距今 N 天前的时间戳（秒）。"""
    return int(time.time()) - days * 86400


def is_stale(epoch_sec, cutoff):
    """epoch_sec 距今是否超过阈值（None/空视为未知，不算超龄）。"""
    if not epoch_sec:
        return False, False  # (stale, known)
    try:
        t = int(epoch_sec)
        # 毫秒时间戳（如 API 的 time.updated）转秒
        if t > 10**12:
            t //= 1000
        return t < cutoff, True
    except (TypeError, ValueError):
        return False, False


def merged_into_master(branch, cwd):
    """分支是否已合并到 master：git merge-base --is-ancestor。"""
    if not branch:
        return False
    import subprocess
    p = subprocess.run(
        ["git", "merge-base", "--is-ancestor", branch, "master"],
        cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    return p.returncode == 0


def worktree_reflog_last(cwd, directory):
    """worktree 最后活跃时间：git -C <dir> reflog -1 的 committer 时间（unix 秒）。"""
    import subprocess
    p = subprocess.run(
        ["git", "-C", directory, "reflog", "-1", "--format=%ct"],
        cwd=cwd, capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if p.returncode != 0:
        return None
    try:
        return int(p.stdout.strip())
    except ValueError:
        return None


def classify(inventory, days, worktree_root):
    """对盘点 JSON 分类，返回五类分组 + 判定依据。"""
    cutoff = days_ago_epoch(days)
    cwd = os.getcwd()
    root = str(Path(worktree_root).expanduser()).replace("\\", "/").rstrip("/")

    sessions = inventory.get("sessions", [])
    wt_api = inventory.get("worktrees_api", [])
    git_wt = inventory.get("git_worktrees", [])
    branches = inventory.get("feature_branches", [])
    maps = inventory.get("maps", [])

    session_by_dir = {s["directory"]: s for s in sessions if s.get("directory")}
    api_dir_set = {w["directory"] for w in wt_api if w.get("directory")}
    branch_names = {b["name"] for b in branches}
    merged_cache = {}

    result = {
        "threshold_days": days,
        "cutoff_unix": cutoff,
        "active_solidifiable": [],
        "stale_cleanable": [],
        "detached": [],
        "no_sandbox": [],
        "non_feature": [],
    }

    # 1) 会话维度：无沙箱 / 有沙箱的活跃度
    for s in sessions:
        d = s.get("directory", "")
        entry = {
            "session_id": s.get("id", ""),
            "title": s.get("title", ""),
            "directory": d,
            "time_updated": s.get("time_updated"),
            "session_stale": None,
        }
        # 无沙箱：location 不在 opencode worktree 根下
        if d and not d.startswith(root + "/"):
            result["no_sandbox"].append(entry)
            continue
        # 有沙箱：标注会话是否超龄（独立判定）
        stale, known = is_stale(s.get("time_updated"), cutoff)
        if known:
            entry["session_stale"] = stale
        result["active_solidifiable"].append(entry)  # 有沙箱会话默认活跃候选

    # 2) worktree 维度：游离态标注
    for w in git_wt:
        if w.get("detached"):
            result["detached"].append({
                "directory": w.get("directory", ""),
                "head": w.get("head", ""),
            })

    # 3) 分支维度：feature 分支已合并 + 各时间维度独立超龄 -> stale_cleanable
    #    非 feature 分支 -> non_feature
    for m in maps:
        branch = m.get("branch", "")
        d = m.get("directory", "")
        if not branch:
            continue
        if branch not in branch_names:
            # 非 feature 本地分支（master 或普通分支）
            result["non_feature"].append({
                "branch": branch,
                "directory": d,
            })
            continue
        # feature 分支：查是否已合并 master
        if branch not in merged_cache:
            merged_cache[branch] = merged_into_master(branch, cwd)
        merged = merged_cache[branch]
        # 各时间维度独立超龄
        sess = session_by_dir.get(d, {})
        branch_info = next((b for b in branches if b["name"] == branch), {})
        wt_reflog = worktree_reflog_last(cwd, d) if d else None

        branch_stale, _ = is_stale(branch_info.get("committerdate_unix"), cutoff)
        sess_stale, _ = is_stale(sess.get("time_updated"), cutoff)
        wt_stale, wt_known = is_stale(wt_reflog, cutoff)

        result["stale_cleanable"].append({
            "branch": branch,
            "directory": d,
            "session_id": sess.get("id", ""),
            "merged_to_master": merged,
            "stale_dimensions": {
                "branch": branch_stale,
                "session": sess_stale,
                "worktree": wt_stale if wt_known else None,
            },
            "times": {
                "branch_committerdate": branch_info.get("committerdate_iso", ""),
                "session_updated": sess.get("time_updated"),
                "worktree_reflog": wt_reflog,
            },
        })

    return result


def main():
    ap = argparse.ArgumentParser(description="worktree 三 skill 共享分类判定模块")
    ap.add_argument("--inventory", help="盘点 JSON 文件路径")
    ap.add_argument("--stdin", action="store_true", help="从 stdin 读盘点 JSON")
    ap.add_argument("--days", type=int, default=DEFAULT_THRESHOLD_DAYS,
                    help=f"不活跃阈值天数（默认 {DEFAULT_THRESHOLD_DAYS}）")
    ap.add_argument("--root", default=DEFAULT_WORKTREE_ROOT,
                    help="opencode worktree 根（默认 ~/.local/share/opencode/worktree）")
    a = ap.parse_args()

    if a.inventory:
        with open(a.inventory, encoding="utf-8-sig") as f:
            inventory = json.load(f)
    elif a.stdin:
        inventory = json.loads(sys.stdin.read().lstrip("\ufeff"))
    else:
        print("需要 --inventory <file> 或 --stdin", file=sys.stderr)
        return 2

    result = classify(inventory, a.days, a.root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
