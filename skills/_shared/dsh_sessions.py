#!/usr/bin/env python3
"""dsh_sessions —— DSH 会话投影、目录兜底与归档态（只读）

契约输出与 `worktree_inventory._normalize_session` 对齐：
  {id, title, projectID, time_idle, time_updated, time_created, directory, parent_id}

双形态（D9）：
  - top-level `session-<id>/` + 投影 `session-<id>.json`
  - subagent 裸 `<id>/` + 投影 `<id>.json`；首帧 `parentSession` / `origin`
归档态：top-level 读 workspace.json `global.archivedSessionIds`；subagent 继承父
会话归档态，父不可解析记 unknown（`archived=None`），不默认判活/判死。

双出口（单次扫描，见 change closeout-residue-surface 的 design D3）：
  - `build_sessions`        活跃面（已归档 top-level 排除，语义与旧版逐字段一致）
  - `build_archived_sessions` 归档面（`archivedSessionIds ∩ 目录存在`，供治理报告
    「已归档会话（可删候选）」小节；候选 ≠ 授权）

会话归属（change fix-governance-dataplane-failopen §D2）：入参可为
`{会话目录: worktree 路径}` 映射（宿主为每个 cwd 各建一目录），逐会话
`directory` 以**所属目录**为准（首帧 / 投影 cwd 只作校验，不符记 `cwd=mismatch`）。
归属不可判时 `reasons["attribution"]` 记 `partial:<n>` / `degraded:<reason>`，
[禁止] 把该会话读作「无会话」（design §D3）。
"""

import json
import os
from pathlib import Path

import dsh_source

ARCHIVED_MARKS = ("archived", "dir_path", "size_bytes", "mtime_unix", "idle_days")


def _norm_id(value):
    return dsh_source.session_id(value) if value else None


def _project_pairs(project_dirs):
    """归一入参：str / Path / list / dict(目录→worktree) -> ([(Path, worktree)], 归属状态)。"""
    if isinstance(project_dirs, dict):
        pairs = [(Path(p), dsh_source.normalize(w) if w else "") for p, w in project_dirs.items()]
        unknown = sum(1 for _p, w in pairs if not w)
        return pairs, (f"partial:{unknown}" if unknown else "ok")
    if isinstance(project_dirs, (list, tuple, set)):
        return [(Path(p), "") for p in project_dirs], "degraded:dir-list-without-worktree"
    return [(Path(project_dirs), "")], "degraded:single-dir"


def read_projections(home=None):
    """返回 {canonical id: projection dict}（投影缺失的 id 不在表内）。"""
    cache = dsh_source.dsh_home(home) / "storages" / "session_projcache" / "sessions"
    out = {}
    if not cache.is_dir():
        return out
    for p in sorted(cache.glob("*.json")):
        sid = _norm_id(p.stem)
        if not sid:
            continue
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        ident = rec.get("record", {}).get("identity", {}) or {}
        rows = rec.get("record", {}).get("rows", {}) or {}
        title = (rows.get("title", {}) or {}).get("val") or ""
        out[sid] = {"cwd": ident.get("cwd"), "title": title, "stats": rows.get("sessionStats", {})}
    return out


def workspace_archive_ids(home=None):
    """workspace.json 的归档 id 集合（归一）；文件缺失 / 坏结构 -> 空集 + None 状态。"""
    p = dsh_source.dsh_home(home) / "storages" / "workspace.json"
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    ids = ((data.get("global") or {}).get("archivedSessionIds") or [])
    return {x for x in (_norm_id(str(i)) for i in ids) if x}


def _projection_cwd(projection):
    return dsh_source.normalize((projection or {}).get("cwd") or "")


def _dir_size(path):
    """目录递归字节数（只读；跳过不可读项）。"""
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                continue
    return total


def scan(project_dirs, home=None):
    """单次扫描（双出口唯一 I/O）：返回 (active, archived, reasons)。

    `project_dirs` 可为单目录（旧调用，归属记 `degraded:single-dir`）或
    `{目录: worktree}` 映射（由 `dsh_source.project_session_dirs` 产出）。
    `reasons["attribution"]` 三态：`ok` / `partial:<n>` / `degraded:<reason>`。
    """
    reasons = {}
    used_sources = set()
    archive = workspace_archive_ids(home)
    if archive is None:
        reasons["archive"] = "workspace-missing"
    projections = read_projections(home)
    pairs, attribution = _project_pairs(project_dirs)
    reasons["attribution"] = attribution
    active, archived = [], []
    for pdir, worktree in pairs:
        if not pdir.is_dir():
            continue
        for d in dsh_source.session_dirs(pdir):
            sid = d["id"]
            frame = dsh_source.read_first_frame(d["session_file"]) or {}
            if not frame:
                reasons.setdefault("frames", "zstd-unavailable")
            proj = projections.get(sid)
            if proj is not None:
                used_sources.add("dsh-projcache")
            else:
                used_sources.add("dsh-dir-scan")
            cwd = frame.get("cwd") or _projection_cwd(proj)
            if not cwd:
                reasons.setdefault("cwd", "missing")
            # 归属以会话目录为准（dir 权威）；cwd 只作校验，不符记因
            directory = worktree or dsh_source.normalize(cwd)
            if worktree and cwd and dsh_source.norm_key(cwd) != dsh_source.norm_key(worktree):
                reasons.setdefault("cwd", "mismatch")
            parent = _norm_id(frame.get("parentSession"))
            if d["version"] != dsh_source.SUPPORTED_VERSION:
                reasons.setdefault("format", f"format-unknown:{d['version']}")
            title = (proj or {}).get("title") or ""
            mtime_ms = int(d["mtime"] * 1000)
            archived_state = None
            if d.get("subagent"):
                if parent and archive is not None:
                    archived_state = parent in archive
                if archived_state is None:
                    reasons.setdefault("subagent-archive", "parent-unknown")
            else:
                if archive is not None:
                    archived_state = sid in archive
            item = {
                "id": sid,
                "title": title,
                "projectID": "",
                "time_idle": mtime_ms,
                "time_updated": mtime_ms,
                "time_created": frame.get("createdAt"),
                "directory": dsh_source.normalize(directory),
                "parent_id": parent,
                "archived": archived_state,
                "source": "projcache" if proj is not None else "dir-scan",
                "idle_source": "file-mtime",
            }
            if proj is None:
                reasons.setdefault("projection", "cache-miss")
            if archived_state is True:
                if not d.get("subagent"):
                    archived.append({
                        "id": sid,
                        "title": title,
                        "directory": item["directory"],
                        "dir_path": dsh_source.normalize(d["path"]),
                        "size_bytes": _dir_size(d["path"]),
                        "mtime_unix": d["mtime"],
                        "idle_days": round((int(__import__("time").time()) - int(d["mtime"])) / 86400.0, 2),
                        "archived": True,
                        "source": item["source"],
                        "idle_source": "file-mtime",
                    })
                continue
            active.append(item)
    # DSH 源名记因（设计 D6：`source_reasons.sessions` 记源名，成功也记）
    reasons["source"] = "+".join(sorted(used_sources or {"dsh-dir-scan"}))
    return active, archived, reasons


def build_sessions(project_dirs, home=None):
    """读取项目会话清单。

    返回 (sessions, source_reasons)：
      - sessions: 契约形状列表（已排除已归档 top-level；subagent 按父继承）
      - source_reasons: 逐项记因（`dir-scan` / `cache-miss` / `parent-unknown` /
        `format-unknown` / `zstd-unavailable` / `attribution`），无则空 dict。
    """
    active, _archived, reasons = scan(project_dirs, home)
    return active, reasons


def build_archived_sessions(project_dirs, home=None):
    """已归档会话候选面（`archivedSessionIds ∩ 目录存在`）。

    返回 (archived_sessions, source_reasons)；与 `build_sessions` 同一次扫描口径
    （各自调用会各扫一遍，调用方应择一或共享 `scan` 结果）。
    `idle_days` 按会话文件 mtime 现算；候选 ≠ 授权（删除仍按 discard 标准）。
    """
    _active, archived, reasons = scan(project_dirs, home)
    return archived, reasons
