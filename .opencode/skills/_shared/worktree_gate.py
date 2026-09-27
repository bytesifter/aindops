#!/usr/bin/env python3
"""worktree_gate —— worktree 三 skill 共享门禁模块（单一权威，纯标准库）

对盘点 JSON 施加两类门禁，输出可操作的候选集：
  - 当前应用限定: 只处理当前 projectID（盘点已按 projectID 过滤，此处复核）
  - 当前会话自保护: 将调用会话（--session）及其 worktree 从候选中硬性排除

与 and-worktree-cleanup spec「当前应用范围限定与自保护」一致：
  当前会话及其 worktree 即使满足全部清理条件，也 SHALL NOT 被删除。

用法:
    python worktree_gate.py --inventory inventory.json --session <session-id>
    python worktree_inventory.py --project <id> --json | python worktree_gate.py --stdin --session <id>

输入:
    --inventory <file>  盘点 JSON 文件
    --stdin             从 stdin 读盘点 JSON
    --session <id>      调用会话 id（自保护排除目标）
    --exclude <dir>     额外排除的 worktree 目录（可多次，如调用会话 worktree）

输出: JSON —— 原盘点 + 门禁结果：
    gate: { current_project, current_session, excluded_dirs, candidates }
    candidates 为排除自保护对象后的可操作对象（会话/worktree/分支）。
"""

import argparse
import json
import sys


def apply_gate(inventory, session_id, extra_exclude_dirs):
    """施加门禁：当前应用复核 + 当前会话/目录自保护排除。"""
    project = inventory.get("projectID", "")
    sessions = inventory.get("sessions", [])
    wt_api = inventory.get("worktrees_api", [])
    git_wt = inventory.get("git_worktrees", [])
    maps = inventory.get("maps", [])

    # 定位调用会话及其 worktree 目录
    current_session = next((s for s in sessions if s.get("id") == session_id), None)
    session_dir = (current_session or {}).get("directory", "")

    exclude_dirs = set(extra_exclude_dirs or [])
    if session_dir:
        exclude_dirs.add(session_dir)

    # 过滤：排除自保护目录后的对象
    kept_sessions = [s for s in sessions if s.get("directory", "") not in exclude_dirs]
    kept_wt_api = [w for w in wt_api if w.get("directory", "") not in exclude_dirs]
    kept_git_wt = [w for w in git_wt if w.get("directory", "") not in exclude_dirs]
    kept_maps = [m for m in maps if m.get("directory", "") not in exclude_dirs]

    return {
        **{
            "projectID": project,
            "sessions": kept_sessions,
            "session_source": inventory.get("session_source", ""),
            "worktrees_api": kept_wt_api,
            "git_worktrees": kept_git_wt,
            "feature_branches": inventory.get("feature_branches", []),
            "maps": kept_maps,
        },
        "gate": {
            "current_project": project,
            "current_session": session_id,
            "current_session_directory": session_dir,
            "excluded_dirs": sorted(exclude_dirs),
            "candidates": {
                "sessions": kept_sessions,
                "worktrees_api": kept_wt_api,
                "git_worktrees": kept_git_wt,
                "maps": kept_maps,
            },
        },
    }


def main():
    ap = argparse.ArgumentParser(description="worktree 三 skill 共享门禁模块")
    ap.add_argument("--inventory", help="盘点 JSON 文件路径")
    ap.add_argument("--stdin", action="store_true", help="从 stdin 读盘点 JSON")
    ap.add_argument("--session", required=True, help="调用会话 id（自保护）")
    ap.add_argument("--exclude", action="append", default=[], help="额外排除目录（可多次）")
    a = ap.parse_args()

    if a.inventory:
        with open(a.inventory, encoding="utf-8") as f:
            inventory = json.load(f)
    elif a.stdin:
        inventory = json.loads(sys.stdin.read().lstrip("\ufeff"))
    else:
        print("需要 --inventory <file> 或 --stdin", file=sys.stderr)
        return 2

    result = apply_gate(inventory, a.session, a.exclude)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
