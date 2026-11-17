#!/usr/bin/env python3
"""dsh_source 单元测试：项目锚点、双形态目录、id 归一、fail-closed。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dsh_source  # noqa: E402


def test_mangled_name_and_session_id():
    assert dsh_source.mangled_name(r"D:\code\andops") == "--D-code-andops--"
    assert dsh_source.mangled_name("D:/code/andops") == "--D-code-andops--"
    assert dsh_source.session_id("session-5a3779e1-6147-41f7-9a5b-8c657590e691") == "5a3779e1-6147-41f7-9a5b-8c657590e691"
    assert dsh_source.session_id("a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d") == "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"
    assert dsh_source.session_id("not-a-session") is None


def _mk_session(root, name, cwd, parent=None, version="v4"):
    d = Path(root) / name
    d.mkdir(parents=True)
    (d / f"session.{version}.jsonl.zstd").write_bytes(b"")
    return {"cwd": cwd, "parentSession": parent, "createdAt": 1, "origin": "subagent" if parent else "user"}


def test_resolve_project_and_session_dirs(tmp_path, monkeypatch):
    home = tmp_path / "dsh"
    sess = home / "sessions"
    cwd = r"D:\code\andops"
    proj = sess / dsh_source.mangled_name(cwd)
    proj.mkdir(parents=True)
    frames = {}
    f1 = _mk_session(proj, "session-5a3779e1-6147-41f7-9a5b-8c657590e691", cwd)
    f2 = _mk_session(proj, "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d", cwd, "session-5a3779e1-6147-41f7-9a5b-8c657590e691")
    frames[f1 and (proj / "session-5a3779e1-6147-41f7-9a5b-8c657590e691" / "session.v4.jsonl.zstd")] = {
        "type": "session", "cwd": cwd, "createdAt": 1,
    }
    frames[(proj / "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d" / "session.v4.jsonl.zstd")] = {
        "type": "session", "cwd": cwd, "createdAt": 2,
        "parentSession": "session-5a3779e1-6147-41f7-9a5b-8c657590e691",
        "origin": "subagent", "delegationDepth": 1,
    }

    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: frames.get(Path(p)))
    got, reason = dsh_source.resolve_project(cwd, home=home)
    assert got == proj and reason is None
    dirs = dsh_source.session_dirs(proj)
    ids = {d["id"] for d in dirs}
    assert ids == {"5a3779e1-6147-41f7-9a5b-8c657590e691", "a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d"}


def test_resolve_project_ambiguous_and_not_found(tmp_path, monkeypatch):
    home = tmp_path / "dsh"
    sess = home / "sessions"
    cwd = r"D:\code\andops"
    for name in ("--D-code-a-b--", "--D-code-a--b--"):
        d = sess / name
        d.mkdir(parents=True)
        d / "session-5a3779e1-6147-41f7-9a5b-8c657590e691"
        (d / "session-5a3779e1-6147-41f7-9a5b-8c657590e691").mkdir()
        (d / "session-5a3779e1-6147-41f7-9a5b-8c657590e691" / "session.v4.jsonl.zstd").write_bytes(b"")
    monkeypatch.setattr(dsh_source, "read_first_frame", lambda p: {"cwd": cwd})
    got, reason = dsh_source.resolve_project(cwd, home=home)
    assert got is None and reason == "ambiguous"
    got, reason = dsh_source.resolve_project(r"D:\code\nope", home=home)
    assert got is None and reason == "not-found"

def test_project_session_dirs_includes_master_and_worktrees(tmp_path):
    """会话目录集 = master ∪ `.agents/worktrees/*`（正向 mangled 计算，只收存在目录）。"""
    home = tmp_path / "dsh"
    root = home / "sessions"
    root.mkdir(parents=True)
    master = tmp_path / "repo"
    master.mkdir()
    wt_a = master / ".agents" / "worktrees" / "wt-a"
    wt_b = master / ".agents" / "worktrees" / "wt-b"
    wt_a.mkdir(parents=True)
    wt_b.mkdir(parents=True)
    for cwd in (master, wt_a, wt_b):
        (root / dsh_source.mangled_name(cwd)).mkdir()
    # 无关 cwd 的目录不收录（不做前缀 / 模糊匹配）
    (root / dsh_source.mangled_name(tmp_path / "other")).mkdir()
    pairs, reason = dsh_source.project_session_dirs(master, home=home)
    assert reason is None
    assert set(pairs.values()) == {
        dsh_source.normalize(master),
        dsh_source.normalize(wt_a),
        dsh_source.normalize(wt_b),
    }


def test_project_session_dirs_not_found(tmp_path):
    """会话根存在但无匹配目录 -> not-found（[禁止] 当空集事实）。"""
    home = tmp_path / "dsh"
    (home / "sessions").mkdir(parents=True)
    pairs, reason = dsh_source.project_session_dirs(tmp_path / "repo", home=home)
    assert pairs == {} and reason == "not-found"
