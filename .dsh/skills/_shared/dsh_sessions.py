#!/usr/bin/env python3
"""dsh_sessions —— DSH 会话投影、目录兜底与归档态（只读）

契约输出与 `worktree_inventory._normalize_session` 对齐：
  {id, title, projectID, time_idle, time_updated, time_created, directory, parent_id}

双形态（D9）：
  - top-level `session-<id>/` + 投影 `session-<id>.json`
  - subagent 裸 `<id>/` + 投影 `<id>.json`；首帧 `parentSession` / `origin`
归档态：top-level 读 workspace.json `global.archivedSessionIds`；subagent 继承父
会话归档态，父不可解析记 unknown（`archived=None`），不默认判活/判死。
"""

import json
import os
from pathlib import Path

import dsh_source


def _norm_id(value):
    return dsh_source.session_id(value) if value else None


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


def build_sessions(project_dir, home=None):
    """读取项目会话清单。

    返回 (sessions, source_reasons)：
      - sessions: 契约形状列表（已排除已归档 top-level；subagent 按父继承）
      - source_reasons: 逐项记因（`dir-scan` / `cache-miss` / `parent-unknown` /
        `format-unknown` / `zstd-unavailable`），无则空 dict。
    """
    reasons = {}
    used_sources = set()
    archive = workspace_archive_ids(home)
    if archive is None:
        reasons["archive"] = "workspace-missing"
    projections = read_projections(home)
    pdir = Path(project_dir)
    pkey = dsh_source.norm_key(project_dir)
    dirs = dsh_source.session_dirs(pdir)
    sessions = []
    by_id = {}
    for d in dirs:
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
        parent = _norm_id(frame.get("parentSession"))
        if d["version"] != dsh_source.SUPPORTED_VERSION:
            reasons.setdefault("format", f"format-unknown:{d['version']}")
        title = (proj or {}).get("title") or ""
        mtime_ms = int(d["mtime"] * 1000)
        archived = None
        if d.get("subagent"):
            if parent and archive is not None:
                archived = parent in archive
            if archived is None:
                reasons.setdefault("subagent-archive", "parent-unknown")
        else:
            if archive is not None:
                archived = sid in archive
        if archived is True:
            continue  # 已归档会话不进入「活跃」清单；subagent 随父
        item = {
            "id": sid,
            "title": title,
            "projectID": "",
            "time_idle": mtime_ms,
            "time_updated": mtime_ms,
            "time_created": frame.get("createdAt"),
            "directory": dsh_source.normalize(cwd),
            "parent_id": parent,
            "archived": archived,
            "source": "projcache" if proj is not None else "dir-scan",
            "idle_source": "file-mtime",
        }
        if proj is None:
            reasons.setdefault("projection", "cache-miss")
        by_id[sid] = item
        sessions.append(item)
    # DSH 源名记因（设计 D6：`source_reasons.sessions` 记源名，成功也记）
    reasons["source"] = "+".join(sorted(used_sources or {"dsh-dir-scan"}))
    return sessions, reasons
