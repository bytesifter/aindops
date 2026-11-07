#!/usr/bin/env python3
"""worktree_inventory —— 项目治理共享盘点模块（单一权威，纯标准库）

以项目为治理锚点，盘点四类对象并建立关联，输出 JSON：
  - changes:        openspec `list --json` 的 change 清单（name/status）
  - sessions:       opencode `GET /api/session?project=` 的会话（含 location、time.updated、category: master/attached/orphan）
  - worktrees_api:  opencode `GET /api/worktree?projectID=` 的已保存 worktree
  - git_worktrees:  `git worktree list --porcelain` 的仓库 worktree
                    （含 branch/detached + dirty/in_merge/is_master/merged_to_master）
  - feature_branches:`git for-each-ref refs/heads/feature/*`（含 committerdate + merged_to_master）
  - correlations:   关联映射——change↔分支(按命名 feature/<change>)、分支↔worktree(checkout)、
                    worktree↔会话(location)，及孤儿区（无关联的分支/游离 worktree/无处落地会话）

治理执行入口约束（与 spec「master worktree 执行入口」一致）：
  - `--master-dir` 为执行入口 worktree 目录（当前会话 worktree，须 checkout 在 master）
  - 全部 git 命令显式 `git -C <目录>` 锁定，禁止依赖进程当前工作目录

用法:
    python worktree_inventory.py --project <projectID> --master-dir <dir> [--opencode <path>]
    python worktree_inventory.py --project <projectID> --master-dir <dir> --json > inventory.json

数据源:
    openspec CLI:  list --json（change 名称与状态）；逐 worktree 任务完成度经
                   worktree_branch_changes.change_statuses_with_source
                   （cwd=worktree 执行，Windows shim 兼容，来源标记 cli / cli-failed）
    opencode API:  GET /api/session?project=、GET /api/worktree?projectID=
    git:           worktree list --porcelain、for-each-ref refs/heads/feature/*、
                   status --porcelain（脏检测）、rev-parse MERGE_HEAD（冲突检测）、
                   merge-base --is-ancestor（已合并判定）、
                   rev-list --left-right --count（ahead/behind 计数）、
                   log --format=%H%x1f%s（领先提交主题）、
                   log -1 --format=%ct（载体活跃：ref / change 目录最后提交时间）、
                   ls-tree --name-only（B 形态：分支树上 tasks.md 存在性）、
                   show <branch>:<path>（B 形态：分支侧 tasks.md 读取）
    调用失败时 API 回退到等价 CLI（opencode session list），并标记 fallback。

价值盘点扩展字段（可选键，2026-11-06 起，向后兼容）:
  git_worktrees[].{ahead_master, behind_master, commit_subjects, origin_ref,
    ahead_origin, behind_origin, changes_tasks, changes_tasks_source}
  feature_branches[].{ahead_master, behind_master, commit_subjects, origin_ref,
    ahead_origin, behind_origin}
  None = 不可得（消费方按存疑处理，禁止臆断）；ahead/behind 为「ref 相对 base」的
  提交数：ahead_master = ref 领先 master 数，ahead_origin = 本地 ref 相对
  origin/<branch> 的领先数（未推送量，origin_ref 为 None 即无远端同名 ref）。
  detached worktree 以 head sha 充当 ref。

  载体感知活跃字段（可选键，2026-11-07 起，向后兼容）:
    git_worktrees[].{last_activity, stale_days}   现场型 per-site =
      max(目录内会话 time_updated 最大值, committerdate)（source ∈
      session / branch / session+branch 两源并列）
    feature_branches[].{last_activity, stale_days}  分支型 per-branch =
      committerdate（source = branch）
    changes_registry[]（顶层新键，per-change 行）  master 登记型 = change 目录
      在 master 的最后提交时间（source = master-registry）；登记未提交
      （registered-uncommitted）视为新生，stale_days = 0；branch_tasks（B 形态
      分支侧进度，可选键）= 分支有关联时经 git show 读分支上 tasks.md 的勾选
      计数（source ∈ branch-tasks-md / branch-file-missing / branch-tasks-failed，
      后两者计数 None；失败按存疑，[禁止] 臆断为「无任务」），无关联分支 -> None
    last_activity = {unix, iso, source}；stale_days = 距盘点整天数（向下取整，
    未来时间戳按 0）；last_activity / stale_days 同为 None = 不可得（存疑）。

路径归一化: 所有目录输出统一为正斜杠。输出 JSON 供 gate / classify 模块或 AI 直接消费。
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import worktree_branch_changes


def run(cmd):
    """执行命令并返回 (exit_code, stdout, stderr)。跨平台，utf-8 容错。"""
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, "", "command not found: " + str(cmd)


def git(dirpath, *args):
    """git -C <dirpath> <args...>：全部 git 命令经此执行，显式锁定仓库目录。"""
    return run(["git", "-C", str(dirpath)] + list(args))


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


def fetch_changes(openspec_bin="openspec"):
    """openspec change 清单：`openspec list --json` -> [{name, status}]。"""
    code, out, err = run([openspec_bin, "list", "--json"])
    if code != 0:
        return [], "cli-failed:" + (out + err)[:200]
    try:
        data = json.loads(out)
        if isinstance(data, dict):
            data = data.get("changes", [])
        result = []
        for c in data if isinstance(data, list) else []:
            result.append({"name": c.get("name", ""), "status": c.get("status", "")})
        return result, "cli"
    except json.JSONDecodeError:
        return [], "cli-failed:invalid-json"


def fetch_sessions(project, opencode_bin="opencode"):
    """会话清单：优先 API，失败回退 CLI 并标记。"""
    ok, data = opencode_api("GET", f"/api/session?project={project}&limit=1000", opencode_bin)
    if ok:
        items = data.get("data", data if isinstance(data, list) else [])
        return items, "api"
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
    if isinstance(data, dict):
        return data.get("value", data.get("data", []))
    return data if isinstance(data, list) else []


_FULL_PROJECT_ID = re.compile(r"[0-9a-f]{40}\Z")


def is_full_project_id(value):
    """projectID 是否完整（40 位十六进制）。路径目录名前缀（如 `338194`）不是合法 projectID。"""
    return bool(value) and bool(_FULL_PROJECT_ID.match(str(value)))


def resolve_project_id(master_dir, opencode_bin="opencode"):
    """按 master_dir 的 canonical 解析**完整** projectID（[禁止] 用路径前缀）。

    返回 (project_id, source)：source ∈ `resolved` / `api-failed:<...>` / `not-found`。
    """
    ok, data = opencode_api("GET", "/api/project", opencode_bin)
    if not ok:
        err = str((data or {}).get("error", ""))[:120] if isinstance(data, dict) else ""
        return "", "api-failed:" + err
    projects = data if isinstance(data, list) else (data or {}).get("data", [])
    target = normalize(master_dir)
    for p in projects if isinstance(projects, list) else []:
        if normalize(p.get("canonical", "")) == target:
            return str(p.get("id", "")), "resolved"
    return "", "not-found"


def fetch_git_worktrees(master_dir):
    """git worktree list --porcelain：仓库全部 worktree 及分支归属，经 -C 锁定。"""
    code, out, _ = git(master_dir, "worktree", "list", "--porcelain")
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


def probe_worktree_state(directory):
    """单 worktree 状态探测：脏 / 合并冲突中。均经 git -C <dir> 显式锁定。"""
    state = {"dirty": False, "in_merge": False}
    if not directory:
        return state
    code, out, _ = git(directory, "status", "--porcelain")
    if code == 0 and out.strip():
        state["dirty"] = True
    code, _, _ = git(directory, "rev-parse", "-q", "--verify", "MERGE_HEAD")
    if code == 0:
        state["in_merge"] = True
    return state


def fetch_feature_branches(master_dir):
    """feature 分支清单：refs/heads/feature/* 的 committerdate（unix + iso）。"""
    code, out, _ = git(
        master_dir,
        "for-each-ref",
        "--format=%(refname:short)|%(committerdate:unix)|%(committerdate:iso8601)",
        "refs/heads/feature/*",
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


def merged_into_master(branch, master_dir):
    """分支是否已合并 master：git -C <master-dir> merge-base --is-ancestor。"""
    if not branch or not master_dir:
        return False
    code, _, _ = git(master_dir, "merge-base", "--is-ancestor", branch, "master")
    return code == 0


def branch_touched_changes(branch, master_dir):
    """分支相对 master 的 diff 命中的 `openspec/changes/<name>/` 集合（排除 `archive/`）。

    用于关联补充：命名匹配（`feature/<change>`）之外的「搭车」/ 多 change 分支。
    基线用三点 diff（merge-base..branch），只算分支自带的改动。
    """
    if not branch or not master_dir:
        return set()
    code, out, _ = git(master_dir, "diff", "--name-only", f"master...{branch}", "--", "openspec/changes")
    if code != 0:
        return set()
    names = set()
    for line in out.splitlines():
        m = re.match(r"openspec/changes/([^/]+)/", line.strip().replace("\\", "/"))
        if m:
            seg = m.group(1)
            if seg and seg != "archive":
                names.add(seg)
    return names


def ahead_behind(master_dir, base, ref):
    """ref 相对 base 的提交计数 -> {"behind": base 独有数, "ahead": ref 独有数}。

    经 `rev-list --left-right --count base...ref`；ref 为空或调用失败返回 None
    （消费方按存疑处理）。与 commit_subjects 共同构成价值盘点的领先面。
    """
    if not ref:
        return None
    code, out, _ = git(master_dir, "rev-list", "--left-right", "--count", f"{base}...{ref}")
    if code != 0:
        return None
    parts = out.split()
    if len(parts) != 2:
        return None
    try:
        return {"behind": int(parts[0]), "ahead": int(parts[1])}
    except ValueError:
        return None


def commit_subjects(master_dir, base, ref):
    """base..<ref> 的领先提交主题（新到旧）-> [{"sha", "subject"}]。

    `--format=%H%x1f%s` 以单元分隔符切分，主题含 `|` / 空格 / 冒号不受影响；
    空区间（ref 与 base 持平）返回 []，与「调用失败返回 None」区分。
    """
    if not ref:
        return None
    code, out, _ = git(master_dir, "log", "--format=%H%x1f%s", f"{base}..{ref}")
    if code != 0:
        return None
    subjects = []
    for line in out.splitlines():
        if not line.strip():
            continue
        sha, _, subject = line.partition("\x1f")
        subjects.append({"sha": sha.strip(), "subject": subject.strip()})
    return subjects


def origin_counterpart(master_dir, branch):
    """origin 侧同名 ref：`origin/<branch>` 存在返回其名，否则 None（未推送 / 无远端）。"""
    if not branch:
        return None
    code, _, _ = git(master_dir, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{branch}")
    if code != 0:
        return None
    return f"origin/{branch}"


def worktree_change_tasks(directory):
    """worktree 内 change 任务完成度（含基线继承的 change）-> (清单, 来源标记)。

    复用 worktree_branch_changes.change_statuses_with_source（cwd=worktree 执行
    `openspec list --json`，Windows shim 兼容）；来源 ∈ cli / cli-failed。
    失败时清单为空（消费方按存疑处理，禁止当作「无 change」臆断）；含基线继承的
    change 正是滞后副本信号源（worktree 0/23 vs master 归档 23/23）。
    """
    if not directory or not os.path.isdir(directory):
        return [], "skipped:dir-missing"
    statuses, source = worktree_branch_changes.change_statuses_with_source(str(directory))
    tasks = [
        {
            "name": name,
            "status": st.get("status", ""),
            "total": st.get("total", 0),
            "done": st.get("done", 0),
            "incomplete": st.get("total", 0) - st.get("done", 0),
        }
        for name, st in sorted(statuses.items())
    ]
    return tasks, source


# ---- 载体感知活跃字段（价值盘点扩展，2026-11-07 起，可选键）----

def _now():
    """盘点时刻（unix 秒）。独立函数便于测试注入固定时刻。"""
    return time.time()


def _epoch_seconds(value):
    """时间值归一为 unix 秒（float）；不可得 -> None（存疑）。

    会话 time.updated 为毫秒（契约口径），>= 1e11 判毫秒折算秒——秒级时间戳
    到公元 5138 年也 < 1e11，判据无歧义；分支 committerdate_unix 为秒字符串。
    """
    if value is None:
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        return None
    if v <= 0:
        return None
    if v >= 1e11:
        v /= 1000.0
    return v


def _iso_from_unix(unix):
    """unix 秒 -> 本地时间 ISO 字符串；None -> None。"""
    if unix is None:
        return None
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(unix))


def stale_days_of(unix, now=None):
    """距盘点的整天数（向下取整）；None -> None（存疑）。

    未来时间戳（时钟偏斜）按 0 处理，不产生负数天数。
    """
    if unix is None:
        return None
    if now is None:
        now = _now()
    return max(0, int((now - unix) // 86400))


def ref_committerdate(master_dir, ref):
    """ref 最后提交时间（unix 秒）；ref 空 / git 失败 / 无提交 -> None（存疑）。

    `git log -1 --format=%ct <ref>`：对分支名与裸 sha 一视同仁（detached
    worktree 以 head sha 充当 ref，与 ahead_behind 同构）。
    """
    if not ref:
        return None
    code, out, _ = git(master_dir, "log", "-1", "--format=%ct", ref)
    if code != 0:
        return None
    out = out.strip()
    if not out:
        return None
    try:
        return float(out.splitlines()[0])
    except ValueError:
        return None


def site_last_activity(session_unix_list, branch_unix):
    """现场型活跃（per-site）= max(目录内会话 time_updated 最大值, committerdate)。

    返回 {"unix", "iso", "source"}，source ∈ session / branch / session+branch
    （两源并列）；两侧均不可得 -> None（消费方按存疑处理）。stale_days 由
    调用方经 stale_days_of 另算。
    """
    sess = max((s for s in (session_unix_list or []) if s is not None), default=None)
    parts = []
    if sess is not None:
        parts.append(("session", sess))
    if branch_unix is not None:
        parts.append(("branch", branch_unix))
    if not parts:
        return None
    source, winner = max(parts, key=lambda p: p[1])
    if len(parts) == 2 and parts[0][1] == parts[1][1]:
        source = "session+branch"
    return {"unix": winner, "iso": _iso_from_unix(winner), "source": source}


def master_change_activity(master_dir, name, now=None):
    """master 登记型活跃（per-change）：change 目录在 master 的最后提交时间。

    返回 (last_activity, stale_days)：
      - 目录实有且有提交 -> ({"unix", "iso", "source": "master-registry"}, 天数)
      - 目录实有但无提交 -> ({"unix": None, "iso": None,
        "source": "registered-uncommitted"}, 0)——登记未提交视为新生，恒活跃
      - 目录不存在 / git 失败 / 时间不可解析 -> (None, None)（存疑，禁止臆断）
    """
    if not name:
        return None, None
    change_dir = Path(master_dir) / "openspec" / "changes" / name
    if not change_dir.is_dir():
        return None, None
    if now is None:
        now = _now()
    code, out, _ = git(
        master_dir, "log", "-1", "--format=%ct", "--", f"openspec/changes/{name}",
    )
    if code != 0:
        return None, None
    out = out.strip()
    if not out:
        return ({"unix": None, "iso": None, "source": "registered-uncommitted"}, 0)
    try:
        unix = float(out.splitlines()[0])
    except ValueError:
        return None, None
    return (
        {"unix": unix, "iso": _iso_from_unix(unix), "source": "master-registry"},
        stale_days_of(unix, now),
    )


# ---- B 形态分支侧 tasks 读取（2026-11-07 起，可选键）----

# tasks.md 勾选解析（口径与 openspec 一致：x 大小写 + 任意间距算 done）。
# 列表符 -/*/ +，复选框内间距任意；非复选框行（编号列表、畸形 [q]）不计。
_TASK_DONE_RE = re.compile(r"^\s*[-*+]\s*\[\s*[xX]\s*\]")
_TASK_BOX_RE = re.compile(r"^\s*[-*+]\s*\[\s*[xX ]\s*\]")


def parse_tasks_md(text):
    """tasks.md 勾选计数 -> {"total", "done", "incomplete"}。

    total 为全部复选框行；`[x]` / `[X]`（间距任意）算 done；空文本 -> 全 0
    （消费方按「任务数不可信」处理，与 worktree_branch_changes 的
    undecidable 同构）。
    """
    total = done = 0
    for line in (text or "").splitlines():
        if _TASK_DONE_RE.match(line):
            total += 1
            done += 1
        elif _TASK_BOX_RE.match(line):
            total += 1
    return {"total": total, "done": done, "incomplete": total - done}


def branch_change_tasks(master_dir, branch, name):
    """B 形态分支侧进度：`git show <branch>:openspec/changes/<name>/tasks.md`。

    返回 {"total", "done", "incomplete", "source"}：
      - 有副本 -> 勾选计数，source = "branch-tasks-md"
      - 分支缺文件 -> 计数 None，source = "branch-file-missing"（分支实有、
        该路径不在树上）
      - 读取失败 -> 计数 None，source = "branch-tasks-failed"（git 失败，按存疑，
        [禁止] 臆断为「无任务」）
    branch / name 为空 -> None（无关联分支，无 B 形态读取）。
    缺文件与失败的判别经 `ls-tree --name-only`（rc 0 + 空输出 = 路径不在树上），
    不依赖本地化错误消息。
    """
    if not branch or not name:
        return None
    path = f"openspec/changes/{name}/tasks.md"
    code, out, _ = git(master_dir, "ls-tree", "--name-only", branch, "--", path)
    if code != 0:
        return {"total": None, "done": None, "incomplete": None,
                "source": "branch-tasks-failed"}
    if not out.strip():
        return {"total": None, "done": None, "incomplete": None,
                "source": "branch-file-missing"}
    code, out, _ = git(master_dir, "show", f"{branch}:{path}")
    if code != 0:
        return {"total": None, "done": None, "incomplete": None,
                "source": "branch-tasks-failed"}
    return {**parse_tasks_md(out), "source": "branch-tasks-md"}


def build_inventory(project, master_dir, opencode_bin="opencode", project_source="arg"):
    """组装项目盘点 JSON（四对象 + 关联 + 载体感知活跃字段）。master_dir 为执行入口（当前会话，须 master 分支）。

    `project` 为**完整 projectID**（经 `resolve_project_id` 解析；[禁止] 路径前缀）；
    为空时跳过 OpenCode 侧对象（会话 / 已保存 worktree）并记 `project_id_source` 原因。
    """
    changes, changes_source = fetch_changes()
    if project:
        sessions, session_source = fetch_sessions(project, opencode_bin)
        worktrees_api = fetch_worktrees_api(project, opencode_bin)
    else:
        sessions, session_source = [], "skipped:projectID-unresolved"
        worktrees_api = []
    git_worktrees = fetch_git_worktrees(master_dir)
    feature_branches = fetch_feature_branches(master_dir)

    master_dir_n = normalize(master_dir)
    change_by_name = {c["name"]: c for c in changes}

    # worktree 目录集合（会话归属判定：master / attached / orphan）
    wt_dirs = {normalize(w.get("directory", "")) for w in git_worktrees if w.get("directory")}

    # 会话归一化（category: master=master worktree 目录 / attached=其他 worktree / orphan=无有效归属含空目录）
    normalized_sessions = []
    for s in sessions:
        loc = s.get("location") or {}
        t = s.get("time") or {}
        directory = normalize(loc.get("directory", ""))
        if directory and directory == master_dir_n:
            category = "master"
        elif directory and directory in wt_dirs:
            category = "attached"
        else:
            category = "orphan"
        normalized_sessions.append({
            "id": s.get("id", ""),
            "title": s.get("title", ""),
            "projectID": s.get("projectID", project),
            "time_updated": t.get("updated"),
            "time_created": t.get("created"),
            "directory": directory,
            "category": category,
        })

    # 会话按目录分组的活跃时间（现场型 last_activity 取源：目录内最大 time_updated）
    session_unix_by_dir = {}
    for s in normalized_sessions:
        u = _epoch_seconds(s.get("time_updated"))
        if s["directory"] and u is not None:
            session_unix_by_dir.setdefault(s["directory"], []).append(u)
    now = _now()  # 盘点时刻（载体活跃 stale_days 基准，测试可注入）

    # worktree API 归一化
    normalized_wt_api = [
        {"directory": normalize(w.get("directory", "")), "strategy": w.get("strategy", "")}
        for w in worktrees_api
    ]

    # feature 分支增强：merged_to_master + 价值盘点字段（可选键；覆盖无 worktree 的孤儿分支）
    enriched_branches = []
    for b in feature_branches:
        ab = ahead_behind(master_dir, "master", b["name"])
        origin_ref = origin_counterpart(master_dir, b["name"])
        ab_origin = ahead_behind(master_dir, origin_ref, b["name"]) if origin_ref else None
        b_unix = _epoch_seconds(b.get("committerdate_unix"))
        enriched_branches.append({
            **b,
            "merged_to_master": merged_into_master(b["name"], master_dir),
            "ahead_master": ab["ahead"] if ab else None,
            "behind_master": ab["behind"] if ab else None,
            "commit_subjects": commit_subjects(master_dir, "master", b["name"]),
            "origin_ref": origin_ref,
            "ahead_origin": ab_origin["ahead"] if ab_origin else None,
            "behind_origin": ab_origin["behind"] if ab_origin else None,
            # 分支型活跃（per-branch = committerdate）
            "last_activity": (
                {"unix": b_unix, "iso": _iso_from_unix(b_unix), "source": "branch"}
                if b_unix is not None else None
            ),
            "stale_days": stale_days_of(b_unix, now),
        })

    # 分支 diff 命中的 changes（关联补充：命名匹配之外的多 change / 搭车）
    branch_touched = {
        b["name"]: branch_touched_changes(b["name"], master_dir)
        for b in enriched_branches
    }

    # git worktree 增强：脏 / 冲突 / 执行入口(master) / 已合并 / 价值盘点字段（可选键）
    enriched_git_wt = []
    for w in git_worktrees:
        d = w.get("directory", "")
        state = probe_worktree_state(d)
        branch = w.get("branch", "")
        # ref：分支名；detached 用 head sha（worktree 无分支亦有领先面可盘）
        ref = branch or w.get("head", "")
        ab = ahead_behind(master_dir, "master", ref)
        origin_ref = origin_counterpart(master_dir, branch)
        ab_origin = ahead_behind(master_dir, origin_ref, branch) if origin_ref else None
        tasks, tasks_source = worktree_change_tasks(d)
        site_la = site_last_activity(
            session_unix_by_dir.get(d, []), ref_committerdate(master_dir, ref),
        )
        enriched_git_wt.append({
            **w,
            **state,
            "is_master": d == master_dir_n,
            "merged_to_master": merged_into_master(branch, master_dir) if branch else None,
            "ahead_master": ab["ahead"] if ab else None,
            "behind_master": ab["behind"] if ab else None,
            "commit_subjects": commit_subjects(master_dir, "master", ref),
            "origin_ref": origin_ref,
            "ahead_origin": ab_origin["ahead"] if ab_origin else None,
            "behind_origin": ab_origin["behind"] if ab_origin else None,
            "changes_tasks": tasks,
            "changes_tasks_source": tasks_source,
            # 现场型活跃（per-site = max(会话 time_updated, committerdate)；detached 以 sha 充当 ref）
            "last_activity": site_la,
            "stale_days": stale_days_of(site_la["unix"], now) if site_la else None,
        })

    # ---- 关联 ----
    session_by_dir = {s["directory"]: s for s in normalized_sessions if s["directory"]}
    all_branch_names = {b["name"] for b in enriched_branches}
    branch_checked_out = {w.get("branch"): w.get("directory") for w in enriched_git_wt if w.get("branch")}

    # change -> branch（命名匹配 feature/<change> 优先；否则回退 diff 命中的分支）
    change_to_branch = []
    for c in changes:
        cand = "feature/" + c["name"]
        if cand in all_branch_names:
            branch = cand
        else:
            branch = next(
                (bname for bname, touched in branch_touched.items() if c["name"] in touched),
                None,
            )
        change_to_branch.append({"change": c["name"], "status": c["status"], "branch": branch})

    # branch -> worktree（checkout 关系）
    branch_to_worktree = [
        {"branch": w["branch"], "directory": w["directory"]}
        for w in enriched_git_wt if w.get("branch")
    ]

    # worktree -> session（location 指向）
    worktree_to_session = [
        {"directory": d, "session_id": s["id"]}
        for d, s in session_by_dir.items()
        if any(w["directory"] == d for w in enriched_git_wt)
    ]

    # 孤儿区：无 change 关联的分支 / 游离 worktree（无分支）/ 无处落地会话
    matched_branches = {c["branch"] for c in change_to_branch if c["branch"]}
    orphan_branches = [
        b["name"] for b in enriched_branches
        if b["name"] not in matched_branches
    ]
    orphan_worktrees = [
        w["directory"] for w in enriched_git_wt
        if not w.get("branch") and not w.get("is_master")
    ]
    wt_dirs = {w["directory"] for w in enriched_git_wt}
    orphan_sessions = [
        s["id"] for s in normalized_sessions
        if s.get("category") == "orphan"
    ]

    correlations = {
        "change_to_branch": change_to_branch,
        "branch_to_worktree": branch_to_worktree,
        "worktree_to_session": worktree_to_session,
        "orphans": {
            "branches": orphan_branches,
            "worktrees": orphan_worktrees,
            "sessions": orphan_sessions,
        },
    }

    # master 登记型活跃（per-change 行）：登记未提交视为新生（stale_days = 0）；
    # B 形态分支侧进度（可选键）：分支有关联时读分支上的 tasks.md（缺文件 / 失败按存疑）
    branch_by_change = {c["change"]: c["branch"] for c in change_to_branch}
    changes_registry = []
    for c in changes:
        la, sd = master_change_activity(master_dir, c["name"], now)
        changes_registry.append({
            "name": c["name"],
            "last_activity": la,
            "stale_days": sd,
            "branch_tasks": branch_change_tasks(
                master_dir, branch_by_change.get(c["name"]), c["name"],
            ),
        })

    # OpenCode 孤儿记录：已保存 worktree 中「不在 git worktrees」的目录（记录在、git 无）
    git_dirs_n = {normalize(w["directory"]) for w in enriched_git_wt if w.get("directory")}
    orphan_records = [
        {"directory": w["directory"], "strategy": w.get("strategy", "")}
        for w in normalized_wt_api
        if w.get("directory") and normalize(w["directory"]) not in git_dirs_n
    ]

    return {
        "projectID": project,
        "project_id_source": project_source,
        "master_dir": master_dir_n,
        "changes": changes,
        "changes_source": changes_source,
        "changes_registry": changes_registry,
        "sessions": normalized_sessions,
        "session_source": session_source,
        "worktrees_api": normalized_wt_api,
        "git_worktrees": enriched_git_wt,
        "feature_branches": enriched_branches,
        "orphan_records": orphan_records,
        "correlations": correlations,
    }


def main():
    ap = argparse.ArgumentParser(description="项目治理共享盘点模块")
    ap.add_argument("--project", required=True, help="当前应用 projectID（完整 id；仅为回退，优先按 master-dir 的 canonical 解析）")
    ap.add_argument("--master-dir", required=True, help="执行入口 worktree 目录（当前会话，须 master 分支）")
    ap.add_argument("--opencode", default="opencode", help="opencode 可执行文件路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    a = ap.parse_args()

    # projectID 解析：以 master-dir 的 canonical 为准（[禁止] 用路径前缀）；
    # 解析失败回退完整 id 入参；再失败则跳过 OpenCode 侧对象并记 project_id_source。
    resolved, source = resolve_project_id(a.master_dir, a.opencode)
    if resolved:
        project = resolved
    elif is_full_project_id(a.project):
        project, source = a.project, "arg"
    else:
        project = ""

    inv = build_inventory(project, a.master_dir, a.opencode, project_source=source)
    if a.json:
        print(json.dumps(inv, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(inv, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
