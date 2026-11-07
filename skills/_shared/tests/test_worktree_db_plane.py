#!/usr/bin/env python3
"""worktree_inventory.py 数据面换代单元测试（pytest）。

覆盖 2026-11-07 换代：
  - opencode_db：非 SELECT 拒绝、空集 [] 视为成功、坏 SQL 记 db-failed
  - run()：UTF-8 BOM 剥离（旧 cli-failed:invalid-json 的直接成因）
  - fetch_sessions：db 一审 -> API -> CLI，逐级 source 标注
  - fetch_worktrees_api：db 一审 -> API 回退
  - build_inventory：同目录多会话选主（顶层 + time_idle 最新）、
    time_idle 优先于 time_updated、注册表与 git 的双向差集
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_inventory as wi  # noqa: E402


PID = "a" * 40


# ---- opencode_db 护栏与失败语义 ----

def test_opencode_db_rejects_non_select(monkeypatch):
    """非 SELECT 语句直接拒绝，且不发起命令（护栏 ①）。"""
    called = []
    monkeypatch.setattr(wi, "run", lambda cmd: called.append(cmd) or (0, "[]", ""))
    data, err = wi.opencode_db("insert into kv values ('x', 'y')")
    assert data is None and err == "non-select-rejected"
    assert called == []


def test_opencode_db_empty_is_success(monkeypatch):
    """空集 [] + exit 0 = 合法「没有对象」，不是失败。"""
    monkeypatch.setattr(wi, "run", lambda cmd: (0, "[]", ""))
    data, err = wi.opencode_db("select id from project")
    assert data == [] and err is None


def test_opencode_db_bad_sql_is_db_failed(monkeypatch):
    """坏 SQL（非零退出）显式记 db-failed，不静默降级。"""
    monkeypatch.setattr(wi, "run", lambda cmd: (1, "Error: no such column: nope", ""))
    data, err = wi.opencode_db("select nope from session_v2")
    assert data is None
    assert err.startswith("db-failed:") and "no such column" in err


def test_opencode_db_invalid_json_is_db_failed(monkeypatch):
    """非 JSON 输出不当作空集。"""
    monkeypatch.setattr(wi, "run", lambda cmd: (0, "not-json", ""))
    data, err = wi.opencode_db("select id from project")
    assert data is None and err.startswith("db-failed:invalid-json")


# ---- run() BOM ----

def test_run_strips_utf8_bom():
    """opencode CLI 的 JSON 带 UTF-8 BOM；run() 统一剥离后可 json.loads。"""
    code, out, _ = wi.run([
        sys.executable, "-c",
        "import sys; sys.stdout.write('\\ufeff[]')",
    ])
    assert code == 0 and out == "[]"


# ---- fetch_sessions 三级代换 ----

def test_fetch_sessions_uses_db_session_v2(monkeypatch):
    """一审 db：扁平字段归一（time_idle / parent_id / 正斜杠目录）。"""
    monkeypatch.setattr(wi, "opencode_db", lambda *a, **k: ([{
        "id": "ses_1",
        "directory": "C:\\wt\\a",
        "title": "迁移到 31.115",
        "time_created": 1,
        "time_idle": 2,
        "time_updated": 3,
        "project_id": PID,
        "parent_id": None,
    }], None))
    items, source = wi.fetch_sessions(PID)
    assert source == "db"
    assert items == [{
        "id": "ses_1",
        "title": "迁移到 31.115",
        "projectID": PID,
        "time_idle": 2,
        "time_updated": 3,
        "time_created": 1,
        "directory": "C:/wt/a",
        "parent_id": None,
    }]


def test_fetch_sessions_falls_back_api_then_cli(monkeypatch):
    """db 失败 -> API 失败 -> CLI 成功：source = cli，且 db 失败原因留痕。"""
    monkeypatch.setattr(wi, "opencode_db", lambda *a, **k: (None, "db-failed:boom"))
    monkeypatch.setattr(wi, "opencode_api", lambda *a, **k: (False, {"error": "api-down"}))
    monkeypatch.setattr(wi, "run", lambda cmd: (
        0,
        "\ufeff[{\"id\":\"s\",\"title\":\"t\",\"directory\":\"D:/x\",\"time\":{\"updated\":5}}]",
        "",
    ))
    items, source = wi.fetch_sessions(PID)
    assert source == "cli"
    assert items[0]["time_updated"] == 5 and items[0]["directory"] == "D:/x"
    assert "db-failed" in wi._SOURCE_REASONS["sessions"]


def test_fetch_sessions_invalid_project_id_skips(monkeypatch):
    """非完整 projectID：不发起查询，记 skipped。"""
    called = []
    monkeypatch.setattr(wi, "opencode_db", lambda *a, **k: called.append(a) or ([], None))
    items, source = wi.fetch_sessions("338194")
    assert items == [] and source == "skipped:invalid-projectID"
    assert called == []


# ---- fetch_worktrees_api 一审与回退 ----

def test_fetch_worktrees_db(monkeypatch):
    """一审 db：worktree 表成功 -> source = db。"""
    monkeypatch.setattr(wi, "opencode_db", lambda *a, **k: ([
        {"project_id": PID, "directory": "C:\\wt\\a", "strategy": "git", "time_created": 1},
    ], None))
    items, source = wi.fetch_worktrees_api(PID)
    assert source == "db"
    assert items == [{"directory": "C:/wt/a", "strategy": "git"}]


def test_fetch_worktrees_falls_back_api(monkeypatch):
    """db 失败 -> API 成功；db 失败原因留痕。"""
    monkeypatch.setattr(wi, "opencode_db", lambda *a, **k: (None, "db-failed:boom"))
    monkeypatch.setattr(wi, "opencode_api",
                        lambda *a, **k: (True, {"value": [{"directory": "D:/wt/b", "strategy": "git"}]}))
    items, source = wi.fetch_worktrees_api(PID)
    assert source == "api" and items == [{"directory": "D:/wt/b", "strategy": "git"}]
    assert "db-failed" in wi._SOURCE_REASONS["worktrees"]


# ---- build_inventory：选主 / 活跃时钟 / 双向差集 ----

def _stub(monkeypatch, sessions, worktrees_api, git_worktrees):
    monkeypatch.setattr(wi, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "fetch_sessions", lambda *a, **k: (sessions, "db"))
    monkeypatch.setattr(wi, "fetch_worktrees_api", lambda *a, **k: (worktrees_api, "db"))
    monkeypatch.setattr(wi, "fetch_git_worktrees", lambda *a, **k: git_worktrees)
    monkeypatch.setattr(wi, "fetch_feature_branches", lambda *a, **k: [])
    monkeypatch.setattr(wi, "probe_worktree_state", lambda *a, **k: {"dirty": False, "in_merge": False})
    monkeypatch.setattr(wi, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(wi, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(wi, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(wi, "origin_counterpart", lambda *a, **k: None)
    monkeypatch.setattr(wi, "worktree_change_tasks", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "ref_committerdate", lambda *a, **k: 100)
    monkeypatch.setattr(wi, "master_change_activity", lambda *a, **k: (None, None))


def _session(sid, directory, title, idle, updated, parent_id=None):
    return {
        "id": sid, "title": title, "projectID": PID,
        "time_idle": idle, "time_updated": updated, "time_created": 0,
        "directory": directory, "parent_id": parent_id,
    }


def test_build_inventory_primary_session_and_idle_clock(monkeypatch):
    """同目录多会话：顶层 + time_idle 最新者作标题主键；活跃取 max(time_idle)，不取 time_updated。"""
    wi._reset_db_log()
    sessions = [
        _session("ses_parent", "D:/wt/a", "父会话-旧", 500, 9_999_999),
        _session("ses_child", "D:/wt/a", "子会话-最新", 9_000_000, 9_999_999, parent_id="ses_parent"),
        _session("ses_new", "D:/wt/a", "父会话-新", 900, 9_999_999),
    ]
    _stub(
        monkeypatch, sessions,
        worktrees_api=[{"directory": "D:\\WT\\A", "strategy": "git"},
                       {"directory": "D:/wt/record-only", "strategy": "git"}],
        git_worktrees=[{"directory": "D:/wt/a", "branch": "feature/a", "head": "abc"},
                       {"directory": "D:/wt/git-only", "branch": "", "head": "def"}],
    )
    inv = wi.build_inventory(PID, "D:/wt/a", project_source="arg")

    # 标题主键：子会话（time_idle 最新）不升为主键，取顶层里 idle 最新的父会话
    corr = inv["correlations"]["worktree_to_session"]
    assert len(corr) == 1
    assert corr[0]["session_id"] == "ses_new"
    assert corr[0]["session_count"] == 3

    # 活跃：目录内 time_idle 最大值（含子会话），time_updated 不参与
    wt = inv["git_worktrees"][0]
    assert wt["last_activity"]["unix"] == 9_000_000
    assert wt["last_activity"]["source"] == "session"
    assert wt["last_activity"]["session_clock"] == "idle"

    # 双向差集：记录在 git 无 / git 在记录无（大小写与分隔符不敏感）
    assert [r["directory"] for r in inv["unregistered_worktrees"]] == ["D:/wt/git-only"]
    assert [r["directory"] for r in inv["orphan_records"]] == ["D:/wt/record-only"]


def test_build_inventory_registry_ghost_record(monkeypatch):
    """记录在、git 无 -> orphan_records；该记录不算 unregistered。"""
    wi._reset_db_log()
    _stub(
        monkeypatch, [],
        worktrees_api=[{"directory": "D:/wt/ghost-record", "strategy": "git"}],
        git_worktrees=[{"directory": "D:/wt/a", "branch": "feature/a", "head": "abc"}],
    )
    inv = wi.build_inventory(PID, "D:/wt/a", project_source="arg")
    assert inv["orphan_records"] == [{"directory": "D:/wt/ghost-record", "strategy": "git"}]
    assert [r["directory"] for r in inv["unregistered_worktrees"]] == ["D:/wt/a"]


def test_build_inventory_unregistered_is_none_without_db_source(monkeypatch):
    """注册表非 db 供数时，git 在记录无的差集不可信 -> None（存疑，不误报 E3）。"""
    wi._reset_db_log()
    monkeypatch.setattr(wi, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "fetch_sessions", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(wi, "fetch_worktrees_api", lambda *a, **k: ([], "api"))
    monkeypatch.setattr(wi, "fetch_git_worktrees",
                        lambda *a, **k: [{"directory": "D:/wt/a", "branch": "feature/a", "head": "abc"}])
    monkeypatch.setattr(wi, "fetch_feature_branches", lambda *a, **k: [])
    monkeypatch.setattr(wi, "probe_worktree_state", lambda *a, **k: {"dirty": False, "in_merge": False})
    monkeypatch.setattr(wi, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(wi, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(wi, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(wi, "origin_counterpart", lambda *a, **k: None)
    monkeypatch.setattr(wi, "worktree_change_tasks", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "ref_committerdate", lambda *a, **k: 100)
    monkeypatch.setattr(wi, "master_change_activity", lambda *a, **k: (None, None))

    inv = wi.build_inventory(PID, "D:/wt/a", project_source="arg")
    assert inv["worktree_source"] == "api"
    assert inv["unregistered_worktrees"] is None


def test_build_inventory_session_time_idle_beats_time_updated(monkeypatch):
    """单会话：time_idle 早于 time_updated 时，活跃以 time_idle 计（浏览不抬活跃）。"""
    wi._reset_db_log()
    sessions = [_session("ses_1", "C:/wt/a", "quiet", 400, 9_999_999)]
    _stub(
        monkeypatch, sessions,
        worktrees_api=[{"directory": "C:/wt/a", "strategy": "git"}],
        git_worktrees=[{"directory": "C:/wt/a", "branch": "feature/a", "head": "abc"}],
    )
    inv = wi.build_inventory(PID, "C:/wt/a", project_source="arg")
    la = inv["git_worktrees"][0]["last_activity"]
    assert la["unix"] == 400
    assert la["source"] == "session+branch" or la["source"] == "session"
    assert la["session_clock"] == "idle"
