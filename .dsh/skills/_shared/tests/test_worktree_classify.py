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


def _ok_plane():
    """可信数据面（本 change 前等价旧输入；测试默认注入，避免全量改既有用例）。"""
    return {
        "changes": {"status": "ok", "reason": "cli"},
        "sessions": {"status": "ok", "reason": "dsh"},
        "attribution": {"status": "ok", "reason": "ok"},
        "target_branches": {"status": "ok", "reason": "observed"},
        "stashes": {"status": "ok", "reason": "git"},
    }


def _inventory(git_worktrees=None, feature_branches=None, changes=None,
               correlations=None, master_dir="D:/repo", sessions=None, data_plane=None):
    inv = {
        "master_dir": master_dir,
        "sessions": sessions or [],
        "git_worktrees": git_worktrees or [],
        "feature_branches": feature_branches or [],
        "correlations": correlations or {"change_to_branch": []},
        "changes": changes or [],
        "gate": {},
    }
    inv["data_plane"] = _ok_plane() if data_plane is None else data_plane
    return inv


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
    """当前会话所在的游离态 -> is_current_session=true（R7：归 aind-feature-qualify）。"""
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
    """脏 master + 存在 in-progress change -> owner=aind-feature-admit（in-progress 不门控）。"""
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
    assert obj["owner"] == "aind-feature-admit"
    assert obj["disposal"] == "solidify"


def test_dirty_master_owner_without_any_change():
    """脏 master、无任何 change（历史滞留）-> owner=aind-feature-admit（无锚点要求）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo", "branch": "master",
            "detached": False, "dirty": True, "in_merge": False,
            "is_master": True,
        }],
    )
    result = worktree_classify.decide(inv, idle_days=15)
    obj = result["objects"][0]
    assert obj["owner"] == "aind-feature-admit"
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
    """空 + 无 git + 非会话落点 -> purge（owner=aind-env-tidy）。"""
    monkeypatch.setattr(worktree_classify, "dir_state", lambda p: "empty")
    result = worktree_classify.decide(_orphan_inv(), idle_days=15)
    obj = _orphan_obj(result)
    assert obj["disposal"] == "purge"
    assert obj["owner"] == "aind-env-tidy"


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
    assert obj["owner"] == "aind-env-tidy"

def _plane(**overrides):
    plane = _ok_plane()
    for key, value in overrides.items():
        plane[key] = {"status": value, "reason": value}
    return plane


def test_degraded_changes_blocks_cleanup_of_merged_clean_branch(monkeypatch):
    """changes 源退化 -> 已合并干净分支 [禁止] cleanup（降 keep + undecidable）。"""
    monkeypatch.setattr(worktree_classify, "merged_into_master", lambda b, m: True)
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": True}],
        data_plane=_plane(changes="degraded:cli-failed:unresolved:openspec"),
    )
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "数据面退化" in obj["reason"] and "cleanup" in obj["reason"]


def test_degraded_attribution_blocks_recycle(monkeypatch):
    """归属退化（partial 视同降级）-> 未合并无会话分支 [禁止] recycle。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": False}],
        data_plane=_plane(attribution="partial:2"),
    )
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "attribution=partial:2" in obj["reason"]


def test_degraded_does_not_block_solidify():
    """固化方向不受数据面退化影响（保工作，方向安全）。"""
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/wt", "branch": "", "detached": True,
            "dirty": True, "in_merge": False, "is_master": False,
        }],
        data_plane=_plane(changes="degraded:cli-failed:boom"),
    )
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "solidify"
    assert obj["undecidable"] is False


def test_legacy_input_without_data_plane_is_undecidable(monkeypatch):
    """旧输入缺 data_plane -> degraded:legacy-input，清理方向一律拒判。"""
    monkeypatch.setattr(worktree_classify, "merged_into_master", lambda b, m: True)
    inv = _inventory(
        git_worktrees=[{
            "directory": "D:/repo/feat", "branch": "feature/x",
            "detached": False, "dirty": False, "in_merge": False,
            "is_master": False,
        }],
        feature_branches=[{"name": "feature/x", "merged_to_master": True}],
        data_plane={},
    )
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "legacy-input" in obj["reason"]


def test_degraded_sessions_blocks_pure_session_recycle():
    """sessions 源退化 -> 闲置会话 [禁止] 纯会话回收。"""
    inv = _inventory(
        sessions=[{"id": "ses_old", "directory": "D:/repo/other",
                   "time_updated": int(time.time()) - 10 * 86400}],
        data_plane=_plane(sessions="degraded:api+cli-failed:boom"),
    )
    obj = next(o for o in worktree_classify.decide(inv, idle_days=2)["objects"]
               if o["object_type"] == "session")
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True


# ---------- 收窄口径子集容错（change scope-aind-shard-inventory-output 4.x） ----------

def _narrowed(inv, only):
    """模拟 `worktree_inventory.py --only <types>` 的输出：带 filter 面、未选面被省略。"""
    inv["filter"] = {"only": only, "faces": {}}
    return inv


def test_narrowed_input_omitting_sessions_never_cleans_detached_residue(monkeypatch):
    """filter 输入且 sessions 面被省略：游离纯残留 [禁止] cleanup（active 不可得 ≠ 无会话）。"""
    monkeypatch.setattr(worktree_classify, "head_ancestor_of_master", lambda d, m: True)
    inv = _narrowed(_inventory(
        git_worktrees=[{"directory": "D:/repo/feat", "detached": True, "dirty": False,
                        "in_merge": False, "is_master": False}],
    ), ["git_worktrees"])
    inv.pop("sessions")
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "收窄口径" in obj["reason"]


def test_narrowed_input_omitting_git_worktrees_never_cleans_branch(monkeypatch):
    """filter 输入且 git_worktrees 面被省略：无沙箱判定不可得 -> 分支 [禁止] cleanup。"""
    monkeypatch.setattr(worktree_classify, "merged_into_master", lambda n, m: True)
    inv = _narrowed(_inventory(
        feature_branches=[{"name": "feature/y", "merged_to_master": True}],
    ), ["feature_branches"])
    inv.pop("git_worktrees")
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "收窄口径" in obj["reason"]


def test_narrowed_input_omitting_changes_never_cleans_merged_worktree():
    """filter 输入且 changes 面被省略：change 状态不可得 -> 已合并工作区 [禁止] cleanup。"""
    inv = _narrowed(_inventory(
        git_worktrees=[{"directory": "D:/repo/feat", "branch": "feature/x", "detached": False,
                        "dirty": False, "in_merge": False, "is_master": False}],
        feature_branches=[{"name": "feature/x"}],
        correlations={"change_to_branch": [{"change": "x", "status": "complete", "branch": "feature/x"}]},
    ), ["git_worktrees", "feature_branches"])
    inv.pop("changes")
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "keep"
    assert obj["undecidable"] is True
    assert "收窄口径" in obj["reason"]


def test_full_input_without_filter_key_keeps_aggressive_semantics(monkeypatch):
    """回归：无 filter 键的全量输入，处置语义与改造前一致（游离纯残留仍可 cleanup）。"""
    monkeypatch.setattr(worktree_classify, "head_ancestor_of_master", lambda d, m: True)
    inv = _inventory(
        git_worktrees=[{"directory": "D:/repo/feat", "detached": True, "dirty": False,
                        "in_merge": False, "is_master": False}],
    )
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["disposal"] == "cleanup"
    assert obj["undecidable"] is False


def test_narrowed_input_still_allows_keep_and_reports_scope_reason():
    """收窄输入不阻断 keep 类结论（pending_merge 等只读标注仍产出）。"""
    inv = _narrowed(_inventory(
        feature_branches=[{"name": "feature/y", "merged_to_master": False}],
    ), ["feature_branches"])
    obj = worktree_classify.decide(inv, idle_days=15)["objects"][0]
    assert obj["pending_merge"] is True
    assert obj["disposal"] == "keep"
