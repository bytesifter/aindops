#!/usr/bin/env python3
"""worktree_archive_reconcile.py 单元测试（pytest）。

fixture 复刻真实滞后副本（校准集）：upgrade-buildkit 0/23 对归档 23/23、
add-owner-gate 12/13 对归档 13/13；三态全覆盖 + 后缀撞名负例。

三态：
  - reconciled：恰好一个同名归档且全勾 -> worktree 侧未完成信号作废
  - not-reconciled：无同名归档 -> 信号成立
  - undecidable：多归档 / tasks.md 缺失或空 / 归档未全勾 -> 交人判，[禁止] 臆断
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_archive_reconcile as war  # noqa: E402


def _mk_master(root, archive_name, done=0, undone=0, with_tasks=True):
    """tmp master 归档 fixture：<root>/openspec/changes/archive/<name>/tasks.md。"""
    d = root / "openspec" / "changes" / "archive" / archive_name
    d.mkdir(parents=True, exist_ok=True)
    if with_tasks:
        lines = ["- [x] 任务 %d\n" % i for i in range(done)]
        lines += ["- [ ] 待办 %d\n" % i for i in range(undone)]
        (d / "tasks.md").write_text("".join(lines), encoding="utf-8")
    return d


# ---- reconciled（真实滞后副本复刻） ----

def test_reconciled_upgrade_buildkit_replica(tmp_path):
    """upgrade-buildkit 滞后副本：worktree 0/23，master 归档 23/23 -> reconciled。"""
    _mk_master(tmp_path, "2026-10-24-upgrade-buildkit-aind-realign-gc-policy",
               done=23, undone=0)
    r = war.reconcile_change(str(tmp_path), "upgrade-buildkit-aind-realign-gc-policy")
    assert r["verdict"] == "reconciled"
    assert r["archive_dir"] == "2026-10-24-upgrade-buildkit-aind-realign-gc-policy"
    assert r["archive_tasks"] == {"total": 23, "done": 23, "incomplete": 0}
    assert "滞后副本" in r["reason"]


def test_reconciled_add_owner_gate_replica(tmp_path):
    """add-owner-gate 滞后副本：worktree 12/13，master 归档 13/13 -> reconciled。"""
    _mk_master(tmp_path, "2026-11-03-add-owner-gate-for-environment-destructive-ops",
               done=13, undone=0)
    r = war.reconcile_change(str(tmp_path), "add-owner-gate-for-environment-destructive-ops")
    assert r["verdict"] == "reconciled"
    assert r["archive_tasks"]["done"] == 13 and r["archive_tasks"]["total"] == 13


# ---- not-reconciled ----

def test_not_reconciled_without_archive(tmp_path):
    """无同名归档 -> worktree 侧信号成立。"""
    r = war.reconcile_change(str(tmp_path), "some-real-work")
    assert r["verdict"] == "not-reconciled"
    assert r["archive_dir"] is None and r["archive_tasks"] is None


def test_suffix_collision_not_matched(tmp_path):
    """后缀撞名负例：change `machine-115` 不得匹配 `...-rebind-andops-machine-115`。"""
    _mk_master(tmp_path, "2026-11-06-rebind-andops-machine-115", done=10, undone=0)
    assert war.find_archive_dirs(str(tmp_path), "machine-115") == []
    r = war.reconcile_change(str(tmp_path), "machine-115")
    assert r["verdict"] == "not-reconciled"


# ---- undecidable（存疑一律交人，[禁止] 静默作废） ----

def test_undecidable_archive_not_fully_checked(tmp_path):
    """存疑案例：归档存在但 12/13 未全勾 -> undecidable（admit 侧存疑）。"""
    _mk_master(tmp_path, "2026-11-03-suspicious-change", done=12, undone=1)
    r = war.reconcile_change(str(tmp_path), "suspicious-change")
    assert r["verdict"] == "undecidable"
    assert r["archive_tasks"] == {"total": 13, "done": 12, "incomplete": 1}
    assert "未全勾" in r["reason"]


def test_undecidable_multiple_archives(tmp_path):
    """多个同名归档（不同日期）-> undecidable。"""
    _mk_master(tmp_path, "2026-11-01-dup-change", done=3, undone=0)
    _mk_master(tmp_path, "2026-11-02-dup-change", done=3, undone=0)
    r = war.reconcile_change(str(tmp_path), "dup-change")
    assert r["verdict"] == "undecidable"
    assert "多个同名归档" in r["reason"]


def test_undecidable_missing_tasks_md(tmp_path):
    """归档 tasks.md 缺失（total 0）-> undecidable，不得表达为 reconciled。"""
    _mk_master(tmp_path, "2026-11-05-no-tasks", with_tasks=False)
    r = war.reconcile_change(str(tmp_path), "no-tasks")
    assert r["verdict"] == "undecidable"
    assert r["archive_dir"] == "2026-11-05-no-tasks" and r["archive_tasks"] is None


# ---- 匹配器与批量 ----

def test_find_archive_dirs_matches_date_and_bare(tmp_path):
    """日期前缀（剥除后精确同名）与裸名两种形态都命中；非目录项不命中。"""
    _mk_master(tmp_path, "2026-10-24-target", done=1, undone=0)
    _mk_master(tmp_path, "target", done=1, undone=0)
    (tmp_path / "openspec" / "changes" / "archive" / "target.txt").write_text(
        "x", encoding="utf-8")
    assert war.find_archive_dirs(str(tmp_path), "target") == [
        "2026-10-24-target", "target",
    ]
    assert war.find_archive_dirs(str(tmp_path), "") == []


def test_find_archive_dirs_no_archive_root(tmp_path):
    """master 无 archive/ 目录 -> []（not-reconciled 路径）。"""
    assert war.find_archive_dirs(str(tmp_path), "anything") == []


def test_reconcile_changes_batch(tmp_path):
    """批量核销：结果按 change 名键控，互不影响。"""
    _mk_master(tmp_path, "2026-10-24-done-one", done=2, undone=0)
    got = war.reconcile_changes(str(tmp_path), ["done-one", "missing-one"])
    assert got["done-one"]["verdict"] == "reconciled"
    assert got["missing-one"]["verdict"] == "not-reconciled"
