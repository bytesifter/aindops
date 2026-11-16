#!/usr/bin/env python3
"""data_plane 三态 / 拒判原因码单元测试（change fix-governance-dataplane-failopen）。

覆盖 design §D3 / §D4 / §D5：三态映射、legacy 默认拒判、partial 视同降级、
门禁与 change 三态判定共用同一原因码。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import data_plane  # noqa: E402
import worktree_branch_changes as wbc  # noqa: E402
import worktree_gate  # noqa: E402


def _inventory(plane, sessions=None, git_worktrees=None):
    return {
        "projectID": "proj",
        "master_dir": "D:/repo",
        "sessions": sessions if sessions is not None else [
            {"id": "ses", "directory": "D:/repo", "time_updated": 1},
        ],
        "git_worktrees": git_worktrees if git_worktrees is not None else [
            {"directory": "D:/repo", "branch": "master", "is_master": True},
        ],
        "data_plane": plane,
    }


def test_source_status_mapping():
    assert data_plane.source_status("changes", "cli") == "ok"
    assert data_plane.source_status("changes", "unresolved:openspec") == "degraded:unresolved:openspec"
    assert data_plane.source_status("changes", "cli-failed:boom") == "degraded:cli-failed:boom"
    assert data_plane.source_status("sessions", "dsh") == "ok"
    assert data_plane.source_status(
        "sessions", "skipped:projectID-unresolved") == "unobserved:projectID-unresolved"
    assert data_plane.source_status("sessions", "api+cli-failed:boom").startswith("degraded:")
    assert data_plane.source_status("stashes", "git") == "ok"
    assert data_plane.source_status("target_branches", "unobserved:ssh") == "unobserved:ssh"


def test_build_ok_and_legacy_input():
    plane = data_plane.build(changes_source="cli", sessions_source="dsh", attribution="ok",
                             target_branches_source="observed", stashes_source="git")
    assert {k: v["status"] for k, v in plane.items()} == {
        "changes": "ok", "sessions": "ok", "attribution": "ok",
        "target_branches": "ok", "stashes": "ok",
    }
    inv = {"data_plane": plane}
    assert data_plane.allow(inv)[:2] == (True, True)
    # 旧输入（缺 data_plane）-> legacy 默认拒判
    changes_ok, sessions_ok, reasons = data_plane.allow({})
    assert changes_ok is False and sessions_ok is False
    assert any("legacy-input" in r for r in reasons)


def test_partial_attribution_is_not_ok():
    plane = data_plane.build(changes_source="cli", sessions_source="dsh", attribution="partial:1")
    changes_ok, sessions_ok, reasons = data_plane.allow({"data_plane": plane})
    assert changes_ok is True
    assert sessions_ok is False
    assert any(r.startswith("attribution=partial:1") for r in reasons)


def test_gate_refuses_when_changes_degraded():
    plane = data_plane.build(changes_source="unresolved:openspec", sessions_source="dsh",
                             attribution="ok")
    res = worktree_gate.apply_gate(_inventory(plane), "ses", [], 2)
    gate = res["gate"]
    assert gate["allowed"] is False
    assert gate["reason"].startswith("changes_undecidable:degraded:unresolved:openspec")
    assert gate["data_plane"]["changes"] == "degraded:unresolved:openspec"
    assert gate["undecidable"] is True


def test_gate_allows_when_data_plane_ok():
    plane = data_plane.build(changes_source="cli", sessions_source="dsh", attribution="ok")
    res = worktree_gate.apply_gate(_inventory(plane), "ses", [], 2)
    assert res["gate"]["allowed"] is True
    assert res["gate"]["undecidable"] is False


def test_change_verdict_code_matches_gate(monkeypatch):
    """同一退化输入在 change 三态判定与门禁得到同一原因码（单一常量）。"""
    monkeypatch.setattr(wbc, "branch_name", lambda d: "master")
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b="master": set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, b="openspec": ({}, "cli-failed:boom"))
    r = wbc.collect("D:/wt", base="master")
    assert r["verdict"] == "undecidable"
    code = data_plane.changes_code("degraded:cli-failed:boom")
    assert r["reason"] == code
    plane = data_plane.build(changes_source="cli-failed:boom", sessions_source="dsh", attribution="ok")
    gate = worktree_gate.apply_gate(_inventory(plane), "ses", [], 2)["gate"]
    assert gate["reason"].startswith(code)
