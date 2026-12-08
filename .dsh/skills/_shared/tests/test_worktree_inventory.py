#!/usr/bin/env python3
"""worktree_inventory.py 关联逻辑单元测试（pytest）。

覆盖 `change_to_branch` 的「命名匹配 ∪ diff 派生」补充：一分支多 change（搭车）时，
非命名匹配的 change 也能被关联到其携带分支。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_inventory  # noqa: E402


def _probe_line(root="~/.aindops", name="proj", path=None):
    path = path or f"{root}/repos/{name}.git"
    return f"{worktree_inventory.REPO_MARK}|{root}|{name}|{path}"


def _panel_out(refs=(), wt=(), ls=(), refs_rc=0, wt_rc=0, ls_rc=0):
    lines = [
        worktree_inventory.REFS_MARK, *refs, f"{worktree_inventory.REFS_MARK}-rc={refs_rc}",
        worktree_inventory.WT_MARK, *wt, f"{worktree_inventory.WT_MARK}-rc={wt_rc}",
        worktree_inventory.LS_MARK, *ls, f"{worktree_inventory.LS_MARK}-rc={ls_rc}",
    ]
    return "\n".join(lines)


def _target_remote(panel, probe=None, probe_rc=0):
    calls = []

    def fake(host, user, script):
        calls.append(script)
        if worktree_inventory.REPO_MARK in script:
            if probe_rc:
                return probe_rc, "", "probe-failed"
            return 0, probe if probe is not None else _probe_line(), ""
        return 0, panel, ""

    return fake, calls


def test_branch_touched_changes_parses_and_excludes_archive(monkeypatch):
    """diff 输出解析：取 openspec/changes/<name>/ 直接子目录，排除 archive/。"""
    def fake_git(dirpath, *args):
        assert "master...feature/x" in args
        out = "\n".join([
            "src/a.ts",
            "openspec/changes/foo/tasks.md",
            "openspec/changes/bar/proposal.md",
            "openspec/changes/archive/2026-01-01-old/spec.md",
        ])
        return 0, out, ""

    monkeypatch.setattr(worktree_inventory, "git", fake_git)
    assert worktree_inventory.branch_touched_changes("feature/x", "D:/repo") == {"foo", "bar"}


def test_branch_touched_changes_empty_on_git_failure(monkeypatch):
    """git diff 失败 -> 空集（不误关联）。"""
    monkeypatch.setattr(worktree_inventory, "git", lambda *a, **k: (1, "", "err"))
    assert worktree_inventory.branch_touched_changes("feature/x", "D:/repo") == set()


def test_correlation_multi_change_branch(monkeypatch):
    """一分支多 change：foo/bar（非命名匹配）经 diff 关联到 feature/x。"""
    monkeypatch.setattr(worktree_inventory, "fetch_changes",
                        lambda *a, **k: ([{"name": "foo", "status": "complete"},
                                          {"name": "bar", "status": "complete"}], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_sessions", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_worktrees_api", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches",
                        lambda *a, **k: [{"name": "feature/x",
                                          "committerdate_unix": "0",
                                          "committerdate_iso": "2026-01-01"}])
    monkeypatch.setattr(worktree_inventory, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(worktree_inventory, "branch_touched_changes",
                        lambda *a, **k: {"foo", "bar"})
    # 价值盘点扩展字段原语：无分支 worktree 场景下不外呼
    monkeypatch.setattr(worktree_inventory, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(worktree_inventory, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "origin_counterpart", lambda *a, **k: None)

    inv = worktree_inventory.build_inventory("proj", "D:/repo")
    mapping = {c["change"]: c["branch"] for c in inv["correlations"]["change_to_branch"]}
    assert mapping == {"foo": "feature/x", "bar": "feature/x"}


def test_correlation_name_match_wins(monkeypatch):
    """命名匹配优先：feature/foo 存在时 foo 关联到它，不走 diff。"""
    monkeypatch.setattr(worktree_inventory, "fetch_changes",
                        lambda *a, **k: ([{"name": "foo", "status": "complete"}], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_sessions", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_worktrees_api", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches",
                        lambda *a, **k: [{"name": "feature/foo",
                                          "committerdate_unix": "0",
                                          "committerdate_iso": "2026-01-01"}])
    monkeypatch.setattr(worktree_inventory, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(worktree_inventory, "branch_touched_changes", lambda *a, **k: set())
    monkeypatch.setattr(worktree_inventory, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(worktree_inventory, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "origin_counterpart", lambda *a, **k: None)

    inv = worktree_inventory.build_inventory("proj", "D:/repo")
    mapping = {c["change"]: c["branch"] for c in inv["correlations"]["change_to_branch"]}
    assert mapping == {"foo": "feature/foo"}


def _stub_fetchers(monkeypatch, worktrees_api, git_worktrees):
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_sessions", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_worktrees_api", lambda *a, **k: (worktrees_api, "db"))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda *a, **k: git_worktrees)
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "probe_worktree_state",
                        lambda *a, **k: {"dirty": False, "in_merge": False})
    monkeypatch.setattr(worktree_inventory, "merged_into_master", lambda *a, **k: False)
    # 价值盘点扩展字段原语（2026-11-06 起）：保持单元测试无外部进程
    monkeypatch.setattr(worktree_inventory, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(worktree_inventory, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "origin_counterpart", lambda *a, **k: None)
    monkeypatch.setattr(worktree_inventory, "worktree_change_tasks", lambda *a, **k: ([], "cli"))
    # 载体感知活跃字段原语（2026-11-07 起）：保持单元测试无外部进程
    monkeypatch.setattr(worktree_inventory, "ref_committerdate", lambda *a, **k: None)
    monkeypatch.setattr(worktree_inventory, "master_change_activity", lambda *a, **k: (None, None))


def test_orphan_records_detects_records_without_git_worktree(monkeypatch):
    """记录在、git 无 -> 进入 orphan_records；git 已覆盖的记录不进入。"""
    _stub_fetchers(
        monkeypatch,
        worktrees_api=[{"directory": "D:/repo/main", "strategy": "git"},
                       {"directory": "D:/wt/orphan", "strategy": "git"}],
        git_worktrees=[{"directory": "D:/repo/main", "branch": "master"}],
    )
    inv = worktree_inventory.build_inventory("proj", "D:/repo")
    assert inv["orphan_records"] == [{"directory": "D:/wt/orphan", "strategy": "git"}]


def test_orphan_records_empty_when_all_covered(monkeypatch):
    """全部记录都有 git worktree -> orphan_records 为空。"""
    _stub_fetchers(
        monkeypatch,
        worktrees_api=[{"directory": "D:/repo/main", "strategy": "git"}],
        git_worktrees=[{"directory": "D:/repo/main", "branch": "master"}],
    )
    inv = worktree_inventory.build_inventory("proj", "D:/repo")
    assert inv["orphan_records"] == []


def test_build_inventory_empty_project_skips_opencode_side(monkeypatch):
    """projectID 未解析（空）-> 跳过 OpenCode 侧对象并记来源，不外呼。"""
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda *a, **k: [])

    def boom(*a, **k):
        raise AssertionError("projectID 未解析时不应调用 OpenCode 侧接口")

    monkeypatch.setattr(worktree_inventory, "fetch_sessions", boom)
    monkeypatch.setattr(worktree_inventory, "fetch_worktrees_api", boom)

    inv = worktree_inventory.build_inventory("", "D:/repo", project_source="not-found")
    assert inv["projectID"] == ""
    assert inv["project_id_source"] == "not-found"
    assert inv["session_source"] == "skipped:projectID-unresolved"
    assert inv["worktrees_api"] == []


def test_is_full_project_id():
    """40 位十六进制为完整 id；目录名前缀不是。"""
    assert worktree_inventory.is_full_project_id("3381949a6a784e6d7ad92b28025c45963eec03d0")
    assert not worktree_inventory.is_full_project_id("338194")
    assert not worktree_inventory.is_full_project_id("")


def test_resolve_project_id_matches_canonical(monkeypatch):
    """一审 db：按 master_dir 的 canonical 匹配 `project.worktree`（归一化反斜杠）。"""
    full = "a" * 40
    monkeypatch.setattr(worktree_inventory, "opencode_db",
                        lambda *a, **k: ([
                            {"id": "b" * 40, "worktree": "D:\\other"},
                            {"id": full, "worktree": "D:\\repo"},
                        ], None))
    pid, source = worktree_inventory.resolve_project_id("D:/repo")
    assert pid == full and source == "resolved"


def test_resolve_project_id_not_found(monkeypatch):
    """db 成功但无 worktree 匹配 -> 空 id + not-found。"""
    monkeypatch.setattr(worktree_inventory, "opencode_db", lambda *a, **k: ([], None))
    pid, source = worktree_inventory.resolve_project_id("D:/repo")
    assert pid == "" and source == "not-found"


def test_resolve_project_id_falls_back_to_api(monkeypatch):
    """db 失败 -> 回退 GET /api/project（canonical 匹配）。"""
    full = "a" * 40
    monkeypatch.setattr(worktree_inventory, "opencode_db",
                        lambda *a, **k: (None, "db-failed:no such column"))
    monkeypatch.setattr(worktree_inventory, "opencode_api",
                        lambda *a, **k: (True, [{"id": full, "canonical": "D:\\repo"}]))
    pid, source = worktree_inventory.resolve_project_id("D:/repo")
    assert pid == full and source == "resolved"
    assert "db-failed" in worktree_inventory._SOURCE_REASONS["project"]



def test_build_inventory_dsh_branch(monkeypatch):
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(
        worktree_inventory.dsh_source, "project_session_dirs",
        lambda d: ({Path("D:/proj"): "D:/repo"}, None),
    )
    monkeypatch.setattr(
        worktree_inventory.dsh_sessions,
        "scan",
        lambda dirs, project_root=None: ([], [], [], {"source": "dsh-projcache", "projection": "cache-miss"}),
    )
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["session_source"] == "dsh"
    assert inv["idle_source"] == "file-mtime"
    assert inv["worktree_source"] == "git"
    assert inv["unregistered_worktrees"] is None
    assert "dsh-projcache" in inv["source_reasons"]["sessions"]


def test_inventory_summary_counts_and_unobserved_nulls():
    """F-185：摘要 counts 与全量数组一致；未观测面保持 null，不折成 0。"""
    inv = {
        "master_dir": "D:/repo",
        "sessions": [{"id": "a", "category": "attached", "time_idle": 1},
                     {"id": "b", "category": "orphan", "time_idle": 2}],
        "git_worktrees": [{"directory": "D:/repo"}],
        "changes": [{"name": "c"}],
        "unregistered_worktrees": None,
        "target_branches": None,
        "target_branch_summary": None,
        "target_branches_source": "unobserved:repo-not-found",
        "target_worktrees": None,
        "target_worktree_summary": None,
        "target_worktrees_source": "unobserved:repo-not-found",
    }
    summary = worktree_inventory.build_inventory_summary(inv, top_n=1)
    assert summary["counts"]["sessions"]["total"] == len(inv["sessions"])
    assert summary["counts"]["sessions"]["by_category"] == {"attached": 1, "orphan": 1}
    assert summary["counts"]["git_worktrees"]["total"] == len(inv["git_worktrees"])
    assert summary["counts"]["unregistered_worktrees"] is None
    assert summary["counts"]["target_branches"]["summary"] is None
    assert summary["counts"]["target_worktrees"]["summary"] is None
    assert len(summary["top"]) == 1


def test_attribute_session_boundaries_case_nested_adjacent():
    """归属对拍：大小写归一、内嵌 worktree 最长前缀、andops2 相邻前缀不误收。"""
    master = "D:/repo"
    a = "D:/repo/.agents/worktrees/a"
    inner = "D:/repo/.agents/worktrees/a/inner"
    wts = {master, a, inner}
    prefix = "D:/repo/.agents/worktrees"
    assert worktree_inventory._attribute_session("D:/repo2", None, master, wts, prefix)["category"] == "orphan"
    assert worktree_inventory._attribute_session("D:/REPO", None, master, wts, prefix)["category"] == "master"
    case = worktree_inventory._attribute_session("D:/REPO/.AGENTS/WORKTREES/A", None, master, wts, prefix)
    assert case["category"] == "attached" and case["worktree_path"] == a
    nested = worktree_inventory._attribute_session(inner + "/sub", None, master, wts, prefix)
    assert nested["category"] == "attached" and nested["worktree_path"] == inner
    docs = worktree_inventory._attribute_session("D:/repo/docs", None, master, wts, prefix)
    assert docs["category"] == "master"


def test_build_inventory_ghost_face_and_attribution(tmp_path, monkeypatch):
    """四值 category + ghost_sessions 面 + worktree_to_session 子目录聚合（F-95）。"""
    master = str(tmp_path)
    live = str(tmp_path / ".agents" / "worktrees" / "wt-live")
    gone = str(tmp_path / ".agents" / "worktrees" / "wt-gone")
    unreg = str(tmp_path / ".agents" / "worktrees" / "wt-unreg")
    (tmp_path / ".agents" / "worktrees" / "wt-live").mkdir(parents=True)
    (tmp_path / ".agents" / "worktrees" / "wt-unreg").mkdir(parents=True)
    sessions = [
        {"id": "s-master", "directory": master + "/docs", "time_idle": 1},
        {"id": "s-live", "directory": live, "host_worktree": live,
         "working_directory": live, "worktree_branch": "feature/a", "time_idle": 2},
        {"id": "s-sub", "directory": live + "/sub", "working_directory": live + "/sub", "time_idle": 3},
        {"id": "s-gone", "directory": gone, "host_worktree": gone, "time_idle": 4},
        {"id": "s-unreg", "directory": unreg, "host_worktree": unreg, "time_idle": 5},
    ]
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(
        worktree_inventory.dsh_source, "project_session_dirs",
        lambda d: ({Path("D:/proj"): master}, None),
    )
    monkeypatch.setattr(
        worktree_inventory.dsh_sessions, "scan",
        lambda dirs, project_root=None: (sessions, [], [], {"attribution": "ok"}),
    )
    live_n = worktree_inventory.dsh_source.normalize(live)
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [
        {"directory": worktree_inventory.dsh_source.normalize(master), "branch": "master", "head": "h1"},
        {"directory": live_n, "branch": "feature/a", "head": "h2"},
    ])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_target_side", lambda d: {
        "source": "observed", "branches": [], "worktrees": [], "summary": None,
        "faces": {}, "probe": {},
    })
    monkeypatch.setattr(worktree_inventory, "fetch_stashes", lambda d: ([], "unobserved:not-dsh-host"))
    monkeypatch.setattr(worktree_inventory, "probe_worktree_state",
                        lambda d: {"dirty_files": 0, "in_merge": False})
    monkeypatch.setattr(worktree_inventory, "ahead_behind", lambda *a, **k: {"ahead": 0, "behind": 0})
    monkeypatch.setattr(worktree_inventory, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(worktree_inventory, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(worktree_inventory, "origin_counterpart", lambda *a, **k: None)
    monkeypatch.setattr(worktree_inventory, "ref_committerdate", lambda *a, **k: None)
    monkeypatch.setattr(worktree_inventory, "worktree_change_tasks", lambda d: (None, None))

    inv = worktree_inventory.build_inventory("", master)
    by = {s["id"]: s for s in inv["sessions"]}
    assert by["s-master"]["category"] == "master"
    assert by["s-live"]["category"] == "attached"
    assert by["s-sub"]["category"] == "attached" and by["s-sub"]["worktree_path"] == worktree_inventory.dsh_source.normalize(live)
    assert by["s-gone"]["category"] == "ghost" and by["s-gone"]["ghost_kind"] == "both"
    assert by["s-unreg"]["category"] == "ghost" and by["s-unreg"]["ghost_kind"] == "worktree-unregistered"
    assert [g["id"] for g in inv["ghost_sessions"]] == ["s-gone", "s-unreg"]
    assert inv["ghost_sessions_source"] == "observed"
    assert "s-gone" not in inv["correlations"]["orphans"]["sessions"]
    live_row = next(r for r in inv["correlations"]["worktree_to_session"] if r["directory"] == live_n)
    assert live_row["session_count"] == 2  # live + 子目录会话
    filtered, _faces, _missing = worktree_inventory.apply_filter(
        inv, {"only": ["ghost_sessions"], "item": [], "since": None}
    )
    assert "ghost_sessions" in filtered and "ghost_sessions_source" in filtered


def test_build_inventory_ghost_source_states_and_filter_count(monkeypatch):
    """ghost_sessions_source 三态：observed 空集 / partial / unobserved；过滤闭集 15 类。"""
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_target_side", lambda d: {
        "source": "observed", "branches": [], "worktrees": [], "summary": None,
        "faces": {}, "probe": {},
    })
    monkeypatch.setattr(worktree_inventory, "fetch_stashes", lambda d: ([], "unobserved:not-dsh-host"))

    monkeypatch.setattr(worktree_inventory.dsh_source, "project_session_dirs",
                        lambda d: (None, "project-dir-missing"))
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["ghost_sessions_source"] == "unobserved:project-dir-missing"
    assert inv["ghost_sessions"] is None

    monkeypatch.setattr(worktree_inventory.dsh_source, "project_session_dirs",
                        lambda d: ({Path("D:/proj"): "D:/repo"}, None))
    monkeypatch.setattr(worktree_inventory.dsh_sessions, "scan",
                        lambda dirs, project_root=None: ([], [], [], {"attribution": "ok"}))
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["ghost_sessions_source"] == "observed"
    assert inv["ghost_sessions"] == []

    monkeypatch.setattr(worktree_inventory.dsh_sessions, "scan",
                        lambda dirs, project_root=None: ([], [], [], {"projection": "cache-miss"}))
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["ghost_sessions_source"].startswith("partial:projection")

    assert len(worktree_inventory.FILTER_TYPES) == 15
    assert "ghost_sessions" in worktree_inventory.FILTER_TYPES
    assert worktree_inventory.FACE_SOURCE_KEYS["ghost_sessions"] == "ghost_sessions_source"


def test_capability_na_and_read_failure(monkeypatch):
    """能力登记表消费：写 / 注册表能力缺失 -> N/A；读能力存在但失败 -> 红（fail-closed）。"""
    # 1) DSH：无宿主 worktree 注册表（写能力缺失）-> unregistered_worktrees=null，不构造空表差集
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(
        worktree_inventory.dsh_source, "project_session_dirs",
        lambda d: ({Path("D:/proj"): "D:/repo"}, None),
    )
    monkeypatch.setattr(worktree_inventory.dsh_sessions, "scan", lambda dirs, project_root=None: ([], [], [], {}))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    dsh_inv = worktree_inventory.build_inventory("", "D:/repo")
    assert dsh_inv["worktree_source"] == "git"
    assert dsh_inv["unregistered_worktrees"] is None

    # 2) OpenCode：读能力存在但读取失败 -> source 保留失败原值，idle_source 降为 unknown
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: None)
    monkeypatch.setattr(
        worktree_inventory, "fetch_sessions",
        lambda *a, **k: ([], "api+cli-failed:boom"),
    )
    monkeypatch.setattr(
        worktree_inventory, "fetch_worktrees_api",
        lambda *a, **k: ([], "db-failed:boom"),
    )
    inv = worktree_inventory.build_inventory("a" * 40, "D:/repo", project_source="resolved")
    assert inv["session_source"].startswith("api+cli-failed")
    assert inv["worktree_source"].startswith("db-failed")
    assert inv["idle_source"] == "unknown"
    assert inv["unregistered_worktrees"] is None


def _tip_facts(**kw):
    base = {"merged_to_master": None, "behind_master": None, "subject": None,
            "last_commit_unix": None, "undecidable": "object-not-local"}
    base.update(kw)
    return base


def test_target_branches_three_class_projection(monkeypatch):
    """三类 = worktree_attached × merged_to_master 的二元组投影（design D1）。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    sha_a, sha_b, sha_c = "a" * 40, "b" * 40, "c" * 40
    out = _panel_out(
        refs=["feature/a|" + sha_a, "feature/b|" + sha_b, "feature/c|" + sha_c],
        wt=["worktree /w/a", "HEAD " + sha_a, "branch refs/heads/feature/a", ""],
    )
    remote, _ = _target_remote(out)
    monkeypatch.setattr(worktree_inventory, "_remote_read", remote)
    facts = {
        sha_a: _tip_facts(merged_to_master=True, behind_master=0, subject="sa", last_commit_unix=1, undecidable=None),
        sha_b: _tip_facts(merged_to_master=True, behind_master=1, subject="sb", last_commit_unix=2, undecidable=None),
        sha_c: _tip_facts(merged_to_master=False, behind_master=2, subject="sc", last_commit_unix=3, undecidable=None),
    }
    monkeypatch.setattr(worktree_inventory, "_branch_tip_facts", lambda d, sha: facts[sha])
    rows, source = worktree_inventory.fetch_target_branches(".")
    assert source == "observed"
    assert {r["name"] for r in rows} == {"feature/a", "feature/b", "feature/c"}
    assert all(len(r["tip_sha"]) == 40 for r in rows)
    summary = worktree_inventory._target_branch_summary(rows)
    assert summary == {"attached": 1, "orphan_merged": 1, "orphan_unmerged": 1, "undecidable": 0}
    assert summary["attached"] + summary["orphan_merged"] + summary["orphan_unmerged"] == len(rows)


def test_target_branches_unobserved_is_null_not_empty(monkeypatch):
    """未观测 -> null + unobserved:<reason>，[禁止] 用 [] 冒充空集（design D2）。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords", lambda d: (None, "active-missing"))
    rows, source = worktree_inventory.fetch_target_branches(".")
    assert rows is None
    assert source == "unobserved:active-missing"
    assert worktree_inventory._target_branch_summary(rows) is None


def test_target_branches_ssh_failure_recorded(monkeypatch):
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    monkeypatch.setattr(worktree_inventory, "_remote_read",
                        lambda *a, **k: (255, "", "ssh: connect to host h port 22: refused"))
    rows, source = worktree_inventory.fetch_target_branches(".")
    assert rows is None
    assert source.startswith("unobserved:ssh-failed:")


def test_target_branches_object_missing_is_undecidable(monkeypatch):
    """本机缺对象 -> merged_to_master 为 null + undecidable，[禁止] 默认 false。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    out = _panel_out(refs=["feature/lost|" + "d" * 40])
    remote, _ = _target_remote(out)
    monkeypatch.setattr(worktree_inventory, "_remote_read", remote)
    monkeypatch.setattr(worktree_inventory, "_branch_tip_facts", lambda d, sha: _tip_facts())
    rows, _ = worktree_inventory.fetch_target_branches(".")
    assert rows[0]["merged_to_master"] is None
    assert rows[0]["undecidable"] == "object-not-local"
    assert worktree_inventory._target_branch_summary(rows)["undecidable"] == 1


def test_fetch_stashes_restorable_by_reachable_set(tmp_path, monkeypatch):
    """restorable = 改动文件 stash 侧 blob 是否在可达集合内（design D4）。"""
    def fake_git(dirpath, *args):
        if args[:2] == ("stash", "list"):
            return 0, "stash@{0}|" + "e" * 40 + "|On master: 保全 A\nstash@{1}|" + "f" * 40 + "|On master: 保全 B", ""
        if args[:2] == ("diff", "--name-status"):
            ref = args[3]
            return 0, ("M\tkeep.txt\n" if ref.endswith("0}") else "M\tlost.txt\n"), ""
        if args[:2] == ("rev-parse", "--verify"):
            return 128, "", ""  # 无第三父（无未跟踪面）
        if args[:1] == ("rev-parse",):
            return 0, ("blob-keep" if args[1].endswith("keep.txt") else "blob-lost"), ""
        if args[:2] == ("rev-list", "--objects"):
            return 0, "blob-keep commit-x", ""
        return 0, "", ""

    monkeypatch.setattr(worktree_inventory, "git", fake_git)
    rows, source = worktree_inventory._fetch_local_stashes(str(tmp_path))
    assert source == "git"
    assert [r["ref"] for r in rows] == ["stash@{0}", "stash@{1}"]
    assert rows[0]["restorable"] is True and rows[0]["unreachable_files"] == []
    assert rows[1]["restorable"] is False and rows[1]["unreachable_files"] == ["lost.txt"]
    assert rows[0]["base_branch"] == "master"
    assert all(r["machine"] == "local" and r["source"] == "local" for r in rows)


def test_reachable_objects_excludes_stash_ref(monkeypatch):
    """F-158：可达集 [必须] 排除 refs/stash（否则活 stash 恒判可还原 = 假绿）。"""
    seen = []

    def fake_git(dirpath, *args):
        seen.append(args)
        return 0, "blob-a commit-b", ""

    monkeypatch.setattr(worktree_inventory, "git", fake_git)
    assert worktree_inventory._reachable_objects(".") == {"blob-a"}
    args = seen[0]
    assert "--exclude=refs/stash" in args
    assert args.index("--exclude=refs/stash") < args.index("--all")


def test_fetch_stashes_unobserved_not_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(worktree_inventory, "git", lambda *a, **k: (128, "", "not a git repository"))
    rows, source = worktree_inventory._fetch_local_stashes(str(tmp_path))
    assert rows is None
    assert source.startswith("unobserved:git-failed:")


def test_fetch_stashes_dir_missing_no_git_call(monkeypatch):
    """目录缺失时不外呼 git（记 unobserved:dir-missing）。"""
    def boom(*a, **k):
        raise AssertionError("不应外呼 git")

    monkeypatch.setattr(worktree_inventory, "git", boom)
    rows, source = worktree_inventory._fetch_local_stashes("/nonexistent-dir-xyz")
    assert rows is None
    assert source == "unobserved:dir-missing"


def test_target_worktrees_face_registered_in_filter_and_source_keys():
    """新面必须同时入 FILTER_TYPES / FACE_SOURCE_KEYS（否则 --only 过滤当未知面）。"""
    assert "target_worktrees" in worktree_inventory.FILTER_TYPES
    assert worktree_inventory.FILTER_TYPES["target_worktrees"]["anchor"] == "path"
    assert worktree_inventory.FACE_SOURCE_KEYS["target_worktrees"] == "target_worktrees_source"
    assert "target_worktree_summary" in worktree_inventory._SUMMARY_FACES


def test_fetch_target_side_worktrees_detached_and_unregistered(monkeypatch):
    """F-85：porcelain 的 detached / locked / prunable 记录 + 非注册目录都进投影。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m101", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    sha = "a" * 40
    out = _panel_out(
        refs=["feature/a|" + sha],
        wt=[
            "worktree /root/.andops/worktrees/proj/feature/a",
            "HEAD " + sha,
            "branch refs/heads/feature/a",
            "",
            "worktree /root/.andops/worktrees/proj/master-t2-1",
            "HEAD " + "b" * 40,
            "detached",
            "locked",
            "",
            "worktree /root/.andops/worktrees/proj/stale",
            "HEAD " + "c" * 40,
            "detached",
            "prunable",
        ],
        ls=["feature", "dev-notes", "feature"],
    )
    remote, _ = _target_remote(out)
    monkeypatch.setattr(worktree_inventory, "_remote_read", remote)
    facts = {sha: {"merged_to_master": True, "behind_master": 0, "subject": "s",
                   "last_commit_unix": 1, "undecidable": None}}
    monkeypatch.setattr(worktree_inventory, "_branch_tip_facts", lambda d, s: facts.get(s))
    side = worktree_inventory.fetch_target_side(".")
    assert side["source"] == "observed"
    rows = side["worktrees"]
    by_path = {r["path"].rsplit("/", 1)[-1]: r for r in rows}
    assert by_path["a"]["branch"] == "feature/a" and by_path["a"]["detached"] is False
    assert by_path["master-t2-1"]["detached"] is True and by_path["master-t2-1"]["locked"] is True
    assert by_path["stale"]["prunable"] is True
    # 非注册目录：`dev-notes` / `feature` 各一行（重复名去重）
    assert "dev-notes" in by_path and by_path["dev-notes"]["registered"] is False
    assert "feature" in by_path and by_path["feature"]["registered"] is False
    assert sum(1 for r in rows if not r["registered"]) == 2
    # 路径前缀与注册树一致（不混用 `~` 与绝对路径）
    assert by_path["dev-notes"]["path"].startswith("/root/.andops/worktrees/proj/")
    assert side["summary"] == {"attached": 1, "detached": 2, "unregistered": 2, "undecidable": 0}
    assert side["branches"][0]["worktree_attached"] is True


def test_target_side_repo_probe_new_root_and_stash_root(monkeypatch):
    """F-187：repo 探测覆盖新旧根，命中新根后面板只取新根；stash 面仍走 D-47 单一根。"""
    captured = []

    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")

    def fake_remote(host, user, script):
        captured.append(script)
        if worktree_inventory.REPO_MARK in script:
            return 0, _probe_line(), ""
        return 0, _panel_out(), ""

    monkeypatch.setattr(worktree_inventory, "_remote_read", fake_remote)
    monkeypatch.setattr(worktree_inventory, "_branch_tip_facts", lambda d, s: None)

    worktree_inventory.fetch_target_side(".")
    assert "~/.aindops/repos/proj.git" in captured[0]
    assert "~/.andops/repos/proj.git" in captured[0]
    assert "~/.aindops/repos/proj.git" in captured[1]
    assert "~/.andops" not in captured[1]

    worktree_inventory.fetch_target_stashes(".")
    assert "~/.aindops/repos/proj.git" in captured[-1]
    assert "~/.andops" not in captured[-1]


def _target_side(monkeypatch, panel, probe=None, probe_rc=0):
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    remote, calls = _target_remote(panel, probe=probe, probe_rc=probe_rc)
    monkeypatch.setattr(worktree_inventory, "_remote_read", remote)
    monkeypatch.setattr(worktree_inventory, "_branch_tip_facts", lambda d, s: None)
    return worktree_inventory.fetch_target_side("."), calls


def test_target_repo_missing_with_ssh_ok(monkeypatch):
    """repo 不存在但 ssh rc=0 -> unobserved:repo-not-found（[禁止] 空集冒充）。"""
    side, _ = _target_side(monkeypatch, _panel_out(), probe="")
    assert side["source"] == "unobserved:repo-not-found"
    assert side["branches"] is None and side["worktrees"] is None and side["summary"] is None


def test_target_refs_rc_failure_is_partial_and_not_empty(monkeypatch):
    """git 段失败但末段 echo 成功（复现现行 bug）-> refs 面 None + partial，不再产出 branches=[]。"""
    panel = _panel_out(refs=["feature/a|" + "a" * 40], refs_rc=1)
    side, _ = _target_side(monkeypatch, panel)
    assert side["source"] == "partial:refs"
    assert side["branches"] is None
    assert side["faces"]["refs"]["reason"] == "rc=1"
    assert side["worktrees"] is not None


def test_target_worktrees_rc_failure_is_partial(monkeypatch):
    """worktree 段失败 -> worktrees/summary None，refs 面照常。"""
    panel = _panel_out(refs=["feature/a|" + "a" * 40], wt_rc=1)
    side, _ = _target_side(monkeypatch, panel)
    assert side["source"] == "partial:worktrees"
    assert side["worktrees"] is None and side["summary"] is None
    assert side["branches"] and side["branches"][0]["worktree_attached"] is None


def test_target_repo_probe_hits_new_root_then_old_root(monkeypatch):
    """旧根命中：probe 留痕 root/worktrees_root，worktrees 前缀随命中根。"""
    for root in ("~/.aindops", "~/.andops"):
        side, _ = _target_side(
            monkeypatch,
            _panel_out(wt=["worktree " + root + "/worktrees/proj/x", "HEAD " + "a" * 40, "detached"]),
            probe=_probe_line(root=root),
        )
        assert side["source"] == "observed"
        assert side["probe"]["root"] == root
        assert side["probe"]["worktrees_root"] == root + "/worktrees/proj"
        assert side["worktrees"][0]["path"].startswith(root + "/worktrees/proj/")


def test_fetch_target_side_unobserved_and_ls_missing(monkeypatch):
    """未观测 -> None（[禁止] 空集冒充）；`ls` 面板缺失 -> unregistered 未观测。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords", lambda d: (None, "active-missing"))
    side = worktree_inventory.fetch_target_side(".")
    assert side["source"] == "unobserved:active-missing"
    assert side["branches"] is None and side["worktrees"] is None and side["summary"] is None

    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    out = _panel_out(
        wt=["worktree /root/.andops/worktrees/proj/x", "HEAD " + "d" * 40, "detached"],
        ls_rc=1,
    )
    remote, _ = _target_remote(out)
    monkeypatch.setattr(worktree_inventory, "_remote_read", remote)
    side = worktree_inventory.fetch_target_side(".")
    assert side["source"] == "partial:ls"
    assert side["summary"]["unregistered"] is None  # ls 子面未观测，[禁止] 记 0
    assert any(r["undecidable"] == "ls-unavailable" for r in side["worktrees"])


def test_fetch_target_stashes_rows_and_tri_state(monkeypatch):
    """目标机 stash 面：行含 machine/source；restorable 远端三态（不可判不得判可还原）。"""
    monkeypatch.setattr(worktree_inventory, "_machine_coords",
                        lambda d: ({"machine": "m101", "host": "h", "ssh_user": "u"}, None))
    monkeypatch.setattr(worktree_inventory, "_project_namespace", lambda d: "proj")
    sha0, sha1 = "a" * 40, "b" * 40
    out = "\n".join([
        worktree_inventory.STASH_MARK,
        "stash@{0}|" + sha0 + "|On master: 保全 A",
        "stash@{1}|" + sha1 + "|On master: 保全 B",
        worktree_inventory.STASH_REACH_MARK,
        "blob-keep commit-y",
        worktree_inventory.STASH_DETAIL_MARK,
        "#REF stash@{0}",
        "#FILE keep.txt|blob-keep",
        "#FILE lost.txt|blob-lost",
        "#REF stash@{1}",
        "#FILE odd.txt|-",
    ])
    monkeypatch.setattr(worktree_inventory, "_remote_read", lambda *a, **k: (0, out, ""))
    rows, source = worktree_inventory.fetch_target_stashes(".")
    assert source == "observed"
    assert {r["machine"] for r in rows} == {"m101"}
    assert all(r["source"] == "target" for r in rows)
    r0 = next(r for r in rows if r["ref"] == "stash@{0}")
    assert r0["restorable"] is False and r0["unreachable_files"] == ["lost.txt"]
    r1 = next(r for r in rows if r["ref"] == "stash@{1}")
    assert r1["restorable"] is None and r1["undecidable"] == "blob-unresolved"


def test_fetch_stashes_dual_source_and_failure(monkeypatch):
    """双源：本地成功时目标机未观测不连坐；两侧均未观测才置 None。"""
    local_row = {"ref": "stash@{0}", "machine": "local", "source": "local", "restorable": True}
    target_row = {"ref": "stash@{0}", "machine": "zzz", "source": "target", "restorable": True}
    monkeypatch.setattr(worktree_inventory, "_fetch_local_stashes",
                        lambda d, reachable=None: ([local_row], "git"))
    monkeypatch.setattr(worktree_inventory, "fetch_target_stashes",
                        lambda d: ([target_row], "observed"))
    rows, sources = worktree_inventory.fetch_stashes(".")
    assert sources == {"local": "git", "target": "observed"}
    assert [r["machine"] for r in rows] == ["local", "zzz"]  # machine 稳定排序

    monkeypatch.setattr(worktree_inventory, "fetch_target_stashes",
                        lambda d: (None, "unobserved:ssh-failed:timeout"))
    rows, sources = worktree_inventory.fetch_stashes(".")
    assert sources == {"local": "git", "target": "unobserved:ssh-failed:timeout"}
    assert rows and all(r["machine"] == "local" for r in rows)  # 本地结果不丢

    monkeypatch.setattr(worktree_inventory, "_fetch_local_stashes",
                        lambda d, reachable=None: (None, "unobserved:dir-missing"))
    rows, sources = worktree_inventory.fetch_stashes(".")
    assert rows is None  # 两侧均未观测 -> null，[禁止] 空集冒充

def test_resolve_executable_uses_which(monkeypatch):
    """外部命令名经 which 解析（Windows .CMD 由 which 处理）；解析失败记 unresolved。"""
    monkeypatch.setattr(worktree_inventory, "_BIN_CACHE", {})
    monkeypatch.setattr(
        worktree_inventory.shutil, "which",
        lambda name: r"D:\Program Files\nodejs\openspec.CMD" if name == "openspec" else None,
    )
    path, reason = worktree_inventory.resolve_executable("openspec")
    assert path == r"D:\Program Files\nodejs\openspec.CMD" and reason is None
    path, reason = worktree_inventory.resolve_executable("no-such-bin-xyz")
    assert path is None and reason == "unresolved:no-such-bin-xyz"


def test_run_uses_resolved_path_and_fails_closed(monkeypatch):
    """run 先解析 cmd[0]；解析失败 -> 127 + unresolved，[禁止] 调子进程。"""
    monkeypatch.setattr(worktree_inventory, "resolve_executable",
                        lambda name: ("C:/bin/tool.CMD", None))
    captured = {}

    class _Done:
        returncode = 0
        stdout = "{}"
        stderr = ""

    def fake_run(argv, **kwargs):
        captured["argv"] = argv
        return _Done()

    monkeypatch.setattr(worktree_inventory.subprocess, "run", fake_run)
    assert worktree_inventory.run(["tool", "arg"])[0] == 0
    assert captured["argv"][0] == "C:/bin/tool.CMD"

    monkeypatch.setattr(worktree_inventory, "resolve_executable",
                        lambda name: (None, "unresolved:" + name))
    called = []
    monkeypatch.setattr(worktree_inventory.subprocess, "run", lambda *a, **k: called.append(1))
    code, out, err = worktree_inventory.run(["openspec"])
    assert (code, out, err) == (127, "", "unresolved:openspec")
    assert called == []


def test_fetch_changes_unresolved_is_degraded_not_empty(monkeypatch):
    """解析失败 -> ([], "unresolved:openspec")，[禁止] 记为 cli（真无 change）。"""
    monkeypatch.setattr(worktree_inventory, "run", lambda cmd: (127, "", "unresolved:openspec"))
    changes, source = worktree_inventory.fetch_changes()
    assert changes == [] and source == "unresolved:openspec"


def test_build_inventory_emits_data_plane(monkeypatch):
    """盘点输出 data_plane：changes 源退化时三态为 degraded 且 allow 拒判。"""
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "unresolved:openspec"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(worktree_inventory.dsh_source, "project_session_dirs",
                        lambda d: ({Path("D:/proj"): "D:/repo"}, None))
    monkeypatch.setattr(worktree_inventory.dsh_sessions, "scan",
                        lambda dirs, project_root=None: ([], [], [], {"attribution": "ok"}))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["data_plane"]["changes"]["status"] == "degraded:unresolved:openspec"
    assert inv["data_plane"]["sessions"]["status"] == "ok"
    assert inv["data_plane"]["attribution"]["status"] == "ok"
    import data_plane
    assert data_plane.allow(inv)[0] is False


# ---------- 范围过滤参数面（F-D24 / change scope-aind-shard-inventory-output 2.x） ----------

import json  # noqa: E402
import pytest  # noqa: E402


def test_filter_spec_none_when_no_filter_args():
    """无任何过滤参数 -> None（沿用全量形态）。"""
    assert worktree_inventory.build_filter_spec(None, None, None) is None
    assert worktree_inventory.build_filter_spec("", [], "") is None


def test_filter_spec_only_accepts_closed_set():
    """--only 多类型（逗号分隔，允许空白）解析为闭集成员清单。"""
    spec = worktree_inventory.build_filter_spec("changes, sessions", None, None)
    assert spec["only"] == ["changes", "sessions"]
    assert spec["item"] == []
    assert spec["since"] is None


def test_filter_spec_only_rejects_unknown_type():
    """闭集外 type 一律参数错误（[禁止] 静默忽略）。"""
    with pytest.raises(worktree_inventory.FilterArgError) as ei:
        worktree_inventory.build_filter_spec("changes,unknown_type", None, None)
    assert "unknown_type" in str(ei.value)


def test_filter_spec_item_repeated_and_leftmost_colon():
    """--item 可重复点名；以最左 ':' 切分，id 内含 ':' 归 id 侧。"""
    spec = worktree_inventory.build_filter_spec(
        None, ["git_worktrees:D:/repo/a", "feature_branches:feature:x"], None
    )
    assert spec["item"] == [
        {"type": "git_worktrees", "id": "D:/repo/a"},
        {"type": "feature_branches", "id": "feature:x"},
    ]


def test_filter_spec_item_rejects_unknown_type_and_empty_id():
    with pytest.raises(worktree_inventory.FilterArgError):
        worktree_inventory.build_filter_spec(None, ["nope:x"], None)
    with pytest.raises(worktree_inventory.FilterArgError):
        worktree_inventory.build_filter_spec(None, ["changes:"], None)


def test_filter_spec_since_positive_int():
    spec = worktree_inventory.build_filter_spec(None, None, "14")
    assert spec["since"] == 14


def test_filter_spec_since_rejects_non_positive_and_non_numeric():
    for bad in ("0", "-1", "abc", "1.5"):
        with pytest.raises(worktree_inventory.FilterArgError):
            worktree_inventory.build_filter_spec(None, None, bad)


def test_filter_spec_only_item_mutually_exclusive_on_same_type():
    """同一 type 下 --only 与 --item 并用即 rc=2（设计 D2）。"""
    with pytest.raises(worktree_inventory.FilterArgError) as ei:
        worktree_inventory.build_filter_spec("changes", ["changes:F-1"], None)
    assert "changes" in str(ei.value)


def test_filter_spec_only_item_allowed_on_disjoint_types():
    spec = worktree_inventory.build_filter_spec("sessions", ["changes:F-1"], None)
    assert spec["only"] == ["sessions"]
    assert spec["item"] == [{"type": "changes", "id": "F-1"}]


def test_filter_spec_item_rejects_type_without_anchor():
    """无对象锚点的类型（target_branch_summary / db_probe）不可点名。"""
    with pytest.raises(worktree_inventory.FilterArgError) as ei:
        worktree_inventory.build_filter_spec(None, ["db_probe:x"], None)
    assert "锚点" in str(ei.value)


def test_filter_spec_since_on_types_without_activity_anchor_is_accepted():
    """无活跃锚类型不阻断解析：--since 在这些面上保守保留（设计 D3，[禁止] 排除）。"""
    spec = worktree_inventory.build_filter_spec("stashes,db_probe", None, "3")
    assert spec["since"] == 3 and spec["only"] == ["stashes", "db_probe"]


# ---------- 投影语义（2.3） ----------

def _mini_inventory():
    """手工构造的最小盘点结果：覆盖活跃锚三形态（ms / 秒字符串 / last_activity.unix / 缺失）。"""
    import time
    now = int(time.time())
    return {
        "projectID": "p", "master_dir": "D:/repo",
        "changes_source": "cli", "session_source": "db", "worktree_source": "db",
        "source_reasons": {},
        "data_plane": {"changes": {"status": "ok"}, "sessions": {"status": "ok"}},
        "db_probe": {"opencode_version": "1.0", "tables": ["session_v2"], "queries": []},
        "changes": [
            {"name": "F-1", "status": "in-progress"},
            {"name": "F-2", "status": "complete"},
        ],
        "changes_registry": [
            {"name": "F-1", "last_activity": {"unix": now - 2 * 86400}},
            {"name": "F-2", "last_activity": {"unix": None}},
        ],
        "sessions": [
            {"id": "s1", "title": "t1", "directory": "D:/repo", "time_idle": now * 1000, "category": "master"},
            {"id": "s2", "title": "t2", "directory": "D:/wt/a",
             "time_idle": (now - 30 * 86400) * 1000, "category": "attached"},
            {"id": "s3", "title": "t3", "directory": "", "time_idle": None, "category": "orphan"},
        ],
        "archived_sessions": [
            {"id": "s4", "mtime_unix": now - 86400},
            {"id": "s5", "mtime_unix": now - 20 * 86400},
        ],
        "git_worktrees": [
            {"directory": "D:/repo", "branch": "master", "is_master": True},
            {"directory": "D:/wt/a", "branch": "feature/a", "is_master": False},
        ],
        "feature_branches": [
            {"name": "feature/a", "committerdate_unix": str(now - 3 * 86400)},
            {"name": "feature/b", "committerdate_unix": str(now - 40 * 86400)},
        ],
        "target_branches": [
            {"name": "feature/a", "worktree_attached": False, "merged_to_master": True},
            {"name": "feature/b", "worktree_attached": False, "merged_to_master": False},
        ],
        "target_branch_summary": {"attached": 0, "orphan_merged": 1, "orphan_unmerged": 1, "undecidable": 0},
        "stashes": [{"ref": "stash@{0}", "restorable": True}],
        "worktrees_api": [{"directory": "D:/repo", "strategy": "x"}],
        "orphan_records": [],
        "unregistered_worktrees": [{"directory": "D:/wt/b", "branch": "feature/b", "head": "abc"}],
        "correlations": {
            "change_to_branch": [
                {"change": "F-1", "status": "in-progress", "branch": "feature/a"},
                {"change": "F-2", "status": "complete", "branch": "feature/b"},
            ],
            "branch_to_worktree": [{"branch": "feature/a", "directory": "D:/wt/a"}],
            "worktree_to_session": [
                {"directory": "D:/wt/a", "session_id": "s2", "title": "t2", "time_idle": 1, "session_count": 1}
            ],
            "orphans": {"branches": ["feature/b"], "worktrees": ["D:/wt/b"], "sessions": ["s3"]},
        },
    }


def test_apply_filter_only_keeps_selected_faces_and_counts_excluded():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("changes", None, None)
    out, faces, missing = worktree_inventory.apply_filter(inv, spec)
    assert list(out["changes"]) == inv["changes"]
    assert "sessions" not in out and "git_worktrees" not in out
    assert faces["sessions"]["excluded"] == 3
    assert missing == []


def test_apply_filter_item_picks_object_and_reports_missing():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec(None, ["changes:F-1", "changes:F-9"], None)
    out, faces, missing = worktree_inventory.apply_filter(inv, spec)
    assert [c["name"] for c in out["changes"]] == ["F-1"]
    assert missing == ["changes:F-9"]


def test_apply_filter_since_keeps_recent_excludes_old_and_conserves_unverifiable():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec(None, None, "7")
    out, faces, _ = worktree_inventory.apply_filter(inv, spec)
    assert [s["id"] for s in out["sessions"]] == ["s1", "s3"]        # s2 超期排除；s3 无活跃锚保守保留
    assert faces["sessions"] == {"kept": 2, "excluded": 1, "kept_unverifiable": 1}
    assert [a["id"] for a in out["archived_sessions"]] == ["s4"]
    assert faces["archived_sessions"]["excluded"] == 1
    # changes 活跃锚经 changes_registry 关联：F-1 近 2 天保留，F-2 锚缺失保守保留
    assert [c["name"] for c in out["changes"]] == ["F-1", "F-2"]
    assert faces["changes"]["kept_unverifiable"] == 1
    assert [b["name"] for b in out["feature_branches"]] == ["feature/a"]
    # 无活跃锚类型（stashes / worktrees_api）整体保守保留
    assert len(out["stashes"]) == 1 and faces["stashes"]["kept_unverifiable"] == 1


def test_apply_filter_since_never_excludes_type_without_activity_anchor():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("stashes,worktrees_api", None, "3")
    out, faces, _ = worktree_inventory.apply_filter(inv, spec)
    assert len(out["stashes"]) == 1 and len(out["worktrees_api"]) == 1


def test_apply_filter_correlations_shrink_by_endpoint():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("sessions", ["changes:F-2"], None)
    out, _, _ = worktree_inventory.apply_filter(inv, spec)
    rows = out["correlations"]["change_to_branch"]
    assert [r["change"] for r in rows] == ["F-2"]
    # feature_branches / git_worktrees 未入范围 -> 其整行端点全在视角外的关联消失；
    # worktree_to_session 的 session 端点在范围内（s2 未被 item 收窄）-> 行保留
    assert out["correlations"]["branch_to_worktree"] == []
    assert [r["session_id"] for r in out["correlations"]["worktree_to_session"]] == ["s2"]
    # 孤儿区按端点成员集重算：branches / worktrees 端点不在视角内 -> 清空；sessions 保留 s3
    assert out["correlations"]["orphans"]["branches"] == []
    assert out["correlations"]["orphans"]["worktrees"] == []
    assert out["correlations"]["orphans"]["sessions"] == ["s3"]


def test_apply_filter_target_branch_summary_follows_source():
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("target_branches", None, None)
    out, _, _ = worktree_inventory.apply_filter(inv, spec)
    assert [b["name"] for b in out["target_branches"]] == ["feature/a", "feature/b"]
    assert out["target_branch_summary"] == {"attached": 0, "orphan_merged": 1,
                                            "orphan_unmerged": 1, "undecidable": 0}
    # 源被排除时投影面一并省略
    out2, _, _ = worktree_inventory.apply_filter(inv, worktree_inventory.build_filter_spec("sessions", None, None))
    assert "target_branch_summary" not in out2 and "target_branches" not in out2


def test_apply_filter_db_probe_untouched_and_null_face_preserved():
    inv = _mini_inventory()
    inv["unregistered_worktrees"] = None
    spec = worktree_inventory.build_filter_spec("changes", None, None)
    out, _, _ = worktree_inventory.apply_filter(inv, spec)
    assert out["db_probe"] == inv["db_probe"]          # 诊断面过滤不触及
    assert "unregistered_worktrees" not in out         # 未入范围的 null 面省略
    out2, _, _ = worktree_inventory.apply_filter(inv, worktree_inventory.build_filter_spec(
        "changes,unregistered_worktrees", None, None))
    assert out2["unregistered_worktrees"] is None      # 入范围但不可得 -> 保持 null，[禁止] 记空集


# ---------- 分片输出（3.x） ----------

def _cli(monkeypatch, *args):
    """以迷你盘点结果跑 main()，规避真实数据源。"""
    monkeypatch.setattr(sys, "argv", ["worktree_inventory.py", *args])
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(worktree_inventory, "build_inventory",
                        lambda project, master_dir, opencode="", project_source=None: _mini_inventory())
    return worktree_inventory.main()


def test_write_shards_writes_index_and_object_files(tmp_path):
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("changes,sessions", None, None)
    out, faces, _ = worktree_inventory.apply_filter(inv, spec)
    out["filter"] = {"only": spec["only"], "faces": faces}
    summary = worktree_inventory.write_shards(out, str(tmp_path))
    assert (tmp_path / "inventory.json").is_file()
    assert (tmp_path / "objects" / "changes" / "F-1.json").is_file()
    assert (tmp_path / "objects" / "sessions" / "s1.json").is_file()
    assert summary["object_count"] == 2 + 3
    assert summary["output_dir"] == str(tmp_path)
    assert summary["faces"]["changes"]["kept"] == 2
    assert summary["filter"]["only"] == ["changes", "sessions"]
    # 索引文件内容 = 过滤后结果（含 filter 面）
    saved = json.loads((tmp_path / "inventory.json").read_text(encoding="utf-8"))
    assert saved["filter"]["faces"]["sessions"]["kept"] == 3


def test_write_shards_sanitizes_path_anchors(tmp_path):
    """路径型锚点（目录 / 分支）落盘时净化，[禁止] 用原值作文件名（防路径穿越）。"""
    inv = _mini_inventory()
    spec = worktree_inventory.build_filter_spec("git_worktrees", None, None)
    out, _, _ = worktree_inventory.apply_filter(inv, spec)
    worktree_inventory.write_shards(out, str(tmp_path))
    names = [p.name for p in (tmp_path / "objects" / "git_worktrees").iterdir()]
    assert names and all("/" not in n and ":" not in n and "\\" not in n for n in names)
    assert names == sorted(worktree_inventory.sanitize_anchor(w["directory"]) + ".json"
                           for w in out["git_worktrees"]) or len(names) == len(out["git_worktrees"])


def test_cli_without_output_dir_is_byte_identical(monkeypatch, capsys):
    """兼容锁：无 --output-dir（且无过滤）时 stdout 与现行全量形态逐字节一致。"""
    rc = _cli(monkeypatch, "--project", "p", "--master-dir", "D:/repo", "--json")
    got = capsys.readouterr().out
    assert rc == 0
    assert got == json.dumps(_mini_inventory(), ensure_ascii=False, indent=2) + "\n"


def test_cli_output_dir_prints_index_summary_only(monkeypatch, capsys, tmp_path):
    rc = _cli(monkeypatch, "--project", "p", "--master-dir", "D:/repo",
              "--only", "changes", "--output-dir", str(tmp_path), "--json")
    out = capsys.readouterr().out
    assert rc == 0
    summary = json.loads(out)
    assert set(summary) >= {"output_dir", "object_count", "faces"}
    assert summary["faces"]["changes"]["kept"] == 2
    assert summary["faces"]["sessions"]["kept"] == 0
    saved = json.loads((tmp_path / "inventory.json").read_text(encoding="utf-8"))
    assert "sessions" not in saved          # 未入范围的对象面被省略（data_plane 内的 sessions 源键不受影响）
    assert (tmp_path / "inventory.json").is_file()


def test_cli_item_miss_exits_2_with_reason(monkeypatch, capsys):
    rc = _cli(monkeypatch, "--project", "p", "--master-dir", "D:/repo", "--item", "changes:NOPE")
    err = capsys.readouterr().err
    assert rc == 2
    assert "changes:NOPE" in err and "未命中" in err


def test_cli_bad_filter_arg_exits_2(monkeypatch, capsys):
    rc = _cli(monkeypatch, "--project", "p", "--master-dir", "D:/repo", "--only", "bogus_type")
    err = capsys.readouterr().err
    assert rc == 2 and "bogus_type" in err
