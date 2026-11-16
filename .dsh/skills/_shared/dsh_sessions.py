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
"""

import json
import os
from pathlib import Path

import dsh_source

ARCHIVED_MARKS = ("archived", "dir_path", "size_bytes", "mtime_unix", "idle_days")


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


def scan(project_dir, home=None):
    """单次扫描（双出口唯一 I/O）：返回 (active, archived, reasons)。

    active 与旧 `build_sessions` 的返回逐字段一致（已归档 top-level 不在内）；
    archived 只收 `archived is True` 且目录存在的 top-level 会话。
    """
    reasons = {}
    used_sources = set()
    archive = workspace_archive_ids(home)
    if archive is None:
        reasons["archive"] = "workspace-missing"
    projections = read_projections(home)
    pdir = Path(project_dir)
    dirs = dsh_source.session_dirs(pdir)
    active, archived = [], []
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
            "directory": dsh_source.normalize(cwd),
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


def build_sessions(project_dir, home=None):
    """读取项目会话清单。

    返回 (sessions, source_reasons)：
      - sessions: 契约形状列表（已排除已归档 top-level；subagent 按父继承）
      - source_reasons: 逐项记因（`dir-scan` / `cache-miss` / `parent-unknown` /
        `format-unknown` / `zstd-unavailable`），无则空 dict。
    """
    active, _archived, reasons = scan(project_dir, home)
    return active, reasons


def build_archived_sessions(project_dir, home=None):
    """已归档会话候选面（`archivedSessionIds ∩ 目录存在`）。

    返回 (archived_sessions, source_reasons)；与 `build_sessions` 同一次扫描口径
    （各自调用会各扫一遍，调用方应择一或共享 `_scan` 结果）。
    `idle_days` 按会话文件 mtime 现算；候选 ≠ 授权（删除仍按 discard 标准）。
    """
    _active, archived, reasons = scan(project_dir, home)
    return archived, reasons
