"""并行判据单测：路径抽取 / 排除面 / 声明小节 / 三态判定 / payload 留痕。"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

import ledger  # noqa: E402


def test_extract_paths_truncates_line_numbers():
    text = "证据 `skills/_shared/worktree_inventory.py:651` 与 `deploy/deploy.sh:24-33`"
    assert ledger.extract_paths(text) == ["skills/_shared/worktree_inventory.py", "deploy/deploy.sh"]


def test_extract_paths_keeps_directory_prefix():
    text = "影响 `skills/_shared/scripts/ledger/ledger.py`、`norms/core/AGENTS-docs.md`"
    assert "norms/core/AGENTS-docs.md" in ledger.extract_paths(text)


def test_extract_paths_dedupes_and_handles_empty():
    text = "`a/b.py` `a/b.py` `c/d.md`"
    assert ledger.extract_paths(text) == ["a/b.py", "c/d.md"]
    assert ledger.extract_paths("") == []


def test_exclusion_face_keeps_iteration_and_drops_bookkeeping():
    assert ledger.path_excluded("dev-notes/issues.md") is True
    assert ledger.path_excluded("dev-notes/ledger/events/events-2026-11.jsonl") is True
    assert ledger.path_excluded("openspec/changes/add-x/proposal.md") is True
    assert ledger.path_excluded("dev-notes/feature/2026.11.24-x/README.md") is False
    assert ledger.path_excluded("skills/x.py") is False


def test_touch_paths_reads_heading_section(tmp_path):
    change = tmp_path / "openspec" / "changes" / "c1"
    change.mkdir(parents=True)
    (change / "proposal.md").write_text(
        "# Proposal\n\n提到小节名 `## 触碰路径` 不算声明。\n\n## 触碰路径\n\n```text\n"
        "skills/_shared/scripts/ledger/ledger.py\nnorms/flow/AGENTS-workbench.md\n```\n",
        encoding="utf-8",
    )
    assert ledger.touch_paths(change) == ["skills/_shared/scripts/ledger/ledger.py", "norms/flow/AGENTS-workbench.md"]


def test_touch_paths_returns_none_without_section(tmp_path):
    change = tmp_path / "openspec" / "changes" / "c2"
    change.mkdir(parents=True)
    (change / "proposal.md").write_text("# Proposal\n\n无小节。\n", encoding="utf-8")
    assert ledger.touch_paths(change) is None


def _repo(tmp_path, *, events=None, proposal_paths=None, worktree="b1"):
    root = tmp_path
    (root / ".agents" / "worktrees" / worktree).mkdir(parents=True)
    (root / "dev-notes" / "ledger" / "events").mkdir(parents=True)
    if events:
        (root / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl").write_text(
            "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in events), encoding="utf-8"
        )
    if proposal_paths is not None:
        change = root / "openspec" / "changes" / "c1"
        change.mkdir(parents=True)
        body = "\n".join(proposal_paths)
        (change / "proposal.md").write_text(
            f"# Proposal\n\n## 触碰路径\n\n```text\n{body}\n```\n", encoding="utf-8"
        )
    return root


def _carrier(item="F-09", worktree="b1"):
    return {"id": item, "iteration": "it", "worktree": worktree, "branch": "feature/b1", "legacy": False, "problems": []}


def _row(item, text):
    return {"id": item, "total": 50, "status": "待修", "disposition": "-", "cells": [item, text], "text": text}


def test_conflict_hint_on_declared_overlap(tmp_path):
    event = {
        "ts": "2026-11-24T10:00:00+08:00", "actor": "t", "type": "dispatch", "ledger": "F",
        "id": "F-09", "stage": "dispatch",
        "payload": {"编号": "F-09", "change": "c1", "状态": "已派发(c1)", "去向": "承接: it/b1/feature/b1"},
    }
    root = _repo(tmp_path, events=[event], proposal_paths=["skills/x.py"])
    snap = ledger.parallel_snapshot(root, [_row("F-01", "证据 `skills/x.py:1`")], [_carrier()], lookup_rows=[_row("F-09", "批次行 `deploy/y.sh`")])
    assert snap["suggestion"] == "conflict_hint"
    assert snap["conflicts"][0]["shared_paths"] == ["skills/x.py"]


def test_parallel_ok_on_disjoint_paths(tmp_path):
    root = _repo(tmp_path, proposal_paths=["deploy/y.sh"])
    snap = ledger.parallel_snapshot(root, [_row("F-01", "证据 `skills/x.py:1`")], [_carrier()], lookup_rows=[_row("F-09", "批次行 `deploy/y.sh`")])
    assert snap["suggestion"] == "parallel_ok"
    assert snap["conflicts"] == []


def test_undeclared_when_candidate_has_no_paths(tmp_path):
    root = _repo(tmp_path, proposal_paths=["deploy/y.sh"])
    snap = ledger.parallel_snapshot(root, [_row("F-01", "无路径证据")], [_carrier()], lookup_rows=[_row("F-09", "批次行 `deploy/y.sh`")])
    assert snap["suggestion"] == "undeclared"


def test_legacy_and_missing_worktrees_excluded(tmp_path):
    root = _repo(tmp_path, proposal_paths=["skills/x.py"])
    legacy = dict(_carrier(), legacy=True, worktree="old")
    missing = dict(_carrier(item="F-10", worktree="gone"), legacy=False)
    snap = ledger.parallel_snapshot(root, [_row("F-01", "`skills/x.py`")], [legacy, missing])
    assert snap["in_flight"] == []


def test_payload_paths_source_when_no_proposal(tmp_path):
    event = {
        "ts": "2026-11-24T10:00:00+08:00", "actor": "t", "type": "dispatch", "ledger": "F",
        "id": "F-09", "stage": "dispatch",
        "payload": {"编号": "F-09", "change": "c9", "状态": "已派发(c9)", "去向": "承接: it/b1/feature/b1",
                    "触碰路径集": "deploy/z.sh", "并行判定": "parallel_ok"},
    }
    root = _repo(tmp_path, events=[event])
    snap = ledger.parallel_snapshot(root, [_row("F-01", "`deploy/z.sh`")], [_carrier()])
    assert snap["in_flight"][0]["source"] == "payload"
    assert snap["suggestion"] == "conflict_hint"


def test_dispatch_payload_accepts_trace_keys():
    event = {
        "ts": "2026-11-24T10:00:00+08:00", "actor": "t", "type": "dispatch", "ledger": "F",
        "id": "F-09", "stage": "dispatch",
        "payload": {"编号": "F-09", "change": "c9", "状态": "已派发(c9)", "去向": "承接: it/b1/feature/b1",
                    "触碰路径集": "deploy/z.sh", "并行判定": "parallel_ok"},
    }
    assert ledger.validate_event(event) == []


# --- change fix-inflight-carrier-closure：候选 / stale_in_flight / legacy_in_flight / parallel 口径 ---


def _dispatch_row(item, status, total=50, text=""):
    return {"id": item, "total": total, "status": status, "disposition": "-", "cells": [item, text], "text": text}


def test_plan_dispatch_stale_rows_become_candidates():
    """候选 = 可派发状态 ∪ stale 在途行；stale 带标记与理由、保留原状态（design D2）。"""
    rows = [
        _dispatch_row("F-01", "已派发(c1)", 60),
        _dispatch_row("F-02", "已派发(c2)", 55),
        _dispatch_row("F-03", "待修", 40),
    ]
    result = ledger.plan_dispatch(
        rows,
        in_flight={"F-01"},
        stale={"F-02": {"id": "F-02", "change": "c2", "assignment_state": "stale"}},
    )
    candidates = {row["id"]: row for row in result["candidates"]}
    assert set(candidates) == {"F-02", "F-03"}
    assert candidates["F-02"]["assignment_state"] == "stale"
    assert candidates["F-02"]["reason"] == "承接失效（载体已回收）→ 可重派"
    assert candidates["F-02"]["status"] == "已派发(c2)"
    assert [row["id"] for row in result["candidates"]] == ["F-02", "F-03"]
    assert [row["id"] for row in result["rejected"]] == ["F-01"]


def test_stale_in_flight_recommendations(tmp_path):
    """出口分流：承接 change 已归档 -> close（带 archive_path）；否则 redispatch（design D3）。"""
    archive = tmp_path / "openspec" / "changes" / "archive"
    (archive / "2026-11-13-closeout-chain-gaps").mkdir(parents=True)
    (archive / "2026-11-28-add-entry-prune-verb").mkdir(parents=True)
    carriers = [
        {"id": "F-08", "change": "closeout-chain-gaps", "assignment_state": "legacy",
         "去向": "承接: 历史（原去向：closeout-chain-gaps）"},
        {"id": "F-09", "assignment_state": "legacy",
         "去向": "承接: 历史（原去向：`closeout-chain-gaps` 记录修；2026-11-18 格式迁移）"},
        {"id": "F-95", "change": "fix-worktree-session-attribution", "assignment_state": "stale",
         "去向": "承接: 2026.11.23-x/session-lifecycle-boundary/feature/session-lifecycle-boundary"},
        {"id": "F-53", "change": "add-entry-prune-verb", "assignment_state": "stale",
         "去向": "承接: 2026.11.28-y/deploy-entry-family/feature/deploy-entry-family"},
    ]
    report = ledger.stale_in_flight_report(tmp_path, carriers)
    stale = {row["id"]: row for row in report["stale"]}
    assert set(stale) == {"F-95", "F-53"}
    assert stale["F-95"]["archived"] is False and stale["F-95"]["recommendation"] == "redispatch"
    assert stale["F-95"]["archive_path"] == ""
    assert stale["F-53"]["archived"] is True and stale["F-53"]["recommendation"] == "close"
    assert stale["F-53"]["archive_path"].endswith("2026-11-28-add-entry-prune-verb")
    legacy = {row["id"]: row for row in report["legacy"]}
    assert legacy["F-08"]["recommendation"] == "close"
    assert legacy["F-08"]["去向"].startswith("承接: 历史")
    # 迁移前存量：carrier 无 change 键 -> 从「原去向」文本回退解析（[禁止] 编造）
    assert legacy["F-09"]["change"] == "closeout-chain-gaps"
    assert legacy["F-09"]["archived"] is True and legacy["F-09"]["recommendation"] == "close"


def test_legacy_rows_only_in_legacy_section(tmp_path):
    """legacy 行不进候选也不进 rejected，只出现在 legacy_in_flight（design D4）。"""
    rows = [_dispatch_row("F-08", "已派发(closeout-chain-gaps)", 30)]
    result = ledger.plan_dispatch(rows, in_flight=set(), stale={})
    assert result["candidates"] == []
    assert result["rejected"] == []
    carriers = [{"id": "F-08", "change": "closeout-chain-gaps", "assignment_state": "legacy",
                 "去向": "承接: 历史（原去向：closeout-chain-gaps）"}]
    report = ledger.stale_in_flight_report(tmp_path, carriers)
    assert [row["id"] for row in report["legacy"]] == ["F-08"]
    assert report["stale"] == []


def test_parallel_batches_by_assignment_state(tmp_path):
    """批批次集合 = live ∪ dangling；stale / legacy 不计；dangling 标 tree_missing（design D5）。"""
    (tmp_path / ".agents" / "worktrees" / "live-batch").mkdir(parents=True)
    carriers = [
        dict(_carrier("F-01", "live-batch"), assignment_state="live"),
        dict(_carrier("F-02", "dangle-batch"), assignment_state="dangling"),
        dict(_carrier("F-03", "stale-batch"), assignment_state="stale"),
        dict(_carrier("F-08", "old"), legacy=True, assignment_state="legacy"),
    ]
    lookup = [
        _dispatch_row("F-01", "已派发(c1)", text="批次行 `deploy/y.sh`"),
        _dispatch_row("F-02", "已派发(c2)", text="批次行 `deploy/z.sh`"),
        _dispatch_row("F-03", "已派发(c3)", text="批次行 `deploy/w.sh`"),
    ]
    snap = ledger.parallel_snapshot(tmp_path, [], carriers, lookup_rows=lookup)
    batches = {b["feat_dir"]: b for b in snap["in_flight"]}
    assert set(batches) == {"live-batch", "dangle-batch"}
    assert batches["dangle-batch"]["tree_missing"] is True
    assert batches["live-batch"]["tree_missing"] is False
    assert snap["suggestion"] == "parallel_ok"

    dead_only = [carriers[2], carriers[3]]
    snap2 = ledger.parallel_snapshot(tmp_path, [_dispatch_row("F-10", "待修")], dead_only)
    assert snap2["in_flight"] == []
    assert snap2["suggestion"] == "undeclared"
