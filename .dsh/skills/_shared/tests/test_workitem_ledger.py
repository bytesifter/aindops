"""台账评分 / 查重单测（register / grade / close / dispatch 共用引擎）。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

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


def test_parse_carrier_ok_and_suffix_prose():
    info = ledger.parse_carrier("承接: 2026.11.20-foo/foo/feature/foo；落地计划：…")
    assert (info["iteration"], info["worktree"], info["branch"]) == (
        "2026.11.20-foo",
        "foo",
        "feature/foo",
    )
    assert info["problems"] == []


def test_parse_carrier_rejects_two_segments():
    info = ledger.parse_carrier("承接: foo/bar")
    assert info["problems"] and "非三段" in info["problems"][0]


def test_parse_carrier_rejects_placeholder_iteration():
    info = ledger.parse_carrier("承接: 待建迭代/foo/feature/foo")
    assert any("占位值" in problem for problem in info["problems"])


def test_parse_carrier_legacy_history_exempt():
    info = ledger.parse_carrier("承接: 历史（原去向：`x`）")
    assert info["legacy"] is True
    assert info["problems"] == []


def test_derive_in_flight_four_states(tmp_path):
    (tmp_path / ".agents" / "worktrees" / "foo").mkdir(parents=True)
    text = """
## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|
| F-01 | skill | 甲 | e1 | i1 | 30 [2,1,0,1,5] | P2 | 已派发(ok) | 承接: 2026.11.20-foo/foo/feature/foo |
| F-02 | skill | 乙 | e2 | i2 | 30 [2,1,0,1,5] | P2 | 已派发(ph) | 承接: 待建迭代/foo/feature/foo |
| F-03 | skill | 丙 | e3 | i3 | 30 [2,1,0,1,5] | P2 | 已派发(old) | 承接: 历史（原去向：`x`） |
| F-04 | skill | 丁 | e4 | i4 | 30 [2,1,0,1,5] | P2 | 已派发(gone) | 承接: 2026.11.20-bar/bar/feature/bar |
"""
    result = ledger.derive_in_flight([text], root=tmp_path)
    assert result["ids"] == {"F-01", "F-02", "F-03", "F-04"}
    joined = " ".join(result["anomalies"])
    assert "占位值" in joined
    assert "worktree 不存在" in joined and "bar" in joined
    assert not any("F-01" in anomaly for anomaly in result["anomalies"])
    assert not any("F-03" in anomaly for anomaly in result["anomalies"])


def test_plan_dispatch_sorts_and_rejects():
    plan = ledger.plan_dispatch(ledger.parse_open_rows(ISSUES_SAMPLE), pick_n=2)
    ids = [c["id"] for c in plan["candidates"]]
    # 全量出表：可派发项一条不截断，按总分降序
    assert ids == ["F-79", "F-59", "F-90"]
    reasons = {r["id"]: r["reason"] for r in plan["rejected"]}
    assert "超出取数上限" not in " ".join(reasons.values())
    assert reasons == {"F-12": "暂缓未触发复议点"}
    # 已派发行 = 派发已完成：不进候选、也不算弃选
    assert "F-08" not in ids and "F-08" not in reasons
    assert plan["recommended_batch"] == 2


def test_plan_dispatch_full_list_five_items():
    """批次条数由人挑：5 条可派发项全量出表，pick_n 只作推荐位。"""
    plan = ledger.plan_dispatch(ledger.parse_open_rows(ISSUES_SAMPLE), pick_n=3)
    assert len(plan["candidates"]) == 3  # 样例可派发项 3 条
    # 扩充到 5 条可派发项后仍应全量出表
    extra = ISSUES_SAMPLE.replace(
        "| F-12 |",
        "| F-60 | 入口 | 己 | e6 | i6 | 57 [4,3,1,2,4] | P1 | 待修 | - |\n"
        "| F-61 | 回收 | 庚 | e7 | i7 | 42 [4,1,1,1,3] | P2 | 待修 | - |\n"
        "| F-12 |",
    )
    plan2 = ledger.plan_dispatch(ledger.parse_open_rows(extra), pick_n=3)
    ids = [c["id"] for c in plan2["candidates"]]
    assert len(ids) == 5
    assert plan2["recommended_batch"] == 3
    assert {r["id"] for r in plan2["rejected"]} == {"F-12"}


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


def _stub_git(monkeypatch, listed):
    def fake_git(root, args):
        if args[:2] == ["branch", "--show-current"]:
            return "master\n"
        if args[:2] == ["worktree", "list"]:
            return listed
        return None

    monkeypatch.setattr(ledger, "_git", fake_git)


def test_verify_dispatch_targets_branch_bound_uses_full_ref(monkeypatch, tmp_path):
    (tmp_path / ".agents" / "worktrees" / "foo").mkdir(parents=True)
    listed = (
        f"worktree {tmp_path.as_posix()}\nbranch refs/heads/master\n\n"
        f"worktree {(tmp_path / '.agents' / 'worktrees' / 'foo').as_posix()}\n"
        "HEAD 0000000000000000000000000000000000000000\n"
        "branch refs/heads/feature/foo\n"
    )
    _stub_git(monkeypatch, listed)
    result = ledger.verify_dispatch_targets(tmp_path, "foo", require_worktree=True)
    assert result["ok"] is True, result["findings"]


def test_verify_dispatch_targets_detached_tree_fails(monkeypatch, tmp_path):
    (tmp_path / ".agents" / "worktrees" / "foo").mkdir(parents=True)
    listed = (
        f"worktree {tmp_path.as_posix()}\nbranch refs/heads/master\n\n"
        f"worktree {(tmp_path / '.agents' / 'worktrees' / 'foo').as_posix()}\n"
        "HEAD 0000000000000000000000000000000000000000\n"
        "detached\n"
    )
    _stub_git(monkeypatch, listed)
    result = ledger.verify_dispatch_targets(tmp_path, "foo", require_worktree=True)
    assert result["ok"] is False
    assert any("分支未绑定" in f for f in result["findings"])


def test_verify_dispatch_targets_unregistered_tree_fails(monkeypatch, tmp_path):
    (tmp_path / ".agents" / "worktrees" / "foo").mkdir(parents=True)
    _stub_git(monkeypatch, f"worktree {tmp_path.as_posix()}\nbranch refs/heads/master\n")
    result = ledger.verify_dispatch_targets(tmp_path, "foo", require_worktree=True)
    assert result["ok"] is False
    assert any("worktree 未注册" in f for f in result["findings"])


def test_verify_dispatch_targets_items_rules(monkeypatch, tmp_path):
    _stub_git(monkeypatch, f"worktree {tmp_path.as_posix()}\nbranch refs/heads/master\n")
    empty = ledger.verify_dispatch_targets(
        tmp_path, "foo", items=[], ledger_texts=["x"]
    )
    assert empty["ok"] is True  # 空清单 = 不校验条目

    illegal = ledger.verify_dispatch_targets(
        tmp_path, "foo", items=["bad"], ledger_texts=["x"]
    )
    assert any("编号非法" in f for f in illegal["findings"])

    missing = ledger.verify_dispatch_targets(
        tmp_path, "foo", items=["F-96"], ledger_texts=["| F-95 | 行 |"]
    )
    assert any("无命中" in f for f in missing["findings"])

    hit = ledger.verify_dispatch_targets(
        tmp_path, "foo", items=["F-96"], ledger_texts=["| F-96 | 行 |"]
    )
    assert hit["ok"] is True


def _make_repo(tmp_path, issues_text, backlog_text):
    """最小仓库骨架：skills/_shared/tests + dev-notes 两台账，供 precommit 全链调用。"""
    (tmp_path / "skills" / "_shared" / "tests").mkdir(parents=True)
    tests_src = Path(__file__).resolve().parent
    for name in ("check_issue_ledger.py", "check_demand_backlog.py"):
        (tmp_path / "skills" / "_shared" / "tests" / name).write_text(
            (tests_src / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    (tmp_path / "dev-notes").mkdir(parents=True)
    (tmp_path / "dev-notes" / "issues.md").write_text(issues_text, encoding="utf-8")
    (tmp_path / "dev-notes" / "backlog.md").write_text(backlog_text, encoding="utf-8")
    return tmp_path


GOOD_ISSUES = """# 问题台账

## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|
| F-98 | skill | 测试样例行 | e | i | 30 [2,1,0,1,5] | P2 | 已派发(c1) | 承接: it-x/w-x/feature/c1 |

## 已关闭（索引）

| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |
|---|---|---|---|
"""

GOOD_BACKLOG = """# 需求台账

## 开放需求

| 编号 | 需求 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| D-98 | 测试样例行 | e | i | 30 [2,1,0,1,5] | P2 | 待立项 | - |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
"""


def test_precommit_passes_green_tree(tmp_path):
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    result = ledger.precommit(root)
    assert result["ok"] is True, result["findings"]


def test_precommit_rejects_red_tree(tmp_path):
    bad = GOOD_ISSUES.replace("承接: it-x/w-x/feature/c1", "无承接记录")  # 已派发缺承接 -> 红
    root = _make_repo(tmp_path, bad, GOOD_BACKLOG)
    result = ledger.precommit(root)
    assert result["ok"] is False
    assert any("F-98" in f for f in result["findings"])
