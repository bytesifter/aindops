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


def test_archived_sessions_candidate_requires_existing_dir(tmp_path, monkeypatch):
    """归档候选面 = archivedSessionIds ∩ 目录存在；与 sessions 无交集。"""
    home, proj, cache = _setup(tmp_path)
    top = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    gone = "11111111-1111-1111-1111-111111111111"
    live = "22222222-2222-2222-2222-222222222222"
    _add(proj, f"session-{top}")
    _add(proj, f"session-{live}")
    _proj(cache, top, r"D:\code\andops", "archived-title")
    (home / "storages" / "workspace.json").write_text(json.dumps({
        "global": {"archivedSessionIds": [f"session-{top}", f"session-{gone}"]}
    }), encoding="utf-8")
    frames = {
        proj / f"session-{top}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"},
        proj / f"session-{live}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"},
    }
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    archived, _ = dsh_sessions.build_archived_sessions(proj, home=home)
    assert [row["id"] for row in archived] == [top]         # 归档且目录存在才入选
    assert archived[0]["title"] == "archived-title"
    assert archived[0]["archived"] is True
    assert isinstance(archived[0]["size_bytes"], int)
    assert isinstance(archived[0]["idle_days"], float)
    sessions, _ = dsh_sessions.build_sessions(proj, home=home)
    assert {row["id"] for row in archived} & {row["id"] for row in sessions} == set()

def test_scan_attributes_by_owning_dir_not_startup_cwd(tmp_path, monkeypatch):
    """归属以宿主会话目录为准：首帧 cwd=master 的工作树会话仍归工作树。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    master_cwd = r"D:\code\andops"
    wt_cwd = r"D:\code\andops\.agents\worktrees\wt-a"
    master_dir = root / dsh_source.mangled_name(master_cwd)
    wt_dir = root / dsh_source.mangled_name(wt_cwd)
    master_dir.mkdir(parents=True)
    wt_dir.mkdir(parents=True)
    s_master = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    s_wt = "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"
    d1, f1 = _add(master_dir, f"session-{s_master}")
    d2, f2 = _add(wt_dir, f"session-{s_wt}")
    frames = {
        f1: {"cwd": master_cwd},
        # 启动时 cwd 是 master（首帧不更新），但会话目录属于工作树 -> 以目录为准
        f2: {"cwd": master_cwd},
    }
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(
        {master_dir: master_cwd, wt_dir: wt_cwd}, home=home
    )
    by = {s["id"]: s for s in sessions}
    assert by[s_master]["directory"] == dsh_source.normalize(master_cwd)
    assert by[s_wt]["directory"] == dsh_source.normalize(wt_cwd)
    assert reasons["attribution"] == "ok"
    assert reasons.get("cwd") == "mismatch"


def test_scan_attribution_partial_and_single_dir(tmp_path, monkeypatch):
    """归属三态：映射缺 worktree -> partial；单目录入参 -> degraded:single-dir。"""
    home, proj, cache = _setup(tmp_path)
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    _add(proj, f"session-{sid}")
    frames = {proj / f"session-{sid}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    _s, reasons = dsh_sessions.build_sessions({proj: ""}, home=home)
    assert reasons["attribution"] == "partial:1"
    _s, reasons = dsh_sessions.build_sessions(proj, home=home)
    assert reasons["attribution"] == "degraded:single-dir"


def test_read_projections_reads_worktree_and_working_directory(tmp_path):
    """新旧 schema worktree 关联与 workingDirectory 进入投影记录；冲突取新并留痕。"""
    home, proj, cache = _setup(tmp_path)
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    old_wt = r"D:\code\andops\.agents\worktrees\old-a"
    new_wt = r"D:\code\andops\.agents\worktrees\new-b"
    rec = {
        "record": {
            "identity": {"cwd": r"D:\code\andops"},
            "rows": {
                "title": {"val": "t"},
                "workingDirectory": {"val": new_wt},
                "worktree": {"val": {"created": [
                    {"worktree": {"path": old_wt, "branch": "feature/old"}, "owned": False}
                ]}},
                "forgeWorktree": {"val": {"created": [
                    {"worktree": {"path": new_wt, "branch": "feature/new"}, "owned": True}
                ]}},
                "timeContext": {"val": {"lastMessageTime": 12345}},
            },
        }
    }
    (cache / f"{sid}.json").write_text(json.dumps(rec), encoding="utf-8")
    projections, unreadable = dsh_sessions.read_projections(home)
    p = projections[sid]
    assert p["working_directory"] == new_wt
    assert p["worktree_path"] == new_wt          # 冲突取新
    assert p["worktree_branch"] == "feature/new"
    assert p["worktree_owned"] is True
    assert p["last_activity"] == 12345
    assert p["worktree_conflict"] is True
    assert unreadable == 0


def test_scan_uses_host_worktree_and_keeps_working_directory(tmp_path, monkeypatch):
    """归属字段：宿主工作树优先于目录映射；working_directory 保留真实 cwd。"""
    home, proj, cache = _setup(tmp_path)
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    _add(proj, f"session-{sid}")
    wt = r"D:\code\andops\.agents\worktrees\wt-host"
    (cache / f"{sid}.json").write_text(json.dumps({
        "record": {"identity": {"cwd": r"D:\code\andops"}, "rows": {
            "title": {"val": "t"},
            "workingDirectory": {"val": wt},
            "worktree": {"val": {"created": [
                {"worktree": {"path": wt, "branch": "feature/host"}, "owned": False}
            ]}},
        }}
    }), encoding="utf-8")
    frames = {proj / f"session-{sid}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\andops"}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions({proj: r"D:\code\andops"}, home=home)
    row = sessions[0]
    assert row["directory"] == dsh_source.normalize(wt)
    assert row["host_worktree"] == dsh_source.normalize(wt)
    assert row["working_directory"] == dsh_source.normalize(wt)
    assert row["worktree_branch"] == "feature/host"
    assert row["attribution_source"] == "host-worktree"


def test_scan_projection_only_record(tmp_path, monkeypatch):
    """投影有、会话目录无 -> projection_only 记录（session_dir_present=false），不进 active。"""
    home, proj, cache = _setup(tmp_path)
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    wt = r"D:\code\andops\.agents\worktrees\gone"
    (cache / f"{sid}.json").write_text(json.dumps({
        "record": {"identity": {"cwd": wt}, "rows": {
            "title": {"val": "gone"},
            "workingDirectory": {"val": wt},
            "worktree": {"val": {"created": [
                {"worktree": {"path": wt, "branch": "feature/gone"}, "owned": False}
            ]}},
        }}
    }), encoding="utf-8")
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: None)
    active, archived, projection_only, reasons = dsh_sessions.scan(
        {proj: r"D:\code\andops"}, home=home, project_root=r"D:\code\andops"
    )
    assert active == [] and archived == []
    assert len(projection_only) == 1
    row = projection_only[0]
    assert row["id"] == sid and row["session_dir_present"] is False
    assert row["host_worktree"] == dsh_source.normalize(wt)
    assert reasons.get("projection-only") == "1"


def test_scan_projection_reasons_cache_missing_and_unreadable(tmp_path):
    """投影记因：cache-missing / unreadable:<n>，不静默吞。"""
    home = tmp_path / "dsh"
    sessions_root = home / "sessions" / dsh_source.mangled_name(r"D:\code\andops")
    sessions_root.mkdir(parents=True)
    _active, _archived, _po, reasons = dsh_sessions.scan(
        {sessions_root: r"D:\code\andops"}, home=home
    )
    assert reasons.get("projection") == "cache-missing"

    cache = home / "storages" / "session_projcache" / "sessions"
    cache.mkdir(parents=True)
    (cache / "5a3779e1-6147-41f7-9a5b-8c657590e691.json").write_text("{not-json", encoding="utf-8")
    _a, _b, _c, reasons = dsh_sessions.scan(
        {sessions_root: r"D:\code\andops"}, home=home
    )
    assert reasons.get("projection") == "unreadable:1"


def test_project_session_dirs_includes_orphaned_worktree_dir(tmp_path):
    """F-157：已回收工作树的会话目录仍在枚举面；相邻项目按分隔符边界排除。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    root.mkdir(parents=True)
    master = r"D:\code\andops"
    gone = master + r"\.agents\worktrees\gone-wt"
    master_dir = root / dsh_source.mangled_name(master)
    orphan_dir = root / dsh_source.mangled_name(gone)
    adjacent = root / dsh_source.mangled_name(r"D:\code\andops2")
    for d in (master_dir, orphan_dir, adjacent):
        d.mkdir()
    pairs, reason = dsh_source.project_session_dirs(master, home=home)
    assert reason is None
    assert pairs[master_dir] == dsh_source.normalize(master)
    assert orphan_dir in pairs and pairs[orphan_dir] is None
    assert adjacent not in pairs  # 前缀撞名不误收


def test_scan_orphan_dir_keeps_original_directory(tmp_path, monkeypatch):
    """孤儿目录照常产行：directory 保留原始 cwd，归属由既有 category 三值下游归口。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    root.mkdir(parents=True)
    master = r"D:\code\andops"
    gone = master + r"\.agents\worktrees\gone-wt"
    master_dir = root / dsh_source.mangled_name(master)
    orphan_dir = root / dsh_source.mangled_name(gone)
    master_dir.mkdir()
    orphan_dir.mkdir()
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    _add(orphan_dir, f"session-{sid}")
    frames = {orphan_dir / f"session-{sid}" / "session.v4.jsonl.zstd": {"cwd": gone}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(
        {master_dir: master, orphan_dir: None}, home=home, project_root=master
    )
    by = {s["id"]: s for s in sessions}
    assert sid in by
    assert by[sid]["directory"] == dsh_source.normalize(gone)
    assert reasons["attribution"] == "ok"  # 孤儿目录不算归属未知
    assert reasons["orphan-dirs"] == "1"


def test_scan_orphan_dir_outside_project_skipped_with_reason(tmp_path, monkeypatch):
    """cwd 不落项目内的孤儿目录：排除并记 cwd-mismatch（不静默）。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    root.mkdir(parents=True)
    master = r"D:\code\andops"
    master_dir = root / dsh_source.mangled_name(master)
    orphan_dir = root / dsh_source.mangled_name(master + r"\.agents\worktrees\gone-wt")
    master_dir.mkdir()
    orphan_dir.mkdir()
    sid = "5a3779e1-6147-41f7-9a5b-8c657590e691"
    _add(orphan_dir, f"session-{sid}")
    frames = {orphan_dir / f"session-{sid}" / "session.v4.jsonl.zstd": {"cwd": r"D:\code\other"}}
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    sessions, reasons = dsh_sessions.build_sessions(
        {master_dir: master, orphan_dir: None}, home=home, project_root=master
    )
    assert sessions == []
    assert reasons["skipped"] == "cwd-mismatch:1"


def test_scan_counts_dirs_without_session_file(tmp_path, monkeypatch):
    """无 session 文件的目录也须落一类计数（[禁止] 静默跳过）。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    root.mkdir(parents=True)
    master = r"D:\code\andops"
    master_dir = root / dsh_source.mangled_name(master)
    master_dir.mkdir()
    (master_dir / "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d").mkdir()  # 无 session.v4.jsonl.zstd
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: None)
    sessions, reasons = dsh_sessions.build_sessions({master_dir: master}, home=home)
    assert sessions == []
    assert reasons["skipped"] == "no-session-file:1"
