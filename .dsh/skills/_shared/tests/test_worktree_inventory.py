#!/usr/bin/env python3
"""worktree_inventory.py 关联逻辑单元测试（pytest）。

覆盖 `change_to_branch` 的「命名匹配 ∪ diff 派生」补充：一分支多 change（搭车）时，
非命名匹配的 change 也能被关联到其携带分支。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_inventory  # noqa: E402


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
        lambda dirs: ([], [], {"source": "dsh-projcache", "projection": "cache-miss"}),
    )
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["session_source"] == "dsh"
    assert inv["idle_source"] == "file-mtime"
    assert inv["worktree_source"] == "git"
    assert inv["unregistered_worktrees"] is None
    assert "dsh-projcache" in inv["source_reasons"]["sessions"]


def test_capability_na_and_read_failure(monkeypatch):
    """能力登记表消费：写 / 注册表能力缺失 -> N/A；读能力存在但失败 -> 红（fail-closed）。"""
    # 1) DSH：无宿主 worktree 注册表（写能力缺失）-> unregistered_worktrees=null，不构造空表差集
    monkeypatch.setattr(worktree_inventory, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(worktree_inventory.dsh_source, "detect_host", lambda d: "dsh")
    monkeypatch.setattr(
        worktree_inventory.dsh_source, "project_session_dirs",
        lambda d: ({Path("D:/proj"): "D:/repo"}, None),
    )
    monkeypatch.setattr(worktree_inventory.dsh_sessions, "scan", lambda dirs: ([], [], {}))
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
    out = "\n".join([
        worktree_inventory.REFS_MARK,
        "feature/a|" + sha_a,
        "feature/b|" + sha_b,
        "feature/c|" + sha_c,
        worktree_inventory.WT_MARK,
        "worktree /w/a", "HEAD " + sha_a, "branch refs/heads/feature/a", "",
    ])
    monkeypatch.setattr(worktree_inventory, "_remote_read", lambda *a, **k: (0, out, ""))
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
    out = "\n".join([
        worktree_inventory.REFS_MARK,
        "feature/lost|" + "d" * 40,
        worktree_inventory.WT_MARK,
    ])
    monkeypatch.setattr(worktree_inventory, "_remote_read", lambda *a, **k: (0, out, ""))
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
        if args[:1] == ("show",):
            ref = args[2]
            return 0, ("M\tkeep.txt\n" if ref.endswith("0}") else "M\tlost.txt\n"), ""
        if args[:1] == ("rev-parse",):
            return 0, "blob-keep" if "0}" in args[1] or "keep" in args[1] else "blob-lost", ""
        if args[:2] == ("rev-list", "--objects"):
            return 0, "blob-keep commit-x", ""
        return 0, "", ""

    monkeypatch.setattr(worktree_inventory, "git", fake_git)
    rows, source = worktree_inventory.fetch_stashes(str(tmp_path))
    assert source == "git"
    assert [r["ref"] for r in rows] == ["stash@{0}", "stash@{1}"]
    assert rows[0]["restorable"] is True and rows[0]["unreachable_files"] == []
    assert rows[1]["restorable"] is False and rows[1]["unreachable_files"] == ["lost.txt"]
    assert rows[0]["base_branch"] == "master"


def test_fetch_stashes_unobserved_not_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(worktree_inventory, "git", lambda *a, **k: (128, "", "not a git repository"))
    rows, source = worktree_inventory.fetch_stashes(str(tmp_path))
    assert rows is None
    assert source.startswith("unobserved:git-failed:")


def test_fetch_stashes_dir_missing_no_git_call(monkeypatch):
    """目录缺失时不外呼 git（记 unobserved:dir-missing）。"""
    def boom(*a, **k):
        raise AssertionError("不应外呼 git")

    monkeypatch.setattr(worktree_inventory, "git", boom)
    rows, source = worktree_inventory.fetch_stashes("/nonexistent-dir-xyz")
    assert rows is None
    assert source == "unobserved:dir-missing"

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
                        lambda dirs: ([], [], {"attribution": "ok"}))
    monkeypatch.setattr(worktree_inventory, "fetch_git_worktrees", lambda d: [])
    monkeypatch.setattr(worktree_inventory, "fetch_feature_branches", lambda d: [])
    inv = worktree_inventory.build_inventory("", "D:/repo")
    assert inv["data_plane"]["changes"]["status"] == "degraded:unresolved:openspec"
    assert inv["data_plane"]["sessions"]["status"] == "ok"
    assert inv["data_plane"]["attribution"]["status"] == "ok"
    import data_plane
    assert data_plane.allow(inv)[0] is False
