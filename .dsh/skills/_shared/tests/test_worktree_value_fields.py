#!/usr/bin/env python3
"""worktree_inventory.py 价值盘点扩展字段单元测试（pytest）。

覆盖（可选键；None = 不可得，消费方按存疑处理）：
  - ahead_behind：`--left-right --count` 解析（behind = base 独有 / ahead = ref 独有）、失败 -> None
  - commit_subjects：`%H%x1f%s` 解析、空区间 [] 与失败 None 区分
  - origin_counterpart：`origin/<branch>` 存在性探测、无分支 -> None
  - worktree_change_tasks：statuses -> 排序清单 + incomplete、来源标记、目录缺失
  - build_inventory 装配：git_worktrees / feature_branches 携带可选键；detached 以 head sha 充当 ref
  - 真实仓库冒烟：领先计数、提交主题、origin 推送差距（未推分支无 origin 同名 ref）
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_branch_changes as wbc  # noqa: E402
import worktree_inventory as wi  # noqa: E402


def test_ahead_behind_parses_left_right(monkeypatch):
    """behind = base 独有（左），ahead = ref 独有（右）。"""
    def fake_git(dirpath, *args):
        assert dirpath == "D:/repo"
        assert args == ("rev-list", "--left-right", "--count", "master...feature/x")
        return 0, "2\t3\n", ""

    monkeypatch.setattr(wi, "git", fake_git)
    assert wi.ahead_behind("D:/repo", "master", "feature/x") == {"behind": 2, "ahead": 3}


def test_ahead_behind_failure_or_empty_ref_returns_none(monkeypatch):
    """git 失败 / ref 为空 -> None（不可得，非 0）。"""
    monkeypatch.setattr(wi, "git", lambda *a, **k: (128, "", "fatal"))
    assert wi.ahead_behind("D:/repo", "master", "feature/x") is None
    assert wi.ahead_behind("D:/repo", "master", "") is None


def test_commit_subjects_parses(monkeypatch):
    """%H%x1f%s 解析；主题含中文 / 冒号 / 空格不受分隔符影响。"""
    def fake_git(dirpath, *args):
        assert args == ("log", "--format=%H%x1f%s", "master..feature/x")
        return 0, "aaa\x1ffeat: 新能力（含: 冒号）\nbbb\x1ffix: 修 bug\n", ""

    monkeypatch.setattr(wi, "git", fake_git)
    assert wi.commit_subjects("D:/repo", "master", "feature/x") == [
        {"sha": "aaa", "subject": "feat: 新能力（含: 冒号）"},
        {"sha": "bbb", "subject": "fix: 修 bug"},
    ]


def test_commit_subjects_empty_range_vs_failure(monkeypatch):
    """空区间 -> []（持平）；git 失败 -> None（不可得）；二者不可混淆。"""
    monkeypatch.setattr(wi, "git", lambda d, *a: (0, "", ""))
    assert wi.commit_subjects("D:/repo", "master", "master") == []
    monkeypatch.setattr(wi, "git", lambda d, *a: (128, "", "fatal"))
    assert wi.commit_subjects("D:/repo", "master", "feature/x") is None


def test_origin_counterpart(monkeypatch):
    """origin/<branch> 存在 -> 名字；不存在 / 无分支 -> None。"""
    def fake_git(dirpath, *args):
        ref = args[-1]
        ok = ref == "refs/remotes/origin/feature/pushed"
        return (0, "", "") if ok else (1, "", "")

    monkeypatch.setattr(wi, "git", fake_git)
    assert wi.origin_counterpart("D:/repo", "feature/pushed") == "origin/feature/pushed"
    assert wi.origin_counterpart("D:/repo", "feature/local-only") is None
    assert wi.origin_counterpart("D:/repo", "") is None


def test_worktree_change_tasks_maps_and_sorts(monkeypatch, tmp_path):
    """statuses -> 按名排序清单，附 incomplete；来源 cli。"""
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, b="openspec": (
        {"b-change": {"status": "complete", "total": 23, "done": 23},
         "a-change": {"status": "in-progress", "total": 13, "done": 12}},
        "cli",
    ))
    tasks, source = wi.worktree_change_tasks(str(tmp_path))
    assert source == "cli"
    assert [t["name"] for t in tasks] == ["a-change", "b-change"]
    assert tasks[0] == {
        "name": "a-change", "status": "in-progress",
        "total": 13, "done": 12, "incomplete": 1,
    }
    assert tasks[1]["incomplete"] == 0


def test_worktree_change_tasks_cli_failed(monkeypatch, tmp_path):
    """cli-failed -> 空清单 + 来源标记（禁止当作「无 change」臆断）。"""
    monkeypatch.setattr(wbc, "change_statuses_with_source",
                        lambda d, b="openspec": ({}, "cli-failed"))
    tasks, source = wi.worktree_change_tasks(str(tmp_path))
    assert tasks == [] and source == "cli-failed"


def test_worktree_change_tasks_missing_dir():
    """目录不存在 -> skipped:dir-missing，不外呼。"""
    tasks, source = wi.worktree_change_tasks("Z:/no/such/dir")
    assert tasks == [] and source == "skipped:dir-missing"


def _stub_fetchers(monkeypatch, git_worktrees, feature_branches=None):
    monkeypatch.setattr(wi, "fetch_changes", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "fetch_sessions", lambda *a, **k: ([], "cli"))
    monkeypatch.setattr(wi, "fetch_worktrees_api", lambda *a, **k: ([], "db"))
    monkeypatch.setattr(wi, "fetch_git_worktrees", lambda *a, **k: git_worktrees)
    monkeypatch.setattr(wi, "fetch_feature_branches",
                        lambda *a, **k: feature_branches or [])
    monkeypatch.setattr(wi, "probe_worktree_state",
                        lambda *a, **k: {"dirty": False, "in_merge": False})
    monkeypatch.setattr(wi, "merged_into_master", lambda *a, **k: False)
    # 载体感知活跃字段原语（2026-11-07 起）：保持单元测试无外部进程
    monkeypatch.setattr(wi, "ref_committerdate", lambda *a, **k: None)
    monkeypatch.setattr(wi, "master_change_activity", lambda *a, **k: (None, None))


def test_build_inventory_attaches_value_fields(monkeypatch, tmp_path):
    """装配：git_worktrees 携带可选键；master 恒 0/0；detached 以 head sha 充当 ref。"""
    head_f = "f" * 40
    head_d = "d" * 40
    # 目录须实有（worktree_change_tasks 的 dir-missing 前置检查），用 tmp_path 实建
    wt_main = tmp_path / "main"
    wt_ft = tmp_path / "ft"
    wt_dt = tmp_path / "dt"
    for d in (wt_main, wt_ft, wt_dt):
        d.mkdir()
    git_worktrees = [
        {"directory": str(wt_main), "head": "m" * 40, "branch": "master"},
        {"directory": str(wt_ft), "head": head_f, "branch": "feature/x"},
        {"directory": str(wt_dt), "head": head_d, "detached": True},
    ]
    refs_used = []

    def fake_ahead_behind(dirpath, base, ref):
        refs_used.append((base, ref))
        if ref == "feature/x" and base == "master":
            return {"behind": 1, "ahead": 7}
        if base == "origin/feature/x":
            return {"behind": 0, "ahead": 2}
        return {"behind": 0, "ahead": 0}

    def fake_subjects(dirpath, base, ref):
        return [{"sha": "aaa", "subject": "s"}] if ref == "feature/x" else []

    def fake_origin(dirpath, branch):
        return "origin/feature/x" if branch == "feature/x" else None

    monkeypatch.setattr(wi, "ahead_behind", fake_ahead_behind)
    monkeypatch.setattr(wi, "commit_subjects", fake_subjects)
    monkeypatch.setattr(wi, "origin_counterpart", fake_origin)
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, b="openspec": (
        {"x": {"status": "in-progress", "total": 5, "done": 2}}, "cli",
    ))
    _stub_fetchers(monkeypatch, git_worktrees)

    inv = wi.build_inventory("proj", str(wt_main))
    main, ft, dt = inv["git_worktrees"]
    assert (main["ahead_master"], main["behind_master"]) == (0, 0)
    assert (ft["ahead_master"], ft["behind_master"]) == (7, 1)
    assert ft["origin_ref"] == "origin/feature/x"
    assert (ft["ahead_origin"], ft["behind_origin"]) == (2, 0)
    assert main["origin_ref"] is None and main["ahead_origin"] is None
    assert main["commit_subjects"] == []
    assert ft["commit_subjects"] == [{"sha": "aaa", "subject": "s"}]
    assert ft["changes_tasks"] == [{
        "name": "x", "status": "in-progress", "total": 5, "done": 2, "incomplete": 3,
    }]
    assert ft["changes_tasks_source"] == "cli"
    # detached：ahead 以 head sha 充当 ref，origin 探测无分支 -> None
    assert dt["ahead_master"] == 0 and dt["origin_ref"] is None
    assert dt["commit_subjects"] == []
    assert ("master", head_d) in refs_used


def test_build_inventory_feature_branches_carry_value_fields(monkeypatch):
    """feature_branches（含孤儿分支）同样携带领先面可选键。"""
    monkeypatch.setattr(wi, "ahead_behind", lambda d, base, ref: {"behind": 3, "ahead": 4})
    monkeypatch.setattr(wi, "commit_subjects",
                        lambda d, base, ref: [{"sha": "bbb", "subject": "orphan work"}])
    monkeypatch.setattr(wi, "origin_counterpart", lambda d, branch: None)
    _stub_fetchers(monkeypatch, git_worktrees=[], feature_branches=[
        {"name": "feature/orphan", "committerdate_unix": "0", "committerdate_iso": "x"},
    ])

    inv = wi.build_inventory("proj", "D:/repo")
    b = inv["feature_branches"][0]
    assert (b["ahead_master"], b["behind_master"]) == (4, 3)
    assert b["commit_subjects"] == [{"sha": "bbb", "subject": "orphan work"}]
    assert b["origin_ref"] is None and b["ahead_origin"] is None and b["behind_origin"] is None


# ---- 真实仓库冒烟 ----

def _git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )


def _init_repo_with_origin(root):
    origin = root / "origin.git"
    subprocess.run(
        ["git", "init", "-q", "--bare", str(origin)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "t@example.com")
    _git(root, "config", "user.name", "t")
    (root / "README.md").write_text("x", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")
    _git(root, "branch", "-M", "master")
    _git(root, "remote", "add", "origin", str(origin))
    _git(root, "push", "-q", "origin", "master")
    return origin


def test_real_repo_ahead_behind_subjects_and_origin(tmp_path):
    """真实仓库：领先计数、提交主题、origin 推送差距；master 前进后 behind 增长。"""
    _init_repo_with_origin(tmp_path)
    _git(tmp_path, "checkout", "-q", "-b", "feature/real")
    (tmp_path / "f.txt").write_text("1", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "feat: real work")

    assert wi.ahead_behind(str(tmp_path), "master", "feature/real") == {"behind": 0, "ahead": 1}
    subs = wi.commit_subjects(str(tmp_path), "master", "feature/real")
    assert [s["subject"] for s in subs] == ["feat: real work"]
    assert wi.origin_counterpart(str(tmp_path), "feature/real") is None  # 未推送

    _git(tmp_path, "push", "-q", "origin", "feature/real")
    assert wi.origin_counterpart(str(tmp_path), "feature/real") == "origin/feature/real"
    assert wi.ahead_behind(str(tmp_path), "origin/feature/real", "feature/real") == {
        "behind": 0, "ahead": 0,
    }

    _git(tmp_path, "checkout", "-q", "master")
    (tmp_path / "m.txt").write_text("m", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "master move")
    assert wi.ahead_behind(str(tmp_path), "master", "feature/real") == {"behind": 1, "ahead": 1}


def test_real_repo_detached_head_sha(tmp_path):
    """detached worktree 以 head sha 充当 ref：持平 -> 0/0 + 空主题。"""
    _init_repo_with_origin(tmp_path)
    p = subprocess.run(
        ["git", "-C", str(tmp_path), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    sha = p.stdout.strip()
    _git(tmp_path, "checkout", "-q", "--detach", sha)
    assert wi.ahead_behind(str(tmp_path), "master", sha) == {"behind": 0, "ahead": 0}
    assert wi.commit_subjects(str(tmp_path), "master", sha) == []

