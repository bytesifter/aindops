#!/usr/bin/env python3
"""worktree_inventory —— worktree 三 skill 共享盘点模块（单一权威，纯标准库）

盘点当前应用（projectID）的 worktree、会话与 feature 分支，输出 JSON：
  - worktrees:       opencode `GET /api/worktree?projectID=` 的已保存 worktree
  - git_worktrees:   `git worktree list --porcelain` 的仓库 worktree（含 branch/detached）
  - sessions:        opencode `GET /api/session?project=` 的会话（含 location、time.updated）
  - feature_branches:`git for-each-ref refs/heads/feature/*`（含 committerdate）
  - maps:            worktree 目录 -> 分支 -> 会话 的关联映射（路径已归一化）

与具体 skill 无关：and-worktree-analyze / -cleanup / -solidify 共用本模块，
避免三处盘点逻辑重复与口径漂移。

用法:
    python worktree_inventory.py --project <projectID> [--opencode <path>]
    python worktree_inventory.py --project <projectID> --json > inventory.json

数据源:
    opencode server API: GET /api/worktree?projectID=、GET /api/session?project=
    git: worktree list --porcelain、for-each-ref refs/heads/feature/*
    调用失败时 API 回退到等价 CLI（opencode session list），并标记 fallback。

路径归一化: 所有目录输出统一为正斜杠（Windows 下 API 返回 `\\`、git porcelain
返回 `/`，比较前归一为 `/`），保证跨平台一致。

输出: JSON（stdout），供 classify/gate 模块或 AI 直接消费。
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd=None):
    """执行命令并返回 (exit_code, stdout, stderr)。跨平台，utf-8 容错。"""
    try:
        p = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, "", "command not found: " + str(cmd)


def normalize(p: str) -> str:
    """路径归一化：统一为正斜杠。"""
    if not p:
        return p
    return p.replace("\\", "/").rstrip("/")


def opencode_api(method, path, opencode_bin="opencode"):
    """调用 opencode api，返回 (ok, data)。失败回退 CLI 时由调用方标记。"""
    code, out, err = run([opencode_bin, "api", method, path])
    if code != 0:
        return False, {"error": out + err}
    try:
        return True, json.loads(out)
    except json.JSONDecodeError:
        return False, {"error": "invalid json: " + out[:200]}


def fetch_sessions(project, opencode_bin="opencode"):
    """会话清单：优先 API，失败回退 CLI 并标记。"""
    ok, data = opencode_api("GET", f"/api/session?project={project}&limit=1000", opencode_bin)
    if ok:
        items = data.get("data", data if isinstance(data, list) else [])
        return items, "api"
    # CLI 回退
    code, out, err = run([opencode_bin, "session", "list", "--max-count", "1000", "--format", "json"])
    if code != 0:
        return [], "cli-failed:" + (out + err)[:200]
    try:
        items = json.loads(out)
        if isinstance(items, dict):
            items = items.get("data", [])
        return items, "cli"
    except json.JSONDecodeError:
        return [], "cli-failed:invalid-json"


def fetch_worktrees_api(project, opencode_bin="opencode"):
    """opencode 已保存 worktree 清单（含 strategy）。"""
    ok, data = opencode_api("GET", f"/api/worktree?projectID={project}", opencode_bin)
    if not ok:
        return []
    # 响应可能是 {"value": [...]} 或数组
    if isinstance(data, dict):
        return data.get("value", data.get("data", []))
    return data if isinstance(data, list) else []


def fetch_git_worktrees(cwd):
    """git worktree list --porcelain：仓库全部 worktree 及分支归属。"""
    code, out, _ = run(["git", "worktree", "list", "--porcelain"], cwd=cwd)
    if code != 0:
        return []
    result = []
    cur = {}
    for line in out.splitlines():
        line = line.strip()
        if not line:
            if cur:
                result.append(cur)
                cur = {}
            continue
        if line.startswith("worktree "):
            cur["directory"] = normalize(line[len("worktree "):].strip())
        elif line.startswith("HEAD "):
            cur["head"] = line[len("HEAD "):].strip()
        elif line.startswith("branch "):
            cur["branch"] = line[len("branch "):].strip().replace("refs/heads/", "")
        elif line == "detached":
            cur["detached"] = True
        elif line.startswith("bare"):
            cur["bare"] = True
    if cur:
        result.append(cur)
    return result


def fetch_feature_branches(cwd):
    """feature 分支清单：refs/heads/feature/* 的 committerdate（unix + iso）。"""
    code, out, _ = run(
        ["git", "for-each-ref",
         "--format=%(refname:short)|%(committerdate:unix)|%(committerdate:iso8601)",
         "refs/heads/feature/*"],
        cwd=cwd,
    )
    if code != 0:
        return []
    result = []
    for line in out.splitlines():
        parts = line.split("|")
        if len(parts) == 3:
            result.append({
                "name": parts[0],
                "committerdate_unix": parts[1],
                "committerdate_iso": parts[2],
            })
    return result


def build_inventory(project, cwd, opencode_bin="opencode"):
    """组装盘点 JSON。"""
    sessions, session_source = fetch_sessions(project, opencode_bin)
    worktrees_api = fetch_worktrees_api(project, opencode_bin)
    git_worktrees = fetch_git_worktrees(cwd)
    feature_branches = fetch_feature_branches(cwd)

    # 会话归一化：保留 id/title/time.updated/location.directory
    normalized_sessions = []
    for s in sessions:
        loc = s.get("location") or {}
        t = s.get("time") or {}
        normalized_sessions.append({
            "id": s.get("id", ""),
            "title": s.get("title", ""),
            "projectID": s.get("projectID", project),
            "time_updated": t.get("updated"),
            "time_created": t.get("created"),
            "directory": normalize(loc.get("directory", "")),
        })

    # worktree API 归一化
    normalized_wt_api = [
        {"directory": normalize(w.get("directory", "")), "strategy": w.get("strategy", "")}
        for w in worktrees_api
    ]

    # 目录 -> 会话映射（路径已归一化）
    session_by_dir = {s["directory"]: s["id"] for s in normalized_sessions if s["directory"]}

    # git worktree 关联：目录 -> 分支 -> 会话
    maps = []
    for w in git_worktrees:
        d = w.get("directory", "")
        maps.append({
            "directory": d,
            "branch": w.get("branch", ""),
            "detached": w.get("detached", False),
            "session_id": session_by_dir.get(d, ""),
        })

    return {
        "projectID": project,
        "sessions": normalized_sessions,
        "session_source": session_source,
        "worktrees_api": normalized_wt_api,
        "git_worktrees": git_worktrees,
        "feature_branches": feature_branches,
        "maps": maps,
    }


def main():
    ap = argparse.ArgumentParser(description="worktree 三 skill 共享盘点模块")
    ap.add_argument("--project", required=True, help="当前应用 projectID")
    ap.add_argument("--opencode", default="opencode", help="opencode 可执行文件路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args()

    cwd = str(Path.cwd())
    inv = build_inventory(a.project, cwd, a.opencode)
    if a.json:
        print(json.dumps(inv, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(inv, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
