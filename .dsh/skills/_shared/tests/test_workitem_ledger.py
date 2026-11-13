"""and-workitem-ledger 评分 / 查重单测。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "and-workitem-ledger" / "scripts"))

import ledger  # noqa: E402


def test_score_example_86_p0():
    result = ledger.score(
        {"impact": 5, "frequency": 5, "irreversibility": 3, "leverage": 5, "cost": 2}
    )
    assert result == {"total": 86, "band": "P0"}


def test_score_example_69_p0():
    result = ledger.score(
        {"impact": 4, "frequency": 1, "irreversibility": 5, "leverage": 4, "cost": 4}
    )
    assert result == {"total": 69, "band": "P0"}


def test_score_example_61_p1():
    result = ledger.score(
        {"impact": 3, "frequency": 4, "irreversibility": 1, "leverage": 3, "cost": 5}
    )
    assert result == {"total": 61, "band": "P1"}


def test_impact_blocking_floor():
    result = ledger.score(
        {"impact": 5, "frequency": 0, "irreversibility": 0, "leverage": 0, "cost": 0}
    )
    assert result["total"] >= 65


def test_irreversibility_floor():
    result = ledger.score(
        {"impact": 0, "frequency": 0, "irreversibility": 5, "leverage": 0, "cost": 0}
    )
    assert result["total"] >= 60


def test_plan_detects_existing_by_evidence():
    pending = [
        {"evidence": "report.md:12", "title": "已登记"},
        {"evidence": "report.md:99", "title": "新项"},
    ]
    plan = ledger.plan_registration(pending, "台账行 报告 report.md:12 已存在")
    assert plan[0]["exists"] is True
    assert plan[1]["exists"] is False
