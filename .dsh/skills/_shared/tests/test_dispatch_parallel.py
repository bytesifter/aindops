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
        "skills/_shared/scripts/ledger/ledger.py\nnorms/flow/AGENTS-openspec.md\n```\n",
        encoding="utf-8",
    )
    assert ledger.touch_paths(change) == ["skills/_shared/scripts/ledger/ledger.py", "norms/flow/AGENTS-openspec.md"]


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
