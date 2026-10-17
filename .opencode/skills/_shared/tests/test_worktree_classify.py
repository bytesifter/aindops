#!/usr/bin/env python3
"""worktree_classify.py 单元测试（pytest）。

覆盖本 change 新增字段：`pending_merge` 对象含 `reasons: []` 字段且默认空，
孤儿分支 / in-progress 分支标注不受影响。
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_classify  # noqa: E402


def _inventory(git_worktrees=None, feature_branches=None, changes=None,
               correlations=None, master_dir="D:/repo", sessions=None):
    return {
        "master_dir": master_dir,
        "sessions": sessions or [],
        "git_worktrees": git_worktrees or [],
        "feature_branches": feature_branches or [],
        "correlations": correlations or {"change_to_branch": []},
        "changes": changes or [],
        "gate": {},
    }


def test_pending_merge_has_empty_reasons():
    """未合并干净 feature 分支 -> pending_merge=true 且 reasons 为空列表。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": False}],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["pending_merge"] is True
    assert obj["reasons"] == []
    assert obj["object_type"] == "worktree"


def test_pending_merge_branch_without_sandbox_has_empty_reasons():
    """无沙箱未合并 feature 分支 -> pending_merge=true 且 reasons 为空。"""
    inv = _inventory(
        feature_branches=[{"name": "feature/y", "merged_to_master": False}],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["pending_merge"] is True
    assert obj["reasons"] == []
    assert obj["object_type"] == "branch"


def test_orphan_branch_pending_merge_has_empty_reasons():
    """孤儿未合并分支 -> pending_merge=true（无 change 关联，reasons 空）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/orphan",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/orphan", "merged_to_master": False}],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["orphan"] is True
    assert obj["pending_merge"] is True
    assert obj["reasons"] == []


def test_in_progress_branch_not_pending_merge():
    """in-progress change 分支 -> 不标 pending_merge（迭代在飞）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/z",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/z", "merged_to_master": False}],
        changes=[{"name": "z", "status": "in-progress"}],
        correlations={"change_to_branch": [{"change": "z", "branch": "feature/z", "status": "in-progress"}]},
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["pending_merge"] is False
    assert obj["reasons"] == []


def test_non_pending_objects_have_reasons_field():
    """非 pending_merge 对象（master 入口）也含 reasons 字段（统一契约）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo", "branch": "master",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": True,
        }],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["is_master"] is True
    assert "reasons" in obj
    assert obj["reasons"] == []


def test_detached_current_session_marked():
    """当前会话所在的游离态 -> is_current_session=true（R7：归 and-feature-qualify）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/wt", "branch": "", "detached": True,
            "dirty": True, "in_merge": False, "is_master": False,
        }],
        sessions=[{"id": "ses_cur", "directory": "D:/repo/wt",
                   "time_updated": int(time.time())}],
    )
    inv["gate"] = {"current_session": "ses_cur"}
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["detached"] is True
    assert obj["is_current_session"] is True
    # 引擎仍出 solidify；归属过滤由 skill 依据 is_current_session 执行（D14/R7）
    assert obj["disposal"] == "solidify"


def test_detached_other_session_not_marked():
    """其他会话的游离态 -> is_current_session=false（归环境看管 skill）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/wt", "branch": "", "detached": True,
            "dirty": True, "in_merge": False, "is_master": False,
        }],
        sessions=[{"id": "ses_other", "directory": "D:/repo/wt",
                   "time_updated": int(time.time())}],
    )
    inv["gate"] = {"current_session": "ses_cur"}
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["detached"] is True
    assert obj["is_current_session"] is False
    assert obj["disposal"] == "solidify"


def test_dirty_master_owner_despite_in_progress_change():
    """脏 master + 存在 in-progress change -> owner=and-feature-admit（in-progress 不门控）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo", "branch": "master",
            "detached": False, "dirty": True, "in_merge": False,
            "is_master": True,
        }],
        changes=[{"name": "blueprint", "status": "in-progress"}],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["is_master"] is True
    assert obj["owner"] == "and-feature-admit"
    assert obj["disposal"] == "solidify"


def test_dirty_master_owner_without_any_change():
    """脏 master、无任何 change（历史滞留）-> owner=and-feature-admit（无锚点要求）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo", "branch": "master",
            "detached": False, "dirty": True, "in_merge": False,
            "is_master": True,
        }],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["owner"] == "and-feature-admit"
    assert obj["disposal"] == "solidify"


def test_clean_master_no_owner():
    """干净 master -> 无归属标记（owner=None, disposal=keep）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo", "branch": "master",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": True,
        }],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["is_master"] is True
    assert obj["owner"] is None
    assert obj["disposal"] == "keep"


def test_multi_change_branch_with_in_progress_not_pending_merge():
    """一分支多 change，含 in-progress -> 不 pending_merge（任一未完成即保留）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": False}],
        changes=[{"name": "x", "status": "complete"}, {"name": "y", "status": "in-progress"}],
        correlations={"change_to_branch": [
            {"change": "x", "branch": "feature/x", "status": "complete"},
            {"change": "y", "branch": "feature/x", "status": "in-progress"},
        ]},
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["pending_merge"] is False
    assert "y" in obj["reason"]
    assert len(obj["changes"]) == 2


def test_multi_change_branch_all_complete_pending_merge():
    """一分支多 change 全 complete -> pending_merge=true。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": False}],
        changes=[{"name": "x", "status": "complete"}, {"name": "y", "status": "complete"}],
        correlations={"change_to_branch": [
            {"change": "x", "branch": "feature/x", "status": "complete"},
            {"change": "y", "branch": "feature/x", "status": "complete"},
        ]},
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["pending_merge"] is True
    assert len(obj["changes"]) == 2


def test_merged_in_progress_idle_session_recycles(monkeypatch):
    """已合并 master + 干净 + change in-progress + 会话闲置 -> recycle（保留分支）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": True}],
        changes=[{"name": "x", "status": "in-progress"}],
        correlations={"change_to_branch": [{"change": "x", "branch": "feature/x", "status": "in-progress"}]},
        sessions=[{"id": "ses_old", "directory": "D:/repo/feat",
                   "time_updated": int(time.time()) - 10 * 86400}],
    )
    monkeypatch.setattr(worktree_classify, "merged_into_master", lambda b, m: True)
    result = worktree_classify.decide(inv, idle_days=2)
    obj = result["objects"][0]
    assert obj["merged_to_master"] is True
    assert obj["disposal"] == "recycle"


def test_merged_in_progress_active_session_keeps(monkeypatch):
    """已合并 master + 干净 + change in-progress + 会话活跃 -> keep。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": True}],
        changes=[{"name": "x", "status": "in-progress"}],
        correlations={"change_to_branch": [{"change": "x", "branch": "feature/x", "status": "in-progress"}]},
        sessions=[{"id": "ses_now", "directory": "D:/repo/feat",
                   "time_updated": int(time.time())}],
    )
    monkeypatch.setattr(worktree_classify, "merged_into_master", lambda b, m: True)
    result = worktree_classify.decide(inv, idle_days=2)
    obj = result["objects"][0]
    assert obj["disposal"] == "keep"


def _orphan_inv(sessions=None):
    inv = _inventory(sessions=sessions)
    inv["orphan_records"] = [{"directory": "D:/wt/orphan", "strategy": "git"}]
    return inv


def _orphan_obj(result):
    return next(o for o in result["objects"] if o["object_type"] == "orphan_record")


def test_orphan_record_empty_non_session_purges(monkeypatch):
    """空 + 无 git + 非会话落点 -> purge（owner=and-env-tidy）。"""
    monkeypatch.setattr(worktree_classify, "dir_state", lambda p: "empty")
    result = worktree_classify.decide(_orphan_inv(), idle_days=15)
    obj = _orphan_obj(result)
    assert obj["disposal"] == "purge"
    assert obj["owner"] == "and-env-tidy"


def test_orphan_record_active_session_keeps(monkeypatch):
    """被活跃会话落点引用 -> keep（不臆断删除）。"""
    monkeypatch.setattr(worktree_classify, "dir_state", lambda p: "empty")
    inv = _orphan_inv(sessions=[{"id": "ses_a", "directory": "D:/wt/orphan",
                                 "time_updated": int(time.time())}])
    obj = _orphan_obj(worktree_classify.decide(inv, idle_days=15))
    assert obj["disposal"] == "keep"
    assert "落点" in obj["reason"]


def test_orphan_record_nonempty_keeps(monkeypatch):
    """目录非空 -> keep（保守）。"""
    monkeypatch.setattr(worktree_classify, "dir_state", lambda p: "nonempty")
    obj = _orphan_obj(worktree_classify.decide(_orphan_inv(), idle_days=15))
    assert obj["disposal"] == "keep"
    assert "非空" in obj["reason"]


def test_orphan_record_missing_dir_purges(monkeypatch):
    """目录缺失（记录在、git 无）-> purge（record-only，待 OpenCode 回收）。"""
    monkeypatch.setattr(worktree_classify, "dir_state", lambda p: "missing")
    obj = _orphan_obj(worktree_classify.decide(_orphan_inv(), idle_days=15))
    assert obj["disposal"] == "purge"
    assert obj["owner"] == "and-env-tidy"
