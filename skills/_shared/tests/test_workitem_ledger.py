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


ISSUES_SAMPLE = """
## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|
| F-08 | skill | 甲 | e1 | i1 | 30 [2,1,0,1,5] | P2 | 已派发(c1) | 承接: 历史 |
| F-79 | 环境 | 乙 | e2 | i2 | 66 [3,4,4,2,3] | P1 | 待修 | - |
| F-59 | 入口 | 丙 | e3 | i3 | 65 [4,3,1,2,2] | P1 | 待修 | - |
| F-90 | 规范 | 丁 | e4 | i4 | 64 [4,3,3,3,2] | P1 | 待修 | - |
| F-12 | 环境 | 戊 | e5 | i5 | 19 [1,1,0,0,4] | P2 | 暂缓 | 复议触发点：x |
"""


def test_parse_open_rows_reads_cells():
    rows = ledger.parse_open_rows(ISSUES_SAMPLE)
    by_id = {r["id"]: r for r in rows}
    assert by_id["F-79"]["total"] == 66
    assert by_id["F-79"]["status"] == "待修"
    assert by_id["F-08"]["status"] == "已派发(c1)"
    assert "F-12" in by_id


def test_plan_dispatch_sorts_and_rejects():
    plan = ledger.plan_dispatch(ledger.parse_open_rows(ISSUES_SAMPLE), pick_n=2)
    ids = [c["id"] for c in plan["candidates"]]
    assert ids == ["F-79", "F-59"]  # 总分降序取前 N
    reasons = {r["id"]: r["reason"] for r in plan["rejected"]}
    assert "超出取数上限" in reasons["F-90"]
    assert "暂缓未触发复议点" in reasons["F-12"]
    # 已派发行 = 派发已完成：不进候选、也不算弃选，直接不在两列表里
    assert "F-08" not in ids and "F-08" not in reasons


def test_plan_dispatch_excludes_in_flight():
    plan = ledger.plan_dispatch(
        ledger.parse_open_rows(ISSUES_SAMPLE), in_flight={"F-79"}, pick_n=3
    )
    assert "F-79" not in [c["id"] for c in plan["candidates"]]
    reasons = {r["id"]: r["reason"] for r in plan["rejected"]}
    assert "在途" in reasons["F-79"]


def test_verify_dispatch_targets_name_rules(tmp_path):
    result = ledger.verify_dispatch_targets(tmp_path, "bad_name!")
    assert result["ok"] is False
    assert any("kebab-case" in f for f in result["findings"])
    ok_names = ledger.verify_dispatch_targets(tmp_path, "fix-engine-silent-pass")
    assert ok_names["branch"] == "feature/fix-engine-silent-pass"
    assert ok_names["worktree"].endswith("fix-engine-silent-pass")


def test_verify_dispatch_targets_requires_worktree(tmp_path):
    result = ledger.verify_dispatch_targets(tmp_path, "some-change", require_worktree=True)
    assert result["ok"] is False
    assert any("worktree 不存在" in f for f in result["findings"])
