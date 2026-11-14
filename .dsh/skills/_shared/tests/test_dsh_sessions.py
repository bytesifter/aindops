#!/usr/bin/env python3
"""dsh_sessions 单元测试：投影 / 目录兜底 / 双形态 / 归档继承 / 闲置口径。"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dsh_sessions  # noqa: E402
import dsh_source  # noqa: E402


def _setup(tmp_path, cwd=r"D:\code\andops"):
    home = tmp_path / "dsh"
    proj = home / "sessions" / dsh_source.mangled_name(cwd)
    proj.mkdir(parents=True)
    cache = home / "storages" / "session_projcache" / "sessions"
    cache.mkdir(parents=True)
    return home, proj, cache


def _add(proj, name, version="v4"):
    d = proj / name
    d.mkdir()
    f = d / f"session.{version}.jsonl.zstd"
    f.write_bytes(b"")
    return d, f


def _proj(cache, sid, cwd, title="t"):
    (cache / f"{sid}.json").write_text(json.dumps({
        "record": {"identity": {"cwd": cwd}, "rows": {"title": {"val": title}}}
    }), encoding="utf-8")


def test_build_sessions_dual_form_parent_and_cache_miss(tmp_path, monkeypatch):
    home, proj, cache = _setup(tmp_path)
    top = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    sub = "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"
    _add(proj, f"session-{top}")
    _add(proj, sub)
    _proj(cache, top, r"D:\code\andops", "top")
    frames = {
        proj / f"session-{top}" / "session.v4.jsonl.zstd": {"createdAt": 1, "cwd": r"D:\code\andops"},
        proj / sub / "session.v4.jsonl.zstd": {"createdAt": 2, "cwd": r"D:\code\andops",
                                                "parentSession": f"session-{top}",
                                                "origin": "subagent", "delegationDepth": 1},
    }
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(proj, home=home)
    by = {s["id"]: s for s in sessions}
    assert set(by) == {top, sub}
    assert by[top]["title"] == "top"
    assert by[sub]["parent_id"] == top
    assert by[sub]["title"] == ""  # 投影缺失 -> cache-miss
    assert reasons.get("projection") == "cache-miss"
    assert by[top]["source"] == "projcache"
    assert by[sub]["source"] == "dir-scan"
    assert by[top]["idle_source"] == "file-mtime"
    assert by[sub]["idle_source"] == "file-mtime"
    assert by[top]["archived"] is None  # workspace 缺失 -> unknown
    assert by[sub]["archived"] is None
    assert reasons.get("source") == "dsh-dir-scan+dsh-projcache"
    assert by[top]["time_idle"] == int((proj / f"session-{top}" / "session.v4.jsonl.zstd").stat().st_mtime * 1000)


def test_archive_inheritance_and_filter(tmp_path, monkeypatch):
    home, proj, cache = _setup(tmp_path)
    top = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    sub = "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"
    _add(proj, f"session-{top}")
    _add(proj, sub)
    (home / "storages" / "workspace.json").write_text(json.dumps({
        "global": {"archivedSessionIds": [f"session-{top}"]}
    }), encoding="utf-8")
    frames = {
        proj / f"session-{top}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"},
        proj / sub / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops",
                                                     "parentSession": f"session-{top}"},
    }
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, _ = dsh_sessions.build_sessions(proj, home=home)
    assert sessions == []  # 父归档 -> 子随父一起排除


def test_archive_parent_unknown_keeps_session(tmp_path, monkeypatch):
    home, proj, cache = _setup(tmp_path)
    sub = "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"
    _add(proj, sub)
    (home / "storages" / "workspace.json").write_text('{"global":{"archivedSessionIds":[]}}', encoding="utf-8")
    frames = {proj / sub / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(proj, home=home)
    assert len(sessions) == 1
    assert reasons.get("subagent-archive") == "parent-unknown"

def test_format_unknown_version_recorded(tmp_path, monkeypatch):
    home, proj, cache = _setup(tmp_path)
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    _add(proj, f"session-{sid}", version="v5")
    frames = {proj / f"session-{sid}" / "session.v5.jsonl.zstd": {"cwd": r"D:\code\andops"}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(proj, home=home)
    assert len(sessions) == 1
    assert "format-unknown" in reasons.get("format", "")
