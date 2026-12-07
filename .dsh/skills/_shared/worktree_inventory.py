#!/usr/bin/env python3
"""worktree_inventory —— 项目治理共享盘点模块（单一权威，纯标准库）

以项目为治理锚点，盘点四类对象并建立关联，输出 JSON：
  - changes:        openspec `list --json` 的 change 清单（name/status）
  - sessions:       会话清单（一审 `opencode db` 读 `session_v2`；回退 API / CLI），含 location、time_idle、time_updated、parent_id、category: master/attached/orphan
  - worktrees_api:  已保存 worktree 清单（一审 `opencode db` 读 `worktree` 表；回退 `GET /api/worktree?projectID=`）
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
    opencode db:   只读 SELECT（一审）——Q1 `project` 解析 projectID、Q2 `session_v2`
                   取会话标题与 time_idle、Q3 `worktree` 取已保存 worktree 全量；
                   非 SELECT 拒绝、空集 [] + exit 0 视为成功、坏 SQL 记 db-failed
    opencode API:  回退——GET /api/project、GET /api/session?project=、GET /api/worktree?projectID=
    CLI:           末级回退——opencode session list（JSON 解析先去 UTF-8 BOM）
    git:           worktree list --porcelain、for-each-ref refs/heads/feature/*、
                   status --porcelain（脏检测）、rev-parse MERGE_HEAD（冲突检测）、
                   merge-base --is-ancestor（已合并判定）、
                   rev-list --left-right --count（ahead/behind 计数）、
                   log --format=%H%x1f%s（领先提交主题）、
                   log -1 --format=%ct（载体活跃：ref / change 目录最后提交时间）、
                   ls-tree --name-only（B 形态：分支树上 tasks.md 存在性）、
                   show <branch>:<path>（B 形态：分支侧 tasks.md 读取）
    元数据回退链 db -> API -> CLI，逐级记因（session_source / worktree_source /
    changes_source 原值），[禁止] 吞成空集。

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
      max(目录内会话 time_idle 最大值（不可得回退 time_updated）, committerdate)
      （source ∈ session / branch / session+branch 两源并列；会话侧参与时
      session_clock ∈ idle / updated 记因——time_updated 会被浏览抬升）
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
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import data_plane
import declaration_root
import worktree_branch_changes
import dsh_source
import dsh_sessions

_BIN_CACHE = {}


def resolve_executable(name):
    """外部命令名 -> 可执行路径（Windows 含 PATHEXT，由 `shutil.which` 处理）。

    返回 `(path, None)` 或 `(None, "unresolved:<name>")`。解析结果按名缓存。
    解析失败 [禁止] 退化成「命令可用但输出为空」——那是 F-69 的 fail-open 路径。
    """
    if name and os.path.isabs(name) and os.path.exists(name):
        return name, None
    if name in _BIN_CACHE:
        return _BIN_CACHE[name]
    path = shutil.which(name) if name else None
    result = (path, None) if path else (None, "unresolved:" + str(name))
    _BIN_CACHE[name] = result
    return result


def run(cmd):
    """执行命令并返回 (exit_code, stdout, stderr)。跨平台，utf-8 容错。

    `cmd[0]` 先经 `resolve_executable` 解析（Windows `.cmd` shim 裸名直调会抛
    `FileNotFoundError`）；解析失败直接返回 `127` + `unresolved:<name>`，不再调用
    子进程，也 [禁止] 让调用方读成「源可得但空集」。

    stdout 统一去 UTF-8 BOM（opencode CLI 的 JSON 输出实测带 BOM，直接
    json.loads 会崩——旧 `cli-failed:invalid-json` 的直接成因）。
    """
    argv = list(cmd)
    if argv:
        path, reason = resolve_executable(argv[0])
        if not path:
            return 127, "", reason
        argv[0] = path
    try:
        p = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return p.returncode, p.stdout.lstrip("\ufeff"), p.stderr
    except FileNotFoundError:
        return 127, "", "unresolved:" + str(argv[0])


def git(dirpath, *args):
    """git -C <dirpath> <args...>：全部 git 命令经此执行，显式锁定仓库目录。"""
    return run(["git", "-C", str(dirpath)] + list(args))


def normalize(p: str) -> str:
    """路径归一化：统一为正斜杠。"""
    if not p:
        return p
    return p.replace("\\", "/").rstrip("/")


def norm_key(p: str) -> str:
    """比较键：正斜杠 + 小写（Windows 路径大小写 / 分隔符不敏感）。"""
    return normalize(p).lower()


def opencode_api(method, path, opencode_bin="opencode"):
    """调用 opencode api，返回 (ok, data)。失败回退 CLI 时由调用方标记。"""
    code, out, err = run([opencode_bin, "api", method, path])
    if code != 0:
        return False, {"error": out + err}
    try:
        return True, json.loads(out)
    except json.JSONDecodeError:
        return False, {"error": "invalid json: " + out[:200]}


# ---- opencode db 只读查询面（一审入口，2026-11-07 起）----
#
# 三条查询是元数据的全部新采集面；回退链 db -> API -> CLI 逐级记因。
# 护栏：①非 SELECT 拒绝；②argv 数组传参（不拼 shell）；③schema 指纹
# （版本 + 命中表 + 耗时）；④[禁止] 直接读写 opencode.db 文件。

_SQL_PROJECTS = "select id, worktree from project"
_SQL_SESSIONS = (
    "select id, directory, title, time_created, time_idle, time_updated, "
    "project_id, parent_id from session_v2 where project_id = '{pid}'"
)
_SQL_WORKTREES = (
    "select project_id, directory, strategy, time_created "
    "from worktree where project_id = '{pid}'"
)

_DB_QUERY_LOG = []
_SOURCE_REASONS = {}


def _reset_source_reasons():
    """清空回退记因（每次盘点开始前调用）。"""
    _SOURCE_REASONS.clear()


def _db_table_of(sql):
    """从 SQL 取被查表名（仅用于指纹，不参与判定）。"""
    parts = str(sql).lower().split(" from ", 1)
    if len(parts) != 2:
        return "?"
    return parts[1].split()[0].strip("`;,") or "?"


def _reset_db_log():
    """清空查询日志（每次盘点开始前调用，指纹只记本轮）。"""
    del _DB_QUERY_LOG[:]


def opencode_db(sql, opencode_bin="opencode"):
    """opencode db SELECT 只读查询（一审入口）。返回 (data, error)。

    - 非 SELECT 语句直接拒绝（护栏 ①，`opencode db` 自身可跑写语句）；
    - argv 数组传参（护栏 ②），[禁止] 拼 shell 字符串 / shell=True；
    - 空集 `[]` + exit 0 是合法「没有对象」，不算失败；
    - 非零退出 / JSON 解析失败 / 非数组 -> (None, "db-failed:<...>")。
    """
    if not isinstance(sql, str) or not sql.strip().lower().startswith("select"):
        return None, "non-select-rejected"
    started = time.time()
    code, out, err = run([opencode_bin, "db", sql, "--format", "json"])
    elapsed_ms = int(round((time.time() - started) * 1000))
    if code != 0:
        msg = (" ".join((out + " " + err).split()))[:200]
        _DB_QUERY_LOG.append({"table": _db_table_of(sql), "ms": elapsed_ms, "ok": False})
        return None, "db-failed:" + (msg or "exit-" + str(code))
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        _DB_QUERY_LOG.append({"table": _db_table_of(sql), "ms": elapsed_ms, "ok": False})
        return None, "db-failed:invalid-json:" + out[:80]
    if not isinstance(data, list):
        _DB_QUERY_LOG.append({"table": _db_table_of(sql), "ms": elapsed_ms, "ok": False})
        return None, "db-failed:non-array"
    _DB_QUERY_LOG.append({"table": _db_table_of(sql), "ms": elapsed_ms, "ok": True})
    return data, None


def db_probe(opencode_bin="opencode"):
    """schema 指纹（护栏 ③）：opencode 版本 + 命中表 + 单条查询耗时。

    原值进报告「口径与记因」，表名漂移可追到断点；不参与任何判定。
    """
    if not _DB_QUERY_LOG:
        return {"opencode_version": None, "tables": [], "queries": []}
    code, out, _ = run([opencode_bin, "--version"])
    version = out.strip() if code == 0 else None
    return {
        "opencode_version": version,
        "tables": sorted({q["table"] for q in _DB_QUERY_LOG}),
        "queries": list(_DB_QUERY_LOG),
    }


def _sql_for_project(template, project):
    """校验完整 projectID 后拼入 SQL；不合法 -> None（不发起查询）。"""
    if not is_full_project_id(project):
        return None
    return template.format(pid=project)



def fetch_changes(openspec_bin="openspec"):
    """openspec change 清单：`openspec list --json` -> [{name, status}]。"""
    code, out, err = run([openspec_bin, "list", "--json"])
    if code != 0:
        detail = (out + err).strip()[:200]
        if detail.startswith("unresolved:"):
            return [], detail
        return [], "cli-failed:" + (detail or f"rc={code}")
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


def _normalize_session(s):
    """把 db / API / CLI 三种会话形状归一为同一记录（category 由调用方补）。"""
    loc = s.get("location") or {}
    t = s.get("time") or {}
    raw_dir = s.get("directory") or loc.get("directory") or ""
    out = {
        "id": s.get("id", ""),
        "title": s.get("title") or "",
        "projectID": s.get("projectID") or s.get("project_id") or "",
        "time_idle": s.get("time_idle", t.get("idle")),
        "time_updated": s.get("time_updated", t.get("updated")),
        "time_created": s.get("time_created", t.get("created")),
        "directory": normalize(raw_dir),
        "parent_id": s.get("parent_id", s.get("parentID")),
    }
    # 可选键（DSH 源与未来宿主）：存在才透传，OpenCode 形状保持原样
    for key in ("archived", "source", "idle_source", "host_worktree", "working_directory",
                "worktree_branch", "attribution_source", "session_dir_present", "on_disk"):
        if key in s:
            out[key] = s[key]
    return out


def fetch_sessions(project, opencode_bin="opencode"):
    """会话清单：db（一审）-> API -> CLI，逐级记因。返回 (items, source)。

    source ∈ db / api / cli / db-failed:<...> / api+cli-failed:<...> /
    skipped:invalid-projectID；空集 [] + exit 0 是合法「无会话」。
    """
    sql = _sql_for_project(_SQL_SESSIONS, project)
    if sql is None:
        return [], "skipped:invalid-projectID"
    data, db_err = opencode_db(sql, opencode_bin)
    if data is not None:
        return [_normalize_session(s) for s in data if isinstance(s, dict)], "db"
    _SOURCE_REASONS["sessions"] = db_err

    ok, apidata = opencode_api(
        "GET", f"/api/session?project={project}&limit=1000", opencode_bin,
    )
    if ok:
        items = apidata.get("data", apidata if isinstance(apidata, list) else [])
        return [_normalize_session(s) for s in items if isinstance(s, dict)], "api"

    code, out, err = run([opencode_bin, "session", "list", "--max-count", "1000", "--format", "json"])
    if code != 0:
        return [], "api+cli-failed:" + (" ".join((out + " " + err).split()))[:200]
    try:
        # CLI 的 JSON 输出实测带 UTF-8 BOM；`run()` 已剥离一次，此处再兜一次底
        # （旧 `cli-failed:invalid-json` 的直接成因，见 inventory-contract）。
        items = json.loads(out.lstrip("\ufeff"))
    except json.JSONDecodeError:
        return [], "api+cli-failed:invalid-json:" + out[:80]
    if isinstance(items, dict):
        items = items.get("data", [])
    return [_normalize_session(s) for s in items if isinstance(s, dict)], "cli"


def fetch_worktrees_api(project, opencode_bin="opencode"):
    """已保存 worktree 清单：db（一审，`worktree` 表）-> API。返回 (items, source)。"""
    sql = _sql_for_project(_SQL_WORKTREES, project)
    if sql is None:
        return [], "skipped:invalid-projectID"
    data, db_err = opencode_db(sql, opencode_bin)
    if data is not None:
        return [
            {"directory": normalize(w.get("directory", "")), "strategy": w.get("strategy") or ""}
            for w in data if isinstance(w, dict)
        ], "db"
    _SOURCE_REASONS["worktrees"] = db_err

    ok, apidata = opencode_api("GET", f"/api/worktree?projectID={project}", opencode_bin)
    if not ok:
        return [], "db-failed:" + db_err
    if isinstance(apidata, dict):
        apidata = apidata.get("value", apidata.get("data", []))
    return (
        [
            {"directory": normalize(w.get("directory", "")), "strategy": w.get("strategy") or ""}
            for w in apidata if isinstance(w, dict)
        ],
        "api",
    )


_FULL_PROJECT_ID = re.compile(r"[0-9a-f]{40}\Z")


def is_full_project_id(value):
    """projectID 是否完整（40 位十六进制）。路径目录名前缀（如 `338194`）不是合法 projectID。"""
    return bool(value) and bool(_FULL_PROJECT_ID.match(str(value)))


def resolve_project_id(master_dir, opencode_bin="opencode"):
    """按 master_dir 的 canonical 解析**完整** projectID（[禁止] 用路径前缀）。

    一审 `opencode db` 查 `project` 表、匹配 `project.worktree`（canonical）；
    db 失败才回退 `GET /api/project`。返回 (project_id, source)：
    source ∈ `resolved` / `not-found` / `db-failed:<...>` / `api-failed:<...>`。
    """
    target = normalize(master_dir).lower()

    data, db_err = opencode_db(_SQL_PROJECTS, opencode_bin)
    if data is not None:
        for p in data:
            if isinstance(p, dict) and normalize(p.get("worktree", "")).lower() == target:
                return str(p.get("id", "")), "resolved"
        return "", "not-found"
    _SOURCE_REASONS["project"] = db_err

    ok, apidata = opencode_api("GET", "/api/project", opencode_bin)
    if not ok:
        err = str((apidata or {}).get("error", ""))[:120] if isinstance(apidata, dict) else ""
        return "", db_err + ";api-failed:" + err
    projects = apidata if isinstance(apidata, list) else (apidata or {}).get("data", [])
    for p in projects if isinstance(projects, list) else []:
        if not isinstance(p, dict):
            continue
        if normalize(p.get("canonical", "")).lower() == target:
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


# ---------- 目标机只读面：bare 仓分支（task 1.x）----------

REMOTE_TIMEOUT = 10
REFS_MARK = "===REFSPANEL==="
WT_MARK = "===WTPANEL==="
LS_MARK = "===LSPANEL==="
# 目标机 home 根（D-47：双根收敛后唯一物理根；旧根仅兼容窗口 symlink，不由本引擎探测）
TARGET_HOME_ROOT = "~/.aindops"
# F-187：repo 实存探测的候选面（新根优先；旧根仅兼容窗口兜底）
TARGET_HOME_ROOTS = ("~/.aindops", "~/.andops")
TARGET_REPO_NAMES = ("aindops", "andops")
REPO_MARK = "===REPOPANEL==="


class TargetRepoProbeError(Exception):
    """repo 探测的 ssh 整体失败（连接 / 权限层），由调用方转 unobserved。"""


def _machine_coords(master_dir):
    """机器声明面 -> 目标机坐标。返回 (coords|None, reason)。

    坐标读法：`<声明面根>/machines/active` 取机器名（忽略 `#` 行后须恰一条），
    再读 `machines/<名>.env` 的 `HOST` / `SSH_USER`。[禁止] 臆测默认机。
    规则正文 = `./norms/flow/AGENTS-deploy.md` §九（本函数只做读取）。
    """
    host_dir, why = declaration_root.detect(master_dir)
    if not host_dir:
        return None, "declaration-root-" + str(why)
    base = Path(master_dir) / host_dir / "machines"
    try:
        lines = [ln.strip() for ln in (base / "active").read_text(encoding="utf-8-sig").splitlines()]
    except OSError:
        return None, "active-missing"
    names = [ln for ln in lines if ln and not ln.startswith("#")]
    if len(names) != 1:
        return None, "active-malformed"
    values = {}
    try:
        for ln in (base / (names[0] + ".env")).read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"^([A-Z_]+)=(.*)$", ln.strip())
            if m:
                values[m.group(1)] = m.group(2).strip()
    except OSError:
        return None, "machine-env-missing:" + names[0]
    if not values.get("HOST") or not values.get("SSH_USER"):
        return None, "machine-env-incomplete:" + names[0]
    return {"machine": names[0], "host": values["HOST"], "ssh_user": values["SSH_USER"]}, None


def _project_namespace(master_dir):
    """项目命名空间（`deploy/project.yaml` 首键 `namespace`）；缺失返回 None。"""
    try:
        text = (Path(master_dir) / "deploy" / "project.yaml").read_text(encoding="utf-8-sig")
    except OSError:
        return None
    for ln in text.splitlines():
        m = re.match(r"^namespace:[ \t]*([A-Za-z0-9._-]+)", ln)
        if m:
            return m.group(1)
    return None


def _remote_read(host, user, script, timeout=REMOTE_TIMEOUT):
    """只读 ssh：脚本经 base64 传输（避开引号转义）。返回 (rc, stdout, stderr)。"""
    payload = base64.b64encode(script.encode("utf-8")).decode("ascii")
    return run([
        "ssh", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={timeout}",
        f"{user}@{host}", f"echo {payload} | base64 -d | bash -s",
    ])


def _split_panels(out):
    """按标记切两段；缺失标记的单段视为空。"""
    refs, wt, panel = [], [], None
    for ln in out.splitlines():
        if ln.strip() == REFS_MARK:
            panel = refs
            continue
        if ln.strip() == WT_MARK:
            panel = wt
            continue
        if panel is not None:
            panel.append(ln)
    return refs, wt


def _parse_target_refs(lines):
    """`%(refname:short)|%(objectname)` -> [(name, sha)]。"""
    rows = []
    for ln in lines:
        if "|" not in ln:
            continue
        name, sha = ln.split("|", 1)
        name, sha = name.strip(), sha.strip()
        if name and re.fullmatch(r"[0-9a-f]{40}", sha):
            rows.append((name, sha))
    return rows


def _parse_worktree_branches(lines):
    """`git worktree list --porcelain` -> {branch: path}（跳过 bare / detached）。"""
    out, path = {}, None
    for ln in lines:
        if ln.startswith("worktree "):
            path = normalize(ln[len("worktree "):].strip())
        elif ln.startswith("branch refs/heads/") and path:
            out[ln[len("branch refs/heads/"):].strip()] = path
    return out


def _branch_tip_facts(master_dir, sha):
    """本机对象库判定尖端事实。返回 dict；本机缺对象时 `merged_to_master=None` + 记因。"""
    code, _, _ = git(master_dir, "cat-file", "-e", sha + "^{commit}")
    if code != 0:
        return {"merged_to_master": None, "behind_master": None, "subject": None,
                "last_commit_unix": None, "undecidable": "object-not-local"}
    merged = git(master_dir, "merge-base", "--is-ancestor", sha, "master")[0] == 0
    behind_out = git(master_dir, "rev-list", "--count", sha + "..master")[1].strip()
    behind = int(behind_out) if behind_out.isdigit() else None
    subject = git(master_dir, "log", "-1", "--format=%s", sha)[1].strip() or None
    ct = git(master_dir, "log", "-1", "--format=%ct", sha)[1].strip()
    return {
        "merged_to_master": merged,
        "behind_master": behind,
        "subject": subject,
        "last_commit_unix": int(ct) if ct.isdigit() else None,
        "undecidable": None,
    }


def _parse_worktree_records(lines):
    """`git worktree list --porcelain` -> 记录列表。

    记录字段：`path` / `branch`（None = detached 或 bare）/ `head_sha` /
    `detached` / `locked` / `prunable` / `bare`。
    """
    records, cur = [], None
    for raw in lines:
        s = raw.rstrip()
        if not s.strip():
            continue
        if s.startswith("worktree "):
            if cur is not None:
                records.append(cur)
            cur = {"path": normalize(s[len("worktree "):].strip()), "branch": None,
                   "head_sha": None, "detached": False, "locked": False,
                   "prunable": False, "bare": False}
            continue
        if cur is None:
            continue
        if s.startswith("HEAD "):
            cur["head_sha"] = s[len("HEAD "):].strip() or None
        elif s.startswith("branch "):
            ref = s[len("branch "):].strip()
            cur["branch"] = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref
        elif s.strip() == "detached":
            cur["detached"] = True
        elif s.strip() == "bare":
            cur["bare"] = True
        elif s.startswith("locked"):
            cur["locked"] = True
        elif s.startswith("prunable"):
            cur["prunable"] = True
    if cur is not None:
        records.append(cur)
    return records


def _target_worktree_summary(rows):
    """目标机工作树面计数（`unregistered = None` 表示该子面未观测）。"""
    if rows is None:
        return None
    attached = sum(1 for r in rows if r.get("registered") and r.get("branch"))
    detached = sum(1 for r in rows if r.get("registered") and not r.get("branch"))
    unreg = [r for r in rows if not r.get("registered")]
    unregistered = None if any(r.get("undecidable") == "ls-unavailable" for r in rows) else len(unreg)
    return {"attached": attached, "detached": detached,
            "unregistered": unregistered,
            "undecidable": sum(1 for r in rows if r.get("undecidable"))}


def _parse_panel_rc(out, mark):
    """从面板输出取 `<MARK>-rc=<n>`；缺失或非整数返回 None（调用方按 rc-missing 记因）。"""
    prefix = f"{mark}-rc="
    for line in out.splitlines():
        s = line.strip()
        if s.startswith(prefix):
            try:
                return int(s[len(prefix):].strip())
            except ValueError:
                return None
    return None


def _strip_panel_rc(lines, mark):
    """去掉面板尾部的哨兵 rc 行，返回纯数据行。"""
    prefix = f"{mark}-rc="
    return [ln for ln in lines if not ln.strip().startswith(prefix)]


def _resolve_target_repo(remote, coords, names=None):
    """一次 ssh 探测「候选根 × 候选仓名」的实存 bare 仓；返回 probe 或 None。

    命中判据 = 目录存在 + `git -C <repo> rev-parse --is-bare-repository` 成功；
    多命中按候选顺序（新根优先、声明命名空间优先）取第一，全部命中写入 candidates。
    ssh 整体失败抛 `TargetRepoProbeError`，由调用方转 `unobserved:ssh-failed:<tail>`。
    """
    repo_names = []
    for n in (names or TARGET_REPO_NAMES):
        n = str(n or "").strip()
        if n and n not in repo_names:
            repo_names.append(n)
    if not repo_names:
        repo_names = list(TARGET_REPO_NAMES)
    paths = []
    for root in TARGET_HOME_ROOTS:
        for name in repo_names:
            paths.append((root, name, f"{root}/repos/{name}.git"))
    script = "set +e\n"
    for root, name, path in paths:
        script += (
            f"if [ -d {path} ] && git -C {path} rev-parse --is-bare-repository >/dev/null 2>&1; "
            f"then echo \"{REPO_MARK}|{root}|{name}|{path}\"; fi\n"
        )
    rc, out, err = remote(coords["host"], coords["ssh_user"], script)
    if rc != 0:
        tail = (err.strip().splitlines() or ["rc=" + str(rc)])[-1]
        raise TargetRepoProbeError("ssh-failed:" + tail)
    candidates = []
    for line in out.splitlines():
        s = line.strip()
        if not s.startswith(REPO_MARK + "|"):
            continue
        parts = s.split("|", 3)
        if len(parts) != 4:
            continue
        _, root, name, path = parts
        if not root or not name or not path:
            continue
        candidates.append({"root": root, "repo_name": name, "repo_path": path})
    if not candidates:
        return None
    chosen = candidates[0]
    return {
        "root": chosen["root"],
        "repo_name": chosen["repo_name"],
        "repo_path": chosen["repo_path"],
        "worktrees_root": f"{chosen['root']}/worktrees/{chosen['repo_name']}",
        "candidates": candidates,
    }


def fetch_target_side(master_dir, remote=None, facts=None):
    """目标机只读面一次性取数（分支 + 工作树）。返回 dict。

    `source ∈ observed / partial:<faces> / unobserved:<reason>`；`faces` 逐面记
    `{rc, reason}`（rc=None 表示哨兵缺失）。未观测或某面失败时对应面为 None
    （[禁止] 用 `[]` 冒充空集）；失败面不阻断其余面。repo 由实存探测定位
    （`probe.repo_candidates` 留痕），不再由 namespace 拼路径。
    """
    remote = remote or _remote_read
    facts = facts or _branch_tip_facts
    coords, why = _machine_coords(master_dir)
    if not coords:
        return {"source": "unobserved:" + str(why), "branches": None, "worktrees": None,
                "summary": None, "faces": None, "probe": None}
    namespace = _project_namespace(master_dir)
    if not namespace:
        return {"source": "unobserved:project-namespace-missing", "branches": None,
                "worktrees": None, "summary": None, "faces": None, "probe": None}
    names = [namespace]
    for n in TARGET_REPO_NAMES:
        if n not in names:
            names.append(n)
    try:
        probe = _resolve_target_repo(remote, coords, names=names)
    except TargetRepoProbeError as exc:
        return {"source": "unobserved:" + str(exc), "branches": None, "worktrees": None,
                "summary": None, "faces": None, "probe": None}
    if not probe:
        return {"source": "unobserved:repo-not-found", "branches": None, "worktrees": None,
                "summary": None, "faces": None, "probe": None}
    repo = probe["repo_path"]
    wt_root = probe["worktrees_root"]
    script = (
        f"echo {REFS_MARK}\n"
        f"git -C {repo} for-each-ref --format='%(refname:short)|%(objectname)' refs/heads\n"
        f"echo \"{REFS_MARK}-rc=$?\"\n"
        f"echo {WT_MARK}\n"
        f"git -C {repo} worktree list --porcelain\n"
        f"echo \"{WT_MARK}-rc=$?\"\n"
        f"echo {LS_MARK}\n"
        f"ls -1 {wt_root}/ 2>/dev/null\n"
        f"echo \"{LS_MARK}-rc=$?\"\n"
    )
    rc, out, err = remote(coords["host"], coords["ssh_user"], script)
    if rc != 0:
        tail = (err.strip().splitlines() or ["rc=" + str(rc)])[-1]
        return {"source": "unobserved:ssh-failed:" + tail, "branches": None, "worktrees": None,
                "summary": None, "faces": None, "probe": probe}
    refs_panel, wt_panel, ls_panel = _split_three_panels(out, REFS_MARK, WT_MARK, LS_MARK)
    faces = {}
    face_failures = []
    panel_rcs = {}
    for face, mark in (("refs", REFS_MARK), ("worktrees", WT_MARK), ("ls", LS_MARK)):
        panel_rc = _parse_panel_rc(out, mark)
        panel_rcs[face] = panel_rc
        if panel_rc == 0:
            faces[face] = {"rc": 0, "reason": None}
        else:
            reason = "rc-missing" if panel_rc is None else f"rc={panel_rc}"
            faces[face] = {"rc": panel_rc, "reason": reason}
            face_failures.append(face)
    refs_data = _strip_panel_rc(refs_panel, REFS_MARK)
    wt_data = _strip_panel_rc(wt_panel, WT_MARK)
    ls_data = _strip_panel_rc(ls_panel, LS_MARK)
    records = _parse_worktree_records(wt_data)
    wt_ok = panel_rcs["worktrees"] == 0
    ls_ok = panel_rcs["ls"] == 0
    names_ls = [ln.strip() for ln in ls_data if ln.strip()]
    registered_paths = {r["path"] for r in records if not r["bare"]}
    registered_names = {p.rsplit("/", 1)[-1] for p in registered_paths}
    worktrees = []
    if wt_ok:
        for rec in records:
            if rec["bare"]:
                continue
            worktrees.append({
                "path": rec["path"], "branch": rec["branch"], "head_sha": rec["head_sha"],
                "detached": rec["detached"], "locked": rec["locked"], "prunable": rec["prunable"],
                "registered": True, "machine": coords["machine"], "dirty_files": None,
                "undecidable": None if rec["head_sha"] is not None else "head-missing",
            })
        if ls_ok:
            base = sorted(registered_paths)[0].rsplit("/", 1)[0] if registered_paths else wt_root
            for name in sorted(set(names_ls)):
                if name in registered_names:
                    continue
                worktrees.append({
                    "path": f"{base}/{name}", "branch": None, "head_sha": None,
                    "detached": False, "locked": False, "prunable": False,
                    "registered": False, "machine": coords["machine"], "dirty_files": None,
                    "undecidable": None,
                })
        else:
            worktrees.append({
                "path": f"{wt_root}/<unregistered>", "branch": None, "head_sha": None,
                "detached": False, "locked": False, "prunable": False, "registered": False,
                "machine": coords["machine"], "dirty_files": None, "undecidable": "ls-unavailable",
            })
    attached = ({r["branch"]: r["path"] for r in worktrees
                 if r.get("registered") and r.get("branch")} if wt_ok else {})
    branches = None
    if panel_rcs["refs"] == 0:
        branches = []
        for name, sha in _parse_target_refs(refs_data):
            f = facts(master_dir, sha) or {}
            branches.append({
                "name": name,
                "tip_sha": sha,
                "worktree_attached": (name in attached) if wt_ok else None,
                "worktree_path": attached.get(name) if wt_ok else None,
                "merged_to_master": f.get("merged_to_master"),
                "behind_master": f.get("behind_master"),
                "subject": f.get("subject"),
                "last_commit_unix": f.get("last_commit_unix"),
                "undecidable": f.get("undecidable"),
                "machine": coords["machine"],
            })
    source = "observed" if not face_failures else "partial:" + ",".join(face_failures)
    return {"source": source, "branches": branches,
            "worktrees": worktrees if wt_ok else None,
            "summary": _target_worktree_summary(worktrees) if wt_ok else None,
            "faces": faces, "probe": probe}

def fetch_target_branches(master_dir, remote=None, facts=None):
    """目标机 bare 仓分支面（兼容入口）。返回 (rows|None, source)。"""
    side = fetch_target_side(master_dir, remote=remote, facts=facts)
    return side["branches"], side["source"]


def _target_branch_summary(rows):
    """三类投影计数（报告侧只需过滤；此处只给结构断言用）。"""
    if rows is None:
        return None
    attached = sum(1 for r in rows if r["worktree_attached"])
    merged_orphan = sum(1 for r in rows if not r["worktree_attached"] and r["merged_to_master"] is True)
    unmerged_orphan = sum(1 for r in rows if not r["worktree_attached"] and r["merged_to_master"] is False)
    return {"attached": attached, "orphan_merged": merged_orphan,
            "orphan_unmerged": unmerged_orphan, "undecidable": len(rows) - attached - merged_orphan - unmerged_orphan}


# ---------- stash 清单（task 3.x）----------


def _reachable_objects(master_dir):
    """「stash 之外」可达对象集（判据机械投影）；失败返回 None。

    [必须] `--exclude=refs/stash`（且置于 `--all` 之前）——`--all` 内含 `refs/stash`
    自身，不排除则活 stash 的 blob 必然「可达」，`restorable` 恒真（假绿，F-158 实测）。
    """
    code, out, _ = git(master_dir, "rev-list", "--objects", "--exclude=refs/stash", "--all")
    if code != 0:
        return None
    return {ln.split(" ", 1)[0] for ln in out.splitlines() if ln}


def _stash_files(master_dir, ref):
    """stash 条目改动面：tracked（对第一父 diff）+ untracked（第三父 `^3` 树）。

    返回 (files, {path: blob})。untracked 面 [禁止] 省略——只含未跟踪件的 stash
    会得到空 files 而误判「可还原」（与 `--exclude` 假绿同族，F-158 实测）。
    """
    files, blobs = [], {}
    code, out, _ = git(master_dir, "diff", "--name-status", ref + "^", ref)
    if code == 0:
        for ln in out.splitlines():
            cols = ln.split("\t")
            if len(cols) < 2:
                continue
            path = cols[-1].strip()
            files.append(path)
            rc, blob, _ = git(master_dir, "rev-parse", ref + ":" + path)
            blobs[path] = blob.strip() if rc == 0 else ""
    code3, out3, _ = git(master_dir, "rev-parse", "--verify", "--quiet", ref + "^3")
    if code3 == 0 and out3.strip():
        _, tree, _ = git(master_dir, "ls-tree", "-r", "--name-only", ref + "^3")
        for ln in tree.splitlines():
            path = ln.strip()
            if not path or path in blobs:
                continue
            files.append(path)
            rc, blob, _ = git(master_dir, "rev-parse", ref + "^3:" + path)
            blobs[path] = blob.strip() if rc == 0 else ""
    return files, blobs


def _fetch_local_stashes(master_dir, reachable=None):
    """本地 stash 清单（只读）。返回 (rows|None, source)。

    source ∈ `git` / `unobserved:<reason>`；未观测时 rows = None。
    目录缺失时不外呼 git（先判 `Path.is_dir`），记 `unobserved:dir-missing`。
    `restorable` 判据 = `skills/_shared/references/safety-redlines.md` §三
    「内容可由 git 还原」的机械投影：每个改动文件的 stash 侧 blob 是否在
    可达对象集内（design D4）。
    """
    if not master_dir or not Path(master_dir).is_dir():
        return None, "unobserved:dir-missing"
    code, out, err = git(master_dir, "stash", "list", "--format=%gd|%H|%gs")
    if code != 0:
        tail = (err.strip().splitlines() or ["rc=" + str(code)])[-1]
        return None, "unobserved:git-failed:" + tail
    reach = _reachable_objects(master_dir) if reachable is None else reachable
    rows = []
    for ln in out.splitlines():
        parts = ln.split("|", 2)
        if len(parts) < 3:
            continue
        ref, commit, subject = parts[0].strip(), parts[1].strip(), parts[2].strip()
        m = re.search(r"(?:WIP )?on (\S+):", subject, re.I)
        base_branch = m.group(1) if m else None
        files, blobs = _stash_files(master_dir, ref)
        unreachable = []
        if reach is not None:
            for f in files:
                blob = blobs.get(f, "")
                if not blob or blob not in reach:
                    unreachable.append(f)
        rows.append({
            "ref": ref,
            "commit": commit,
            "message": subject,
            "base_branch": base_branch,
            "files": files,
            "restorable": (len(unreachable) == 0) if reach is not None else None,
            "unreachable_files": unreachable,
            "machine": "local",
            "source": "local",
            "undecidable": None,
        })
    return rows, "git"


STASH_MARK = "===STASHPANEL==="
STASH_REACH_MARK = "===STASHREACHPANEL==="
STASH_DETAIL_MARK = "===STASHDETAILPANEL==="

# 目标机 bare 仓 stash 面（一次 ssh 三段面板）。
# bare 仓无工作树，[禁止] `git stash list`（报 "must be run in a work tree"）；
# 改为 reflog 取条目、`diff` 取 tracked 面、第三父 `^3` 取 untracked 面。
# 每条 git 调用失败即打 `#ERR`（[禁止] 静默空集）。
_TARGET_STASH_SCRIPT = r"""echo {m1}
git -C {repo} log -g --format='%gd|%H|%gs' refs/stash 2>/dev/null || echo "#ERR stash-log"
echo {m2}
git -C {repo} rev-list --objects --exclude=refs/stash --all 2>/dev/null || echo "#ERR rev-list"
echo {m3}
git -C {repo} log -g --format='%gd' refs/stash 2>/dev/null | while read -r r; do
  echo "#REF $r"
  git -C {repo} diff --name-status "$r^" "$r" 2>/dev/null | while IFS=$'\t' read -r st p; do
    [ -z "$p" ] && continue
    echo "#FILE $p|$(git -C {repo} rev-parse "$r:$p" 2>/dev/null || echo -)"
  done
  if git -C {repo} rev-parse --verify --quiet "$r^3" >/dev/null 2>&1; then
    git -C {repo} ls-tree -r --name-only "$r^3" 2>/dev/null | while read -r p; do
      [ -z "$p" ] && continue
      echo "#FILE $p|$(git -C {repo} rev-parse "$r^3:$p" 2>/dev/null || echo -)"
    done
  fi
done
"""


def _split_three_panels(out, first, second, third):
    """按三个标记切面板；缺失标记的段落按空处理。"""
    panels = {first: [], second: [], third: []}
    current = None
    for ln in out.splitlines():
        s = ln.strip()
        if s in panels:
            current = s
            continue
        if current is not None:
            panels[current].append(ln)
    return panels[first], panels[second], panels[third]


def fetch_target_stashes(master_dir):
    """目标机 bare 仓 stash 面（只读）。返回 (rows|None, source)。

    source ∈ `observed` / `unobserved:<reason>`；未观测时 rows = None。
    `restorable` 与本地同构：改动件 blob 是否落在**排除 `refs/stash` 后**的可达集内；
    远端不可判（可达集空 / blob 解析失败）记 `undecidable`，[禁止] 默认判可还原。
    """
    coords, why = _machine_coords(master_dir)
    if not coords:
        return None, "unobserved:" + str(why)
    namespace = _project_namespace(master_dir)
    if not namespace:
        return None, "unobserved:project-namespace-missing"
    repo = f"{TARGET_HOME_ROOT}/repos/{namespace}.git"
    script = _TARGET_STASH_SCRIPT.format(
        m1=STASH_MARK, m2=STASH_REACH_MARK, m3=STASH_DETAIL_MARK, repo=repo
    )
    rc, out, err = _remote_read(coords["host"], coords["ssh_user"], script)
    if rc != 0:
        tail = (err.strip().splitlines() or ["rc=" + str(rc)])[-1]
        return None, "unobserved:ssh-failed:" + tail
    head_panel, reach_panel, detail_panel = _split_three_panels(
        out, STASH_MARK, STASH_REACH_MARK, STASH_DETAIL_MARK
    )
    bad = [ln.strip() for panel in (head_panel, reach_panel, detail_panel)
           for ln in panel if ln.strip().startswith("#ERR")]
    if bad:
        return None, "unobserved:git-failed:" + bad[0].replace("#ERR ", "")
    reach = {ln.split(" ", 1)[0].strip() for ln in reach_panel if ln.strip()}
    reach_ok = bool(reach)
    files_by_ref = {}
    current = None
    for ln in detail_panel:
        s = ln.strip()
        if s.startswith("#REF "):
            current = s[len("#REF "):].strip()
            files_by_ref[current] = []
        elif s.startswith("#FILE ") and current is not None:
            parts = s[len("#FILE "):].split("|")
            if len(parts) >= 2:
                files_by_ref[current].append((parts[0].strip(), parts[1].strip()))
    rows = []
    for ln in head_panel:
        parts = ln.split("|", 2)
        if len(parts) < 3:
            continue
        ref, commit, subject = (x.strip() for x in parts)
        m = re.match(r"On (\S+):", subject)
        entries = files_by_ref.get(ref, [])
        unreachable, undecidable = [], None
        for path, blob in entries:
            if not reach_ok:
                undecidable = "reach-unavailable"
                break
            if blob == "-":
                undecidable = "blob-unresolved"
                break
            if blob not in reach:
                unreachable.append(path)
        rows.append({
            "ref": ref,
            "commit": commit,
            "message": subject,
            "base_branch": m.group(1) if m else None,
            "files": [p for p, _b in entries],
            "restorable": (len(unreachable) == 0) if undecidable is None else None,
            "unreachable_files": unreachable,
            "machine": coords["machine"],
            "source": "target",
            "undecidable": undecidable,
        })
    return rows, "observed"


def fetch_stashes(master_dir, reachable=None):
    """stash 清单（**本地 + 目标机 bare 仓双源**）。返回 (rows|None, sources)。

    `sources` 为对象 `{local, target}`：`local ∈ git / unobserved:<reason>`；
    `target ∈ observed / unobserved:<reason>`。两侧均未观测 -> rows = None
    （[禁止] 用空集冒充未观测）。行内 `machine` / `source` 标明来源，按
    `machine` → `ref` 稳定排序。
    """
    local_rows, local_source = _fetch_local_stashes(master_dir, reachable)
    target_rows, target_source = fetch_target_stashes(master_dir)
    rows = []
    if local_rows is not None:
        rows.extend(local_rows)
    if target_rows is not None:
        rows.extend(target_rows)
    rows.sort(key=lambda r: (str(r.get("machine")), str(r.get("ref"))))
    both_none = local_rows is None and target_rows is None
    return (None if both_none else rows), {"local": local_source, "target": target_source}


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


def _session_clock(session):
    """会话活跃时钟：优先 `time_idle`（真身停手时间）；不可得回退 `time_updated`。

    返回 (unix 秒, clock)：clock ∈ idle / updated / None。`time_updated` 会被
    TUI / 桌面端浏览抬升（实测同一会话被抬约 5 分钟），只在 idle 缺失时兜底。
    """
    idle = _epoch_seconds(session.get("time_idle"))
    if idle is not None:
        return idle, "idle"
    updated = _epoch_seconds(session.get("time_updated"))
    if updated is not None:
        return updated, "updated"
    return None, None


def pick_primary_session(sessions_for_dir):
    """同目录多会话选主：顶层会话（`parent_id` 为空）中 `time_idle` 最新者。

    无顶层会话时回退全部；并列按 `time_created` 新者。返回 None = 无会话。
    """
    group = [s for s in (sessions_for_dir or []) if s]
    top = [s for s in group if not s.get("parent_id")]
    pool = top or group
    if not pool:
        return None

    def _key(s):
        unix, _ = _session_clock(s)
        created = _epoch_seconds(s.get("time_created"))
        return (unix if unix is not None else -1.0, created if created is not None else -1.0)

    return max(pool, key=_key)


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


def site_last_activity(session_unix_list, branch_unix, session_clock=None):
    """现场型活跃（per-site）= max(目录内会话 time_idle 最大值, committerdate)。

    返回 {"unix", "iso", "source"}，source ∈ session / branch / session+branch
    （两源并列）；会话侧参与时附 `session_clock` ∈ idle / updated（记因）。
    两侧均不可得 -> None（消费方按存疑处理）。stale_days 由调用方另算。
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
    result = {"unix": winner, "iso": _iso_from_unix(winner), "source": source}
    if sess is not None and session_clock:
        result["session_clock"] = session_clock
    return result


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


def _attribute_session(directory, host_worktree, master_dir_n, wt_dir_set, project_wt_prefix):
    """归属判定（D2/D3）：返回 category / worktree_path / registered / on_disk / ghost_kind。

    先按宿主工作树（或目录）在注册 worktree 集合内取最长前缀；宿主声明属本项目
    worktree 命名空间但磁盘缺失或未注册 -> ghost；否则 master（含普通子目录）/
    attached / orphan。
    """
    master_key = norm_key(master_dir_n)
    project_key = norm_key(project_wt_prefix or "")
    wt_keys = {norm_key(p): p for p in wt_dir_set if p}
    base_key = norm_key(host_worktree or directory or "")
    matched = None
    for k, p in wt_keys.items():
        if base_key == k or base_key.startswith(k + "/"):
            if matched is None or len(k) > len(norm_key(matched)):
                matched = p
    on_disk = os.path.isdir(host_worktree) if host_worktree else None
    registered = (norm_key(host_worktree) in wt_keys) if host_worktree else None
    in_project_ns = bool(
        host_worktree and project_key
        and (norm_key(host_worktree) == project_key
             or norm_key(host_worktree).startswith(project_key + "/"))
    )
    ghost_kind = None
    if host_worktree and in_project_ns and (not on_disk or not registered):
        if not on_disk and not registered:
            ghost_kind = "both"
        elif not on_disk:
            ghost_kind = "worktree-missing"
        else:
            ghost_kind = "worktree-unregistered"
        return {
            "category": "ghost", "worktree_path": host_worktree,
            "worktree_registered": registered, "on_disk": on_disk, "ghost_kind": ghost_kind,
        }
    if matched:
        if norm_key(matched) == master_key:
            return {
                "category": "master", "worktree_path": master_dir_n,
                "worktree_registered": True, "on_disk": True, "ghost_kind": None,
            }
        return {
            "category": "attached", "worktree_path": matched,
            "worktree_registered": True, "on_disk": True, "ghost_kind": None,
        }
    if directory and (norm_key(directory) == master_key
                      or norm_key(directory).startswith(master_key + "/")):
        return {
            "category": "master", "worktree_path": master_dir_n,
            "worktree_registered": True, "on_disk": True, "ghost_kind": None,
        }
    return {
        "category": "orphan", "worktree_path": None,
        "worktree_registered": None, "on_disk": None, "ghost_kind": None,
    }


def _ghost_row(s, session_dir_present):
    """幽灵会话行（D4 字段：工作树路径 / 磁盘 / git 注册 / 归属记因）。"""
    last = s.get("time_idle")
    idle_days = None
    if isinstance(last, (int, float)):
        idle_days = round((time.time() - float(last) / 1000.0) / 86400.0, 2)
    return {
        "id": s.get("id"),
        "title": s.get("title") or "",
        "parent_id": s.get("parent_id"),
        "host_worktree": s.get("host_worktree") or s.get("directory"),
        "working_directory": s.get("working_directory"),
        "worktree_branch": s.get("worktree_branch"),
        "directory": s.get("directory"),
        "session_dir_present": session_dir_present,
        "on_disk": s.get("on_disk"),
        "registered_in_git": s.get("worktree_registered"),
        "ghost_kind": s.get("ghost_kind"),
        "archived": s.get("archived"),
        "time_idle": last,
        "idle_days": idle_days,
        "source": s.get("source"),
        "idle_source": s.get("idle_source"),
    }


def build_inventory(project, master_dir, opencode_bin="opencode", project_source="arg"):
    """组装项目盘点 JSON（四对象 + 关联 + 载体感知活跃字段）。master_dir 为执行入口（当前会话，须 master 分支）。

    `project` 为**完整 projectID**（经 `resolve_project_id` 解析；[禁止] 路径前缀）；
    为空时跳过 OpenCode 侧对象（会话 / 已保存 worktree）并记 `project_id_source` 原因。
    """
    changes, changes_source = fetch_changes()
    _reset_source_reasons()
    if project_source and project_source not in ("resolved", "arg"):
        _SOURCE_REASONS["project"] = project_source
    host = dsh_source.detect_host(master_dir)
    # 归档会话候选面（task 2.3）：非 DSH 宿主无 `archivedSessionIds` 概念 -> 未观测
    archived_sessions, archived_sessions_source = None, "unobserved:not-dsh-host"
    projection_only = []
    ghost_sessions_source = "unobserved:not-dsh-host"
    if host == "dsh":
        # DSH 源链：会话按宿主目录集（master ∪ `.agents/worktrees/*`）聚合，
        # 归属以会话目录为准（F-52）；目录集不可得即 fail-closed 记因。
        dirs, dirs_reason = dsh_source.project_session_dirs(master_dir)
        if dirs:
            sessions, archived_sessions, projection_only, dsh_reasons = dsh_sessions.scan(
                dirs, project_root=master_dir
            )
            session_source = "dsh"
            archived_sessions_source = "dsh"
            attribution = dsh_reasons.get("attribution", "ok")
            ghost_sessions_source = "observed"
            if dsh_reasons.get("projection"):
                ghost_sessions_source = "partial:projection-" + str(dsh_reasons["projection"])
            elif attribution not in ("ok",):
                ghost_sessions_source = "partial:attribution-gap:" + str(attribution)
            if dsh_reasons:
                _SOURCE_REASONS["sessions"] = "; ".join(
                    f"{k}={v}" for k, v in sorted(dsh_reasons.items())
                )
        else:
            sessions = []
            session_source = "dsh-failed:" + str(dirs_reason or "unknown")
            attribution = "degraded:" + str(dirs_reason or "unknown")
            archived_sessions_source = "unobserved:project-" + str(dirs_reason or "unknown")
            _reason = str(dirs_reason or "unknown")
            ghost_sessions_source = "unobserved:" + (
                _reason if _reason.startswith("project-") else "project-" + _reason
            )
        worktrees_api = []
        worktree_source = "git"
        idle_source = "file-mtime" if session_source == "dsh" else "unknown"
    elif project:
        sessions, session_source = fetch_sessions(project, opencode_bin)
        worktrees_api, worktree_source = fetch_worktrees_api(project, opencode_bin)
        idle_source = "table" if session_source in ("db", "api", "cli") else "unknown"
        attribution = "ok" if session_source in ("db", "api", "cli") else "degraded:" + str(session_source)
    else:
        sessions, session_source = [], "skipped:projectID-unresolved"
        worktrees_api, worktree_source = [], "skipped:projectID-unresolved"
        idle_source = "unknown"
        attribution = "degraded:skipped:projectID-unresolved"
    git_worktrees = fetch_git_worktrees(master_dir)
    feature_branches = fetch_feature_branches(master_dir)
    # 只读增量面（task 1.x / 3.x）：目标机 bare 仓分支、stash 清单
    target_side = fetch_target_side(master_dir)
    target_branches = target_side["branches"]
    target_branches_source = target_side["source"]
    target_worktrees = target_side["worktrees"]
    target_worktrees_source = target_side["source"]
    target_worktree_summary = target_side["summary"]
    stashes, stashes_source = fetch_stashes(master_dir)

    master_dir_n = normalize(master_dir)
    change_by_name = {c["name"]: c for c in changes}

    # worktree 目录集合（会话归属判定：master / attached / ghost / orphan）
    wt_dirs = {normalize(w.get("directory", "")) for w in git_worktrees if w.get("directory")}
    project_wt_prefix = str(Path(master_dir) / ".agents" / "worktrees")

    # 会话归一化（category: master / attached / ghost / orphan；归属按 D2/D3）
    normalized_sessions = []
    for s in sessions:
        n = _normalize_session(s)
        attr = _attribute_session(
            n["directory"], n.get("host_worktree"), master_dir_n, wt_dirs, project_wt_prefix,
        )
        n.update(attr)
        n.setdefault("session_dir_present", True)
        if not n.get("projectID"):
            n["projectID"] = project
        normalized_sessions.append(n)

    # 幽灵会话面（D4）：活跃 ghost + 投影有目录无的 ghost；未观测 -> null
    ghost_sessions = None
    if ghost_sessions_source.startswith(("observed", "partial")):
        ghost_rows = []
        for s in normalized_sessions:
            if s.get("category") != "ghost" or s.get("parent_id"):
                continue
            ghost_rows.append(_ghost_row(s, s.get("session_dir_present", True)))
        for p in projection_only:
            n = _normalize_session(p)
            attr = _attribute_session(
                n["directory"], n.get("host_worktree"), master_dir_n, wt_dirs, project_wt_prefix,
            )
            n.update(attr)
            n["session_dir_present"] = False
            if n.get("category") == "ghost" and not n.get("parent_id"):
                ghost_rows.append(_ghost_row(n, False))
        ghost_sessions = ghost_rows

    # 会话按目录分组的活跃时间（现场型 last_activity 取源：目录内最大 time_idle，
    # 不可得回退 time_updated；clock 记因供报告口径）
    session_unix_by_dir = {}
    session_clock_by_dir = {}
    for s in normalized_sessions:
        u, clock = _session_clock(s)
        if s["directory"] and u is not None:
            session_unix_by_dir.setdefault(s["directory"], []).append(u)
            session_clock_by_dir.setdefault(s["directory"], set()).add(clock)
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
        clocks = session_clock_by_dir.get(d, set())
        if clocks == {"idle"}:
            session_clock = "idle"
        elif clocks == {"updated"}:
            session_clock = "updated"
        elif clocks:
            session_clock = "mixed"
        else:
            session_clock = None
        site_la = site_last_activity(
            session_unix_by_dir.get(d, []), ref_committerdate(master_dir, ref),
            session_clock,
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
            # 现场型活跃（per-site = max(会话 time_idle, committerdate)；detached 以 sha 充当 ref）
            "last_activity": site_la,
            "stale_days": stale_days_of(site_la["unix"], now) if site_la else None,
        })

    # ---- 关联 ----
    sessions_by_dir = {}
    for s in normalized_sessions:
        if s["directory"]:
            sessions_by_dir.setdefault(s["directory"], []).append(s)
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

    # worktree -> session（按归属工作树聚合；子目录启动的会话也命中）
    sessions_by_worktree = {}
    for s in normalized_sessions:
        wp = s.get("worktree_path")
        if wp:
            sessions_by_worktree.setdefault(wp, []).append(s)
    worktree_to_session = []
    for w in enriched_git_wt:
        d = w["directory"]
        group = sessions_by_worktree.get(d, [])
        if not group:
            continue
        primary = pick_primary_session(group)
        worktree_to_session.append({
            "directory": d,
            "session_id": primary["id"],
            "title": primary["title"],
            "time_idle": primary["time_idle"],
            "session_count": len(group),
        })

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

    # OpenCode 注册表差集（E3 机械判据）：
    #   记录在、git 无 -> orphan_records
    #   git 在、记录无 -> unregistered_worktrees（仅 worktree_source = db 时可信；
    #   API 回退时 /api/worktree 不可得会给空表，差集全量误报，故置 None 存疑）
    git_keys = {norm_key(w["directory"]) for w in enriched_git_wt if w.get("directory")}
    wt_keys = {norm_key(w["directory"]) for w in normalized_wt_api if w.get("directory")}
    orphan_records = [
        {"directory": w["directory"], "strategy": w.get("strategy", "")}
        for w in normalized_wt_api
        if w.get("directory") and norm_key(w["directory"]) not in git_keys
    ]
    unregistered_worktrees = (
        [
            {"directory": w["directory"], "branch": w.get("branch", ""), "head": w.get("head", "")}
            for w in enriched_git_wt
            if w.get("directory") and norm_key(w["directory"]) not in wt_keys
        ]
        if worktree_source == "db" else None
    )

    return {
        "projectID": project,
        "project_id_source": project_source,
        "master_dir": master_dir_n,
        "changes": changes,
        "changes_source": changes_source,
        "changes_registry": changes_registry,
        "sessions": normalized_sessions,
        "session_source": session_source,
        "idle_source": idle_source,
        "worktree_source": worktree_source,
        "source_reasons": dict(_SOURCE_REASONS),
        "data_plane": data_plane.build(
            changes_source=changes_source,
            sessions_source=session_source,
            attribution=attribution,
            target_branches_source=target_branches_source,
            stashes_source=stashes_source,
            worktrees_source=worktree_source,
        ),
        "db_probe": db_probe(opencode_bin),
        "worktrees_api": normalized_wt_api,
        "git_worktrees": enriched_git_wt,
        "feature_branches": enriched_branches,
        "orphan_records": orphan_records,
        "unregistered_worktrees": unregistered_worktrees,
        "target_branches": target_branches,
        "target_branches_source": target_branches_source,
        "target_branch_summary": _target_branch_summary(target_branches),
        "target_worktrees": target_worktrees,
        "target_worktrees_source": target_worktrees_source,
        "target_worktree_summary": target_worktree_summary,
        "stashes": stashes,
        "stashes_source": stashes_source,
        "archived_sessions": archived_sessions,
        "archived_sessions_source": archived_sessions_source,
        "ghost_sessions": ghost_sessions,
        "ghost_sessions_source": ghost_sessions_source,
        "correlations": correlations,
    }


# ---------- 范围过滤（change scope-aind-shard-inventory-output；契约权威见
# references/inventory-contract.md「范围过滤与分片输出」节。闭集成员增删 [必须] 同轮改契约） ----------

FILTER_TYPES: dict[str, dict] = {
    "changes": {"anchor": "name", "activity": "changes_registry.join"},
    "changes_registry": {"anchor": "name", "activity": "last_activity.unix"},
    "sessions": {"anchor": "id", "activity": "time_idle.ms"},
    "ghost_sessions": {"anchor": "id", "activity": "time_idle.ms"},
    "archived_sessions": {"anchor": "id", "activity": "mtime_unix"},
    "git_worktrees": {"anchor": "directory", "activity": "last_activity.unix"},
    "feature_branches": {"anchor": "name", "activity": "committerdate_unix.str"},
    "target_branches": {"anchor": "name", "activity": "last_activity.unix"},
    "target_worktrees": {"anchor": "path", "activity": None},
    "worktrees_api": {"anchor": "directory", "activity": None},
    "orphan_records": {"anchor": "directory", "activity": None},
    "unregistered_worktrees": {"anchor": "directory", "activity": None},
    "stashes": {"anchor": "ref", "activity": None},
    "target_branch_summary": {"anchor": None, "activity": None},
    "db_probe": {"anchor": None, "activity": None},
}
# 闭集顺序即 faces 输出顺序（与契约表一致）
FILTER_FACE_TYPES = tuple(FILTER_TYPES)


class FilterArgError(ValueError):
    """范围过滤参数错误（main() 转 rc=2；[禁止] 静默忽略）。"""


def build_filter_spec(only: str | None, items: list[str] | None, since: str | None) -> dict | None:
    """解析并校验范围过滤参数；无过滤参数返回 None。错误一律 FilterArgError。"""
    only_list = [t.strip() for t in (only or "").split(",") if t.strip()]
    unknown = [t for t in only_list if t not in FILTER_TYPES]
    if unknown:
        raise FilterArgError(f"未知对象类型：{','.join(unknown)}（闭集见 inventory-contract.md「范围过滤」节）")

    item_list: list[dict] = []
    for raw in items or []:
        token = (raw or "").strip()
        if not token:
            continue
        if ":" not in token:
            raise FilterArgError(f"--item 形态非法：{raw}（期望 <type>:<id>，以最左 ':' 切分）")
        ftype, fid = token.split(":", 1)
        ftype, fid = ftype.strip(), fid.strip()
        if ftype not in FILTER_TYPES:
            raise FilterArgError(f"未知对象类型：{ftype}（闭集见 inventory-contract.md「范围过滤」节）")
        if not fid:
            raise FilterArgError(f"--item 缺 id：{raw}")
        if FILTER_TYPES[ftype]["anchor"] is None:
            raise FilterArgError(f"{ftype} 无对象锚点，不支持 --item 点名")
        item_list.append({"type": ftype, "id": fid})

    if item_list:
        overlap = {i["type"] for i in item_list} & set(only_list)
        if overlap:
            raise FilterArgError(f"同一 type 下 --only 与 --item 互斥：{','.join(sorted(overlap))}")

    since_n = None
    if since not in (None, ""):
        raw_since = str(since).strip()
        if not raw_since.isdigit() or int(raw_since) <= 0:
            raise FilterArgError(f"--since 须正整数：{since}")
        since_n = int(raw_since)

    if not only_list and not item_list and since_n is None:
        return None
    return {"only": only_list, "item": item_list, "since": since_n}


def _filter_anchor(obj, field: str):
    """取对象锚点值（字符串化便于点名比较）。"""
    if not isinstance(obj, dict):
        return None
    val = obj.get(field)
    return None if val is None else str(val)


def _seconds_or_ms(value) -> int | None:
    """活跃时间统一到秒（复用既有 `_epoch_seconds` 口径：会话时间值为毫秒，>= 1e11 折算）。"""
    secs = _epoch_seconds(value)
    return None if secs is None else int(secs)


def _activity_unix(inv: dict, face: str, obj) -> int | None:
    """按契约锚点映射表取对象活跃时间（秒）；不可得 -> None（[禁止] 排除，保守保留）。"""
    if not isinstance(obj, dict):
        return None
    kind = FILTER_TYPES[face]["activity"]
    if not kind:
        return None
    if kind == "changes_registry.join":
        name = obj.get("name")
        for row in inv.get("changes_registry") or []:
            if isinstance(row, dict) and row.get("name") == name:
                la = row.get("last_activity")
                if isinstance(la, dict):
                    return _seconds_or_ms(la.get("unix"))
        return None
    if kind == "time_idle.ms":
        return _seconds_or_ms(obj.get("time_idle"))
    if kind == "mtime_unix":
        return _seconds_or_ms(obj.get("mtime_unix"))
    if kind == "committerdate_unix.str":
        return _seconds_or_ms(obj.get("committerdate_unix"))
    if kind == "last_activity.unix":
        la = obj.get("last_activity")
        return _seconds_or_ms(la.get("unix")) if isinstance(la, dict) else None
    return None


# 对象面被省略时一并移除的连带 source 键
FACE_SOURCE_KEYS = {
    "target_branches": "target_branches_source",
    "target_worktrees": "target_worktrees_source",
    "stashes": "stashes_source",
    "archived_sessions": "archived_sessions_source",
    "ghost_sessions": "ghost_sessions_source",
}

# 投影面 -> (成员面, 重算函数)：随成员面走，成员面不在输出中即一并省略
_SUMMARY_FACES = {
    "target_branch_summary": ("target_branches", _target_branch_summary),
    "target_worktree_summary": ("target_worktrees", _target_worktree_summary),
}


def _face_members(out: dict, face: str, anchor: str) -> set[str] | None:
    """取已投影面的锚点集合；面不存在（已省略）返回 None（即该端点不可复核）。"""
    if face not in out:
        return None
    rows = out[face]
    if not isinstance(rows, list):
        return None
    vals = {_filter_anchor(obj, anchor) for obj in rows}
    return {v for v in vals if v is not None}


def _shrink_face_rows(rows, kept_sets: dict[str, set[str] | None], fields: dict[str, str]):
    """按端点集合收缩关联行。

    - 端点面在范围内（有成员集）时，值须命中（未命中即丢行）；
    - 端点面被省略（None）表示该端点不在收窄视角内，忽略该端点；
    - 一行若**全部端点都不在范围内**（整行落在视角外）则丢弃。
    """
    if not isinstance(rows, list):
        return rows
    kept = []
    for row in rows:
        ok = True
        in_scope = 0
        for field, face in fields.items():
            val = _filter_anchor(row, field)
            members = kept_sets.get(face)
            if members is None:
                continue
            in_scope += 1
            if val is not None and val not in members:
                ok = False
                break
        if ok and in_scope:
            kept.append(row)
    return kept


def _shrink_correlations(inv: dict, out: dict) -> None:
    """关联面随端点类型收缩；孤儿区按端点成员集重算（[禁止] 保留已排除对象的关联）。"""
    corr = out.get("correlations")
    if not isinstance(corr, dict):
        return
    kept = {
        "changes": _face_members(out, "changes", "name"),
        "feature_branches": _face_members(out, "feature_branches", "name"),
        "git_worktrees": _face_members(out, "git_worktrees", "directory"),
        "sessions": _face_members(out, "sessions", "id"),
    }
    corr["change_to_branch"] = _shrink_face_rows(
        corr.get("change_to_branch"), kept, {"change": "changes", "branch": "feature_branches"})
    corr["branch_to_worktree"] = _shrink_face_rows(
        corr.get("branch_to_worktree"), kept, {"branch": "feature_branches", "directory": "git_worktrees"})
    corr["worktree_to_session"] = _shrink_face_rows(
        corr.get("worktree_to_session"), kept, {"directory": "git_worktrees", "session_id": "sessions"})

    orphans = corr.get("orphans")
    if isinstance(orphans, dict):
        for key, face in (("branches", "feature_branches"), ("worktrees", "git_worktrees"),
                          ("sessions", "sessions")):
            rows = orphans.get(key)
            members = kept.get(face)
            if not isinstance(rows, list):
                continue
            orphans[key] = [r for r in rows if str(r) in members] if members is not None else []


def apply_filter(inv: dict, spec: dict) -> tuple[dict, dict, list[str]]:
    """收集后、输出前投影。返回 (投影结果, faces 计数, 未命中的 --item 标识)。"""
    out = dict(inv)
    faces: dict[str, dict] = {}
    missing: list[str] = []
    only_types = list(spec["only"])
    items_by_type: dict[str, list[str]] = {}
    for it in spec["item"]:
        items_by_type.setdefault(it["type"], []).append(it["id"])
    selected = set(only_types) | set(items_by_type)
    narrowed = bool(selected)
    cutoff = int(time.time()) - spec["since"] * 86400 if spec["since"] is not None else None

    for face in FILTER_FACE_TYPES:
        src = inv.get(face, None)

        # 诊断面（db_probe）：过滤不触及（诊断元数据随行，供表名 / 字段漂移追断点）
        if face == "db_probe":
            faces[face] = {"kept": 0, "excluded": 0, "kept_unverifiable": 0}
            continue

        # 投影面（summary）：随其成员面走
        if face in _SUMMARY_FACES:
            member, fn = _SUMMARY_FACES[face]
            if member in out:
                out[face] = fn(out[member])
                faces[face] = {"kept": 0, "excluded": 0, "kept_unverifiable": 0}
            else:
                out.pop(face, None)
                faces[face] = {"kept": 0, "excluded": 0, "kept_unverifiable": 0}
            continue

        if narrowed and face not in selected:
            # 未入范围：省略输出（[禁止] 以空集冒充全量事实），排除量入 faces
            if isinstance(src, list):
                faces[face] = {"kept": 0, "excluded": len(src), "kept_unverifiable": 0}
            else:
                faces[face] = {"kept": 0, "excluded": 0, "kept_unverifiable": 0}
            out.pop(face, None)
            if face in FACE_SOURCE_KEYS:
                out.pop(FACE_SOURCE_KEYS[face], None)
            continue

        if not isinstance(src, list):
            # 不可得（null）保持原值（[禁止] 记空集）
            faces[face] = {"kept": 0, "excluded": 0, "kept_unverifiable": 0}
            continue

        anchor = FILTER_TYPES[face]["anchor"]
        keep = list(src)
        if face in items_by_type:
            wanted = items_by_type[face]
            kept_rows, matched = [], set()
            for obj in keep:
                av = _filter_anchor(obj, anchor)
                if av is not None and av in wanted:
                    kept_rows.append(obj)
                    matched.add(av)
            missing.extend(f"{face}:{i}" for i in wanted if i not in matched)
            keep = kept_rows

        kept_unverifiable = 0
        if cutoff is not None:
            rows = []
            for obj in keep:
                active = _activity_unix(inv, face, obj)
                if active is None:
                    rows.append(obj)          # 不可得存疑：保守保留
                    kept_unverifiable += 1
                elif active >= cutoff:
                    rows.append(obj)
            keep = rows

        out[face] = keep
        faces[face] = {"kept": len(keep), "excluded": len(src) - len(keep),
                       "kept_unverifiable": kept_unverifiable}

    if narrowed or cutoff is not None:
        _shrink_correlations(inv, out)
    return out, faces, missing


def sanitize_anchor(anchor) -> str:
    """锚点 -> 落盘文件名片段（路径净化：目录 / 分支 / sha 均可落盘，[禁止] 路径穿越）。

    净化形态变化时追加原值 sha1 前 8 位，保证不同锚点不撞同一文件名；
    过长截断同理。读侧（read_inventory_slice.py）用同一函数复算定位。
    """
    raw = str(anchor)
    base = re.sub(r"[^A-Za-z0-9._-]", "_", raw).strip("._-") or "unnamed"
    changed = base != raw
    if len(base) > 180:
        base = base[:180]
        changed = True
    return f"{base}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:8]}" if changed else base


def _face_counts(inv: dict) -> dict:
    """无 filter 面时按当前对象面算 kept 计数（摘要用，口径与 filter.faces 同形）。"""
    if isinstance(inv.get("filter"), dict) and isinstance(inv["filter"].get("faces"), dict):
        return inv["filter"]["faces"]
    counts = {}
    for face in FILTER_FACE_TYPES:
        rows = inv.get(face)
        counts[face] = {"kept": len(rows) if isinstance(rows, list) else 0,
                        "excluded": 0, "kept_unverifiable": 0}
    return counts


def write_shards(inv: dict, out_dir: str) -> dict:
    """分片落盘：索引 + 逐对象文件；返回 stdout 摘要（[禁止] 明细进 stdout）。"""
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    (root / "inventory.json").write_text(
        json.dumps(inv, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    object_count = 0
    for face in FILTER_FACE_TYPES:
        anchor = FILTER_TYPES[face]["anchor"]
        rows = inv.get(face)
        if anchor is None or not isinstance(rows, list):
            continue
        target = root / "objects" / face
        target.mkdir(parents=True, exist_ok=True)
        for obj in rows:
            key = _filter_anchor(obj, anchor)
            if key is None:
                continue
            (target / (sanitize_anchor(key) + ".json")).write_text(
                json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            object_count += 1
    summary = {
        "output_dir": str(root),
        "object_count": object_count,
        "faces": _face_counts(inv),
    }
    if isinstance(inv.get("filter"), dict):
        summary["filter"] = inv["filter"]
    return summary


def _count_face(inv, face):
    val = inv.get(face)
    if val is None:
        return None
    if isinstance(val, list):
        return {"total": len(val)}
    return {"total": None}


def build_inventory_summary(inv, detail_path=None, top_n=10):
    """盘点摘要信封（D1）：有界计数 + top-N，明细只在 `--full` / `--out`。"""
    sessions = inv.get("sessions") or []
    by_cat = {}
    for s in sessions:
        key = s.get("category") or "unknown"
        by_cat[key] = by_cat.get(key, 0) + 1
    counts = {
        "changes": _count_face(inv, "changes"),
        "changes_registry": _count_face(inv, "changes_registry"),
        "sessions": {"total": len(sessions), "by_category": by_cat},
        "ghost_sessions": _count_face(inv, "ghost_sessions"),
        "archived_sessions": _count_face(inv, "archived_sessions"),
        "git_worktrees": _count_face(inv, "git_worktrees"),
        "feature_branches": _count_face(inv, "feature_branches"),
        "target_branches": {
            "total": None if inv.get("target_branches") is None else len(inv["target_branches"]),
            "summary": inv.get("target_branch_summary"),
            "source": inv.get("target_branches_source"),
        },
        "target_worktrees": {
            "total": None if inv.get("target_worktrees") is None else len(inv["target_worktrees"]),
            "summary": inv.get("target_worktree_summary"),
            "source": inv.get("target_worktrees_source"),
        },
        "stashes": _count_face(inv, "stashes"),
        "unregistered_worktrees": _count_face(inv, "unregistered_worktrees"),
    }
    top = []
    if top_n and sessions:
        ordered = sorted(sessions, key=lambda s: s.get("time_idle") or 0, reverse=True)[:top_n]
        top = [{"id": s.get("id"), "title": s.get("title"), "directory": s.get("directory"),
                "category": s.get("category"), "time_idle": s.get("time_idle")} for s in ordered]
    summary = {
        "schema": "inventory-summary/v1",
        "engine": "worktree_inventory",
        "as_of": _iso_from_unix(time.time()),
        "root": inv.get("master_dir"),
        "counts": counts,
    }
    if detail_path:
        summary["detail_path"] = str(detail_path)
    if top:
        summary["top"] = top
    return summary


def _atomic_write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description="项目治理共享盘点模块")
    ap.add_argument("--project", required=True, help="当前应用 projectID（完整 id；仅为回退，优先按 master-dir 的 canonical 解析）")
    ap.add_argument("--master-dir", required=True, help="执行入口 worktree 目录（当前会话，须 master 分支）")
    ap.add_argument("--opencode", default="opencode", help="opencode 可执行文件路径")
    ap.add_argument("--json", action="store_true", help="全量兼容别名（等同 --full；不带 --out / --output-dir）")
    ap.add_argument("--full", action="store_true", help="输出全量 JSON（默认输出摘要）")
    ap.add_argument("--out", default=None, help="全量 JSON 落盘；stdout 仍输出摘要 + detail_path")
    ap.add_argument("--top", type=int, default=10, help="摘要 top-N（缺省 10；0 = 省略 top）")
    ap.add_argument("--only", default=None, help="对象类型清单（逗号分隔；闭集见 inventory-contract.md「范围过滤」节）")
    ap.add_argument("--item", action="append", default=None, help="点名对象 <type>:<id>（可重复；最左 ':' 切分）")
    ap.add_argument("--since", default=None, help="只保留近 N 天有活跃的对象（正整数）")
    ap.add_argument("--output-dir", default=None, help="分片输出目录（索引 + 逐对象文件；缺省为全量 stdout）")
    a = ap.parse_args()
    if a.top < 0:
        print("worktree_inventory：--top 必须 >= 0", file=sys.stderr)
        return 2
    if a.out and a.output_dir:
        print("worktree_inventory：--out 与 --output-dir 互斥", file=sys.stderr)
        return 2

    try:
        spec = build_filter_spec(a.only, a.item, a.since)
    except FilterArgError as exc:
        print(f"worktree_inventory：{exc}", file=sys.stderr)
        return 2

    # projectID 解析：以 master-dir 的 canonical 为准（[禁止] 用路径前缀）；
    # 解析失败回退完整 id 入参；再失败则跳过 OpenCode 侧对象并记 project_id_source。
    _reset_db_log()
    _reset_source_reasons()
    if dsh_source.detect_host(a.master_dir) == "dsh":
        # DSH 装配面：项目锚点由 dsh 源解析；不发起 opencode 查询
        project, source = "", "dsh"
    else:
        resolved, source = resolve_project_id(a.master_dir, a.opencode)
        if resolved:
            project = resolved
        elif is_full_project_id(a.project):
            project, source = a.project, "arg"
        else:
            project = ""

    inv = build_inventory(project, a.master_dir, a.opencode, project_source=source)
    if spec:
        inv, faces, missing = apply_filter(inv, spec)
        if missing:
            print("worktree_inventory：--item 未命中：" + "、".join(missing), file=sys.stderr)
            return 2
        filter_face: dict = {"faces": faces}
        if spec["only"]:
            filter_face["only"] = list(spec["only"])
        if spec["item"]:
            filter_face["item"] = [f'{i["type"]}:{i["id"]}' for i in spec["item"]]
        if spec["since"] is not None:
            filter_face["since"] = spec["since"]
        inv["filter"] = filter_face
    if a.out:
        target = Path(a.out)
        _atomic_write_json(target, inv)
        print(json.dumps(build_inventory_summary(inv, detail_path=target, top_n=a.top),
                         ensure_ascii=False, indent=2))
        return 0
    if a.output_dir:
        summary = write_shards(inv, a.output_dir)
        if a.json:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            print(f"索引落盘：{summary['output_dir']}（对象 {summary['object_count']} 件；"
                  f"按对象读用 read_inventory_slice.py）")
        return 0
    if a.full or a.json:
        print(json.dumps(inv, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(build_inventory_summary(inv, top_n=a.top), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
