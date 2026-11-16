#!/usr/bin/env python3
"""worktree_inventory.py 载体感知活跃字段单元测试（pytest）。

覆盖（可选键；None = 不可得，消费方按存疑处理）：
  - _epoch_seconds：毫秒 / 秒归一、垃圾输入、非正数
  - stale_days_of：向下取整、未来时间戳按 0、None 存疑
  - ref_committerdate：%ct 解析、git 失败 / 空输出 / 空 ref -> None
  - site_last_activity：max(session, branch) 取源标注、并列 session+branch、双缺 None
  - master_change_activity：master-registry / registered-uncommitted（stale_days=0 新生）
    / 目录缺失与 git 失败 -> 存疑（且目录缺失不外呼 git）
  - build_inventory 装配：三挂点各入位（site / branch / changes_registry）
  - 真实仓库冒烟：提交后 stale_days = 0；未提交登记 -> registered-uncommitted
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_inventory as wi  # noqa: E402


NOW = 1_800_000_000.0  # 固定盘点时刻（测试注入）


def test_epoch_seconds_normalizes_ms_and_junk():
    """毫秒（>= 1e11）折算秒；秒原样；垃圾 / 非正数 -> None。"""
    assert wi._epoch_seconds("1800000000000") == 1_800_000_000.0
    assert wi._epoch_seconds(1_800_000_000_000) == 1_800_000_000.0
    assert wi._epoch_seconds("1800000000") == 1_800_000_000.0
    assert wi._epoch_seconds(None) is None
    assert wi._epoch_seconds("not-a-time") is None
    assert wi._epoch_seconds(0) is None


def test_stale_days_floor_future_and_none(monkeypatch):
    """向下取整；不足一天为 0；未来时间戳按 0；None -> None。"""
    monkeypatch.setattr(wi, "_now", lambda: NOW)
    assert wi.stale_days_of(NOW - 3 * 86400) == 3
    assert wi.stale_days_of(NOW - 3 * 86400 - 100) == 3
    assert wi.stale_days_of(NOW - 100) == 0
    assert wi.stale_days_of(NOW + 86400) == 0
    assert wi.stale_days_of(None) is None


def test_ref_committerdate(monkeypatch):
    """%ct 解析为 unix 秒；git 失败 / 空输出（无提交）/ 空 ref -> None。"""
    def fake_git(dirpath, *args):
        assert args == ("log", "-1", "--format=%ct", "feature/x")
        return 0, "1800000000\n", ""

    monkeypatch.setattr(wi, "git", fake_git)
    assert wi.ref_committerdate("D:/repo", "feature/x") == 1_800_000_000.0

    monkeypatch.setattr(wi, "git", lambda d, *a: (128, "", "fatal"))
    assert wi.ref_committerdate("D:/repo", "feature/x") is None
    monkeypatch.setattr(wi, "git", lambda d, *a: (0, "", ""))
    assert wi.ref_committerdate("D:/repo", "feature/x") is None
    assert wi.ref_committerdate("D:/repo", "") is None


def test_site_last_activity_max_tie_and_none():
    """现场型 = max(会话, 分支)；source 标注胜出源；双缺 -> None（存疑）。"""
    # 会话较新 -> session
    la = wi.site_last_activity([NOW - 100], NOW - 86400)
    assert la["source"] == "session" and la["unix"] == NOW - 100
    # 分支较新 -> branch
    la = wi.site_last_activity([NOW - 86400], NOW - 100)
    assert la["source"] == "branch" and la["unix"] == NOW - 100
    # 并列 -> session+branch
    la = wi.site_last_activity([NOW - 100], NOW - 100)
    assert la["source"] == "session+branch"
    # 会话列表中的 None 被忽略；仅有分支 -> branch
    assert wi.site_last_activity([None], NOW - 100)["source"] == "branch"
    # 双缺 -> None（存疑）
    assert wi.site_last_activity([None], None) is None
    assert wi.site_last_activity([], None) is None


def test_master_change_activity_states(tmp_path, monkeypatch):
    """三态：master-registry / registered-uncommitted（新生 stale 0）/ 存疑。"""
    monkeypatch.setattr(wi, "_now", lambda: NOW)
    (tmp_path / "openspec" / "changes" / "foo").mkdir(parents=True)

    # 目录实有且有提交 -> master-registry
    monkeypatch.setattr(wi, "git", lambda d, *a: (0, "1800000000\n", ""))
    la, sd = wi.master_change_activity(str(tmp_path), "foo", now=NOW)
    assert la == {"unix": 1_800_000_000.0, "iso": la["iso"],
                  "source": "master-registry"}
    assert sd == int((NOW - 1_800_000_000.0) // 86400)

    # 目录实有但无提交 -> registered-uncommitted，stale_days = 0（视为新生）
    monkeypatch.setattr(wi, "git", lambda d, *a: (0, "", ""))
    la, sd = wi.master_change_activity(str(tmp_path), "foo", now=NOW)
    assert la == {"unix": None, "iso": None, "source": "registered-uncommitted"}
    assert sd == 0

    # git 失败 -> 存疑
    monkeypatch.setattr(wi, "git", lambda d, *a: (128, "", "fatal"))
    assert wi.master_change_activity(str(tmp_path), "foo", now=NOW) == (None, None)

    # 目录不存在 / 名为空 -> 存疑，且不外呼 git
    def boom(*a, **k):
        raise AssertionError("目录缺失时不应外呼 git")

    monkeypatch.setattr(wi, "git", boom)
    assert wi.master_change_activity(str(tmp_path), "no-such", now=NOW) == (None, None)
    assert wi.master_change_activity(str(tmp_path), "", now=NOW) == (None, None)


def test_parse_tasks_md_counts():
    """勾选计数与 openspec 口径一致：x/X + 任意间距算 done；畸形与编号行不计。"""
    text = "\n".join([
        "# Tasks",
        "",
        "- [x] done lowercase",
        "- [X] done uppercase",
        "-   [ x ] spacing tolerant",
        "-[x] no space after bullet",
        "- [ ] pending",
        "* [ ] star bullet pending",
        "- [q] malformed ignored",
        "1. [x] numbered ignored",
        "plain text",
    ])
    assert wi.parse_tasks_md(text) == {"total": 6, "done": 4, "incomplete": 2}
    assert wi.parse_tasks_md("") == {"total": 0, "done": 0, "incomplete": 0}
    assert wi.parse_tasks_md(None) == {"total": 0, "done": 0, "incomplete": 0}


def test_branch_change_tasks_three_states(monkeypatch):
    """三态：有副本解析计数 / 分支缺文件 / 读取失败（存疑）；空分支 -> None。"""
    path = "openspec/changes/foo/tasks.md"

    def make_git(ls_tree_code, ls_tree_out, show_code, show_out):
        def fake_git(dirpath, *args):
            assert args[1:] == ("--name-only", "feature/foo", "--", path) \
                or args == ("show", f"feature/foo:{path}")
            if args[0] == "ls-tree":
                return ls_tree_code, ls_tree_out, ""
            if args[0] == "show":
                return show_code, show_out, ""
            raise AssertionError(f"意外命令: {args}")

        return fake_git

    # 有副本 -> 解析计数
    monkeypatch.setattr(wi, "git", make_git(0, path + "\n", 0, "- [x] a\n- [ ] b\n"))
    assert wi.branch_change_tasks("D:/repo", "feature/foo", "foo") == {
        "total": 2, "done": 1, "incomplete": 1, "source": "branch-tasks-md",
    }

    # 分支实有、路径不在树上 -> branch-file-missing（计数 None，非「无任务」）
    monkeypatch.setattr(wi, "git", make_git(0, "", 1, ""))
    assert wi.branch_change_tasks("D:/repo", "feature/foo", "foo") == {
        "total": None, "done": None, "incomplete": None,
        "source": "branch-file-missing",
    }

    # ls-tree 失败（分支无效等）-> branch-tasks-failed（存疑）
    monkeypatch.setattr(wi, "git", make_git(128, "", 1, ""))
    assert wi.branch_change_tasks("D:/repo", "feature/foo", "foo") == {
        "total": None, "done": None, "incomplete": None,
        "source": "branch-tasks-failed",
    }

    # ls-tree 实有但 show 失败 -> branch-tasks-failed（存疑）
    monkeypatch.setattr(wi, "git", make_git(0, path + "\n", 128, ""))
    assert wi.branch_change_tasks("D:/repo", "feature/foo", "foo")["source"] == \
        "branch-tasks-failed"

    # 无关联分支 -> None（不做 B 形态读取，也不外呼）
    assert wi.branch_change_tasks("D:/repo", None, "foo") is None
    assert wi.branch_change_tasks("D:/repo", "feature/foo", "") is None


def test_build_inventory_attaches_activity_fields(tmp_path, monkeypatch):
    """装配：三挂点各入位——site（max 会话/分支）、branch、changes_registry。"""
    monkeypatch.setattr(wi, "_now", lambda: NOW)
    wt_main = tmp_path / "main"
    wt_ft = tmp_path / "ft"
    for d in (wt_main, wt_ft):
        d.mkdir()
    git_worktrees = [
        # fetch_git_worktrees 产出的 directory 已归一化为正斜杠，stub 保持同构
        {"directory": str(wt_main).replace("\\", "/"), "head": "m" * 40, "branch": "master"},
        {"directory": str(wt_ft).replace("\\", "/"), "head": "f" * 40, "branch": "feature/x"},
    ]
    sessions = [
        # 毫秒时间戳：1.8e9 秒（= NOW，较新）落在 ft；1.7e9 秒落在 main
        # （会话形状同 API：location.directory / time.updated）
        {"id": "s1", "location": {"directory": str(wt_ft)},
         "time": {"updated": 1_800_000_000_000}},
        {"id": "s2", "location": {"directory": str(wt_main)},
         "time": {"updated": 1_700_000_000_000}},
    ]
    monkeypatch.setattr(wi, "fetch_changes", lambda *a, **k:
                        ([{"name": "x", "status": "in-progress"},
                          {"name": "nobranch", "status": "in-progress"}], "cli"))
    monkeypatch.setattr(wi, "fetch_sessions", lambda *a, **k: (sessions, "api"))
    monkeypatch.setattr(wi, "fetch_worktrees_api", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(wi, "fetch_git_worktrees", lambda *a, **k: git_worktrees)
    monkeypatch.setattr(wi, "fetch_feature_branches", lambda *a, **k: [
        {"name": "feature/x", "committerdate_unix": "1700000000",
         "committerdate_iso": "2023-11-14"},
    ])
    monkeypatch.setattr(wi, "probe_worktree_state",
                        lambda *a, **k: {"dirty": False, "in_merge": False})
    monkeypatch.setattr(wi, "merged_into_master", lambda *a, **k: False)
    monkeypatch.setattr(wi, "ahead_behind", lambda *a, **k: {"behind": 0, "ahead": 0})
    monkeypatch.setattr(wi, "commit_subjects", lambda *a, **k: [])
    monkeypatch.setattr(wi, "origin_counterpart", lambda *a, **k: None)
    monkeypatch.setattr(wi, "worktree_change_tasks", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "branch_touched_changes", lambda *a, **k: set())

    def fake_ref_date(d, ref):
        return 1_700_000_000.0 if ref == "master" else 1_790_000_000.0

    monkeypatch.setattr(wi, "ref_committerdate", fake_ref_date)
    monkeypatch.setattr(wi, "master_change_activity",
                        lambda d, name, now=None:
                        ({"unix": 1_750_000_000.0, "iso": "x",
                          "source": "master-registry"}, 5))
    # B 形态分支侧进度：change "x" 命名匹配 feature/x -> 读分支；"nobranch" -> None
    monkeypatch.setattr(wi, "branch_change_tasks",
                        lambda d, branch, name:
                        ({"total": 13, "done": 1, "incomplete": 12,
                          "source": "branch-tasks-md"} if branch == "feature/x" else None))

    inv = wi.build_inventory("proj", str(wt_main))
    main, ft = inv["git_worktrees"]
    # ft 站点：会话 1.8e9 > 分支 1.79e9 -> session 胜出，stale = 0
    assert ft["last_activity"]["source"] == "session"
    assert ft["last_activity"]["unix"] == 1_800_000_000.0
    assert ft["stale_days"] == 0
    # main 站点：会话 1.7e9 与分支 1.7e9 并列 -> session+branch
    assert main["last_activity"]["source"] == "session+branch"
    assert main["stale_days"] == int((NOW - 1_700_000_000.0) // 86400)
    # 分支挂点：per-branch = committerdate
    b = inv["feature_branches"][0]
    assert b["last_activity"] == {
        "unix": 1_700_000_000.0, "iso": b["last_activity"]["iso"], "source": "branch",
    }
    assert b["stale_days"] == int((NOW - 1_700_000_000.0) // 86400)
    # change 挂点：changes_registry（顶层新键，per-change 行 = 活跃 + B 形态分支进度）
    assert inv["changes_registry"] == [
        {"name": "x",
         "last_activity": {"unix": 1_750_000_000.0, "iso": "x",
                           "source": "master-registry"},
         "stale_days": 5,
         "branch_tasks": {"total": 13, "done": 1, "incomplete": 12,
                          "source": "branch-tasks-md"}},
        {"name": "nobranch",
         "last_activity": {"unix": 1_750_000_000.0, "iso": "x",
                           "source": "master-registry"},
         "stale_days": 5,
         "branch_tasks": None},
    ]


def test_build_inventory_registry_doubtful_when_dir_missing(tmp_path, monkeypatch):
    """change 目录不在 master -> registry 行记 None（存疑），不外呼 git。"""
    monkeypatch.setattr(wi, "_now", lambda: NOW)
    monkeypatch.setattr(wi, "fetch_changes", lambda *a, **k:
                        ([{"name": "ghost", "status": "in-progress"}], "cli"))
    monkeypatch.setattr(wi, "fetch_sessions", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "fetch_worktrees_api", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(wi, "fetch_git_worktrees", lambda *a, **k: [])
    monkeypatch.setattr(wi, "fetch_feature_branches", lambda *a, **k: [])
    # 只读增量面（change closeout-residue-surface）：置未观测，使本用例仍只验证
    # 「registry 路径不外呼 git」
    monkeypatch.setattr(wi, "fetch_target_branches", lambda *a, **k: (None, "unobserved:test"))
    monkeypatch.setattr(wi, "fetch_stashes", lambda *a, **k: (None, "unobserved:test"))

    def boom(*a, **k):
        raise AssertionError("目录缺失时不应外呼 git")

    monkeypatch.setattr(wi, "git", boom)
    inv = wi.build_inventory("proj", str(tmp_path))
    assert inv["changes_registry"] == [
        {"name": "ghost", "last_activity": None, "stale_days": None,
         "branch_tasks": None},
    ]


# ---- 真实仓库冒烟 ----

def _run_git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )


def test_real_repo_activity_smoke(tmp_path):
    """真实仓库：提交后 stale_days = 0；未提交登记 -> registered-uncommitted。"""
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True, capture_output=True)
    _run_git(tmp_path, "config", "user.email", "t@example.com")
    _run_git(tmp_path, "config", "user.name", "t")
    (tmp_path / "f.txt").write_text("x", encoding="utf-8")
    _run_git(tmp_path, "add", "-A")
    _run_git(tmp_path, "commit", "-q", "-m", "init")
    _run_git(tmp_path, "branch", "-M", "master")

    unix = wi.ref_committerdate(str(tmp_path), "master")
    assert unix is not None and unix > 0
    assert wi.stale_days_of(unix) == 0

    # 目录实有、无任何提交触及 -> registered-uncommitted（新生，恒活跃）
    (tmp_path / "openspec" / "changes" / "fresh").mkdir(parents=True)
    la, sd = wi.master_change_activity(str(tmp_path), "fresh")
    assert la == {"unix": None, "iso": None, "source": "registered-uncommitted"}
    assert sd == 0

