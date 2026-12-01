"""assess.py machine_pinning 机械映射单测（change add-machine-pinning-guard Task 2.4）。

只测 findings_from_engine 的映射行为：条目 → warning、空 / 缺字段 → 不产 finding、
warning 不影响 disposition（advisory fail-open）。引擎侧字段行为见
skills/_shared/tests/test_worktree_merge_check.py 的 machine_pinning 用例组。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import assess  # noqa: E402


def test_machine_pinning_items_map_to_warning():
    """引擎条目逐条映射为 warning finding，reason 携带位置与 dated 标注。"""
    result = {"allowed": True, "machine_pinning": {"items": [
        {"file": "openspec/changes/x/tasks.md", "line": 3, "dated": True},
        {"file": "openspec/changes/x/proposal.md", "line": 9, "dated": False},
    ], "exempted_changes": ["rebind-machine-115"]}}
    mp = [f for f in assess.findings_from_engine(result) if f["gate"] == "machine_pinning"]
    assert len(mp) == 2
    assert all(f["status"] == "warning" for f in mp)
    assert any("tasks.md:3" in f["reason"] and "dated=True" in f["reason"] for f in mp)
    assert any("dated=False" in f["reason"] for f in mp)


def test_machine_pinning_absent_or_empty_maps_to_nothing():
    """字段缺失 / 条目为空：不产 finding（豁免明细不产 warning）。"""
    assert [f for f in assess.findings_from_engine({}) if f["gate"] == "machine_pinning"] == []
    empty = {"machine_pinning": {"items": [], "exempted_changes": ["rebind-machine-115"]}}
    assert [f for f in assess.findings_from_engine(empty) if f["gate"] == "machine_pinning"] == []


def test_machine_pinning_does_not_affect_disposition():
    """warning 不入 disposition 闭集：仅 advisory 条目时仍 allow（fail-open）。"""
    result = {"allowed": True, "machine_pinning": {"items": [
        {"file": "f", "line": 1, "dated": False}], "exempted_changes": []}}
    findings = assess.findings_from_engine(result)
    assert assess.disposition(findings) == "allow"
