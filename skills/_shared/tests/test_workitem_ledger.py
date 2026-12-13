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
    # 新口径（change fix-inflight-carrier-closure D2）：ids = 有效在途（live ∪ dangling）；
    # stale / legacy 进 carriers 交出口分流，不再占取数名额。
    assert result["ids"] == {"F-01", "F-02"}
    states = {carrier["id"]: carrier["assignment_state"] for carrier in result["carriers"]}
    assert states == {"F-01": "live", "F-02": "live", "F-03": "legacy", "F-04": "stale"}
    joined = " ".join(result["anomalies"])
    assert "占位值" in joined
    assert "承接载体已回收" in joined and "bar" in joined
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


def _make_repo(tmp_path, issues_text, backlog_text, milestones_text=None, tasks_text=None):
    """最小仓库骨架：skills/_shared/{tests,scripts/ledger} + dev-notes 三台账，供 precommit 全链调用。"""
    (tmp_path / "skills" / "_shared" / "tests").mkdir(parents=True)
    tests_src = Path(__file__).resolve().parent
    for name in ("check_issue_ledger.py", "check_demand_backlog.py", "check_milestone_ledger.py", "check_task_ledger.py"):
        (tmp_path / "skills" / "_shared" / "tests" / name).write_text(
            (tests_src / name).read_text(encoding="utf-8"), encoding="utf-8"
        )
    ledger_src = tests_src.parent / "scripts" / "ledger" / "ledger.py"
    (tmp_path / "skills" / "_shared" / "scripts" / "ledger").mkdir(parents=True)
    (tmp_path / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py").write_text(
        ledger_src.read_text(encoding="utf-8"), encoding="utf-8"
    )
    (tmp_path / "dev-notes").mkdir(parents=True)
    (tmp_path / "dev-notes" / "issues.md").write_text(issues_text, encoding="utf-8")
    (tmp_path / "dev-notes" / "backlog.md").write_text(backlog_text, encoding="utf-8")
    (tmp_path / "dev-notes" / "tasks.md").write_text(tasks_text if tasks_text is not None else GOOD_TASKS, encoding="utf-8")
    (tmp_path / "dev-notes" / "milestones.md").write_text(
        milestones_text if milestones_text is not None else GOOD_MILESTONES, encoding="utf-8"
    )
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

GOOD_MILESTONES = """# 里程碑台账

## 开放里程碑项

| 编号 | 里程碑项 | 阶段 | 子项 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|---|
| M-98 | 测试样例行 | Phase 1 | 待登记:D-98 | e | i | 55 [3,3,1,2,3] | P1 | 待立项 | - |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
"""


GOOD_TASKS = """# 任务台账

## 开放任务

| 编号 | 任务 | 关联 | 证据（短指针） | 状态 | 去向 |
|---|---|---|---|---|---|
| T-98 | 测试样例行 | 待登记:D-98 | e | 待办 | - |

## 已完成 / 已转出（索引）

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


# ---------------------------------------------------------------------------
# 事件面（ledger-event-store）：append 三态 + 写入即提交两态
# ---------------------------------------------------------------------------

import json
import subprocess  # noqa: E402

EVENT_OK = {
    "ts": "2026-11-20T23:00:00+08:00",
    "actor": "ledger-test",
    "type": "register",
    "ledger": "F",
    "id": "F-01",
    "stage": "pre-dispatch",
    "payload": {
        "编号": "F-01", "领域": "skill", "问题": "测试事件", "证据（短指针）": "测试",
        "影响": "测试", "评分": "10 [1,1,1,1,1]", "优先级": "P2", "状态": "待修", "去向": "测试",
        "change": "ledger-event-store", "note": "测试事件",
    },
}


def _event_file(root):
    return root / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl"


def test_append_appended_duplicate_conflict_invalid(tmp_path):
    # appended：新事件文件创建、单行落盘
    first = ledger.append_event(tmp_path, dict(EVENT_OK))
    assert first["ok"] is True and first["status"] == "appended", first["findings"]
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 1
    # duplicate：幂等键 (ts,id,type) 命中 -> ok 且不重复追加
    again = ledger.append_event(tmp_path, dict(EVENT_OK))
    assert again["ok"] is True and again["status"] == "duplicate"
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 1
    # conflict：expect 与当前文件状态失配 -> 停，不改文件
    stale = ledger.event_state(_event_file(tmp_path))
    stale["size"] += 1  # 人为过期
    other = {**EVENT_OK, "id": "F-02"}
    hit = ledger.append_event(tmp_path, other, expect=stale)
    assert hit["ok"] is False and hit["status"] == "conflict"
    assert "check-aind-set 失配" in hit["findings"][0]
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 1
    # conflict 之后同一事件正常追加（无 expect）应成功 -> 行数 2
    retried = ledger.append_event(tmp_path, other)
    assert retried["ok"] is True and retried["status"] == "appended"
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 2
    # invalid：type 出闭集 -> 拒收且不落盘
    bad = {**EVENT_OK, "id": "F-03", "type": "merge"}
    invalid = ledger.append_event(tmp_path, bad)
    assert invalid["ok"] is False and invalid["status"] == "invalid"
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 2


def test_append_schema_closesets(tmp_path):
    for field, value in (("ledger", "X"), ("stage", "someday"), ("id", "F1")):
        bad = {**EVENT_OK, field: value}
        result = ledger.append_event(tmp_path, bad)
        assert result["status"] == "invalid"
        assert any(field in f for f in result["findings"])


def _git_repo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=str(tmp_path), check=True)
    for key, value in (("user.name", "ledger-test"), ("user.email", "ledger@test.local")):
        subprocess.run(["git", "-C", str(tmp_path), "config", key, value], check=True)
    repo = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "init"], check=True)
    return repo


def test_commit_event_success(tmp_path):
    repo = _git_repo(tmp_path)
    result = ledger.append_event(repo, dict(EVENT_OK))
    assert result["ok"] is True
    commit = ledger.commit_event(repo, EVENT_OK, result)
    assert commit["ok"] is True, commit["findings"]
    assert commit["commit"] == "docs(ledger): register F-01 -> ledger-event-store"
    log = subprocess.run(
        ["git", "-C", str(repo), "log", "--oneline", "-1"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert "docs(ledger): register F-01" in log.stdout
    status = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert status.stdout.strip() == ""


def test_commit_event_failure_rolls_back(tmp_path, monkeypatch):
    repo = _git_repo(tmp_path)
    result = ledger.append_event(repo, dict(EVENT_OK))
    assert result["ok"] is True
    real_run = subprocess.run

    def fake_run(args, **kwargs):
        if args[:2] == ["git", "-C"] and "commit" in args:
            return real_run(["git", "-C", str(repo), "commit", "--bogus-flag"], **kwargs)
        return real_run(args, **kwargs)

    monkeypatch.setattr(ledger.subprocess, "run", fake_run)
    commit = ledger.commit_event(repo, EVENT_OK, result)
    assert commit["ok"] is False
    assert commit["rolled_back"] is True
    assert not _event_file(repo).exists() or "F-01" not in _event_file(repo).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# render（事件流 -> 只读投影）
# ---------------------------------------------------------------------------

def _seed_events(root, events):
    root_dir = root / "dev-notes" / "ledger" / "events"
    root_dir.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(e, ensure_ascii=False, sort_keys=True) for e in events]
    (root_dir / "events-2026-11.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _f_register(item, extra=None):
    return {
        "ts": f"2026-11-20T0{len(item)}:00:00+08:00", "actor": "t", "type": "register",
        "ledger": "F", "id": item, "stage": "pre-dispatch",
        "payload": {
            "编号": item, "领域": "skill", "问题": "测试问题——含中文长单元格与标点、",
            "证据（短指针）": "report.md:12", "影响": "影响面说明", "评分": "40 [2,3,1,1,3]",
            "优先级": "P2", "状态": "待修", "去向": "-",
        },
    }


def test_render_full_chain_dispatch_close(tmp_path):
    events = [
        _f_register("F-01"),
        _f_register("F-02"),
        {**EVENT_OK, "type": "dispatch", "id": "F-01",
         "payload": {"状态": "已派发(c9)", "去向": "承接: 2026.11.20-x/x/feature/x", "change": "c9"}},
        {"ts": "2026-11-20T09:00:00+08:00", "actor": "t", "type": "close", "ledger": "F",
         "id": "F-01", "stage": "post-merge",
         "payload": {"一句话": "已修", "关闭依据（change / commit）": "c9（merge abc）", "关闭日": "2026-11-20"}},
        {"ts": "2026-11-20T10:00:00+08:00", "actor": "t", "type": "register", "ledger": "D",
         "id": "D-01", "stage": "pre-dispatch",
         "payload": {"编号": "D-01", "需求": "需求行", "证据（短指针）": "e", "影响": "i",
                     "评分": "42 [2,2,3,2,1]", "优先级": "P2", "状态": "待立项", "去向": "-"}},
    ]
    _seed_events(tmp_path, events)
    rendered = ledger.render_ledgers(tmp_path)
    assert rendered["findings"] == []
    f_text = rendered["F"]
    assert "## 开放问题" in f_text and "## 已关闭（索引）" in f_text
    assert "| F-02 |" in f_text and "F-01" not in f_text.split("## 已关闭")[0].split("| F-01 |")[-1]
    assert "| F-01 | 已修 | c9（merge abc） | 2026-11-20 |" in f_text
    d_text = rendered["D"]
    assert "| D-01 | 需求行 | e | i | 42 [2,2,3,2,1] | P2 | 待立项 | - |" in d_text
    # 投影口径：无 BOM、无 CR（LF）
    raw = ledger.render_ledger(tmp_path, "F").encode("utf-8")
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw


def test_render_escapes_pipe_and_keeps_long_cell(tmp_path):
    row = _f_register("F-09")
    row["payload"]["去向"] = "承接: x/x/feature/x；备注含竖线 | 与长文本" + "很" * 120
    _seed_events(tmp_path, [row])
    text = ledger.render_ledger(tmp_path, "F")
    assert "\\|" in text
    assert "很" * 120 in text


def test_render_findings_on_bad_line_and_orphan_update(tmp_path):
    events_dir = tmp_path / "dev-notes" / "ledger" / "events"
    events_dir.mkdir(parents=True)
    bad = '{"ts": "2026-11-20T00:00:00+08:00", "id": "F-01"'  # 截断 JSON
    orphan = json.dumps({**EVENT_OK, "type": "update", "id": "F-77",
                         "payload": {"状态": "暂缓"}}, ensure_ascii=False)
    (events_dir / "events-2026-11.jsonl").write_text(
        json.dumps(_f_register("F-01"), ensure_ascii=False) + "\n" + bad + "\n" + orphan + "\n",
        encoding="utf-8",
    )
    rendered = ledger.render_ledgers(tmp_path)
    assert len(rendered["findings"]) == 2
    assert any("不可解析" in f for f in rendered["findings"])
    assert any("未登记" in f for f in rendered["findings"])


# ---------------------------------------------------------------------------
# checker 对拍（投影 ≡ render）：迁移前跳过 / 迁移后全量
# ---------------------------------------------------------------------------

import check_demand_backlog as _check_demand  # noqa: E402
import check_issue_ledger as _check_issue  # noqa: E402


def test_render_mismatch_skipped_before_migration(tmp_path):
    """事件流未建：md 仍是事实面，checker 走纯结构断言（现状双绿）。"""
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    findings, rc = _check_issue.check(root / "dev-notes" / "issues.md")
    assert rc == 0 and findings == []
    findings, rc = _check_demand.check(root / "dev-notes" / "backlog.md")
    assert rc == 0 and findings == []


def test_render_mismatch_green_after_render(tmp_path):
    """迁移形态：事件流 + md=render 产物 -> 对拍绿。"""
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    _seed_events(root, [_f_register("F-98"), _f_register("F-99")])
    rendered = ledger.render_to_files(root)
    assert rendered["ok"], rendered["findings"]
    findings, rc = _check_issue.check(root / "dev-notes" / "issues.md")
    assert rc == 0, findings
    findings, rc = _check_demand.check(root / "dev-notes" / "backlog.md")
    assert rc == 0, findings


def test_render_mismatch_red_on_single_char_edit(tmp_path):
    """手改投影单字符 -> 对拍红且报首差异行（F-68/F-119 同类损伤的机械守卫）。"""
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    _seed_events(root, [_f_register("F-98")])
    assert ledger.render_to_files(root)["ok"]
    issues_path = root / "dev-notes" / "issues.md"
    text = issues_path.read_text(encoding="utf-8")
    issues_path.write_text(text.replace("40 [2,3,1,1,3]", "41 [2,3,1,1,3]"), encoding="utf-8")
    findings, rc = _check_issue.check(issues_path)
    assert rc == 1
    assert any("首差异行" in f for f in findings)


def test_render_mismatch_red_on_table_break(tmp_path):
    """F-119 回归：断表空行在投影形态下=与 render 失配 -> 红（守卫面收敛）。"""
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    _seed_events(root, [_f_register("F-98"), _f_register("F-97")])
    assert ledger.render_to_files(root)["ok"]
    issues_path = root / "dev-notes" / "issues.md"
    text = issues_path.read_text(encoding="utf-8")
    marker = text.index("| F-97 |")
    issues_path.write_text(text[:marker] + "\n" + text[marker:], encoding="utf-8")
    findings, rc = _check_issue.check(issues_path)
    assert rc == 1
    assert any("投影与事件流失配" in f for f in findings)


def test_render_output_has_continuous_tables(tmp_path):
    """F-119 原义回归：render 产出的每个表格块自带表头与分隔行（断表不可能）。"""
    _seed_events(tmp_path, [_f_register("F-01"), _f_register("F-02")])
    text = ledger.render_ledger(tmp_path, "F")
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.startswith("|"):
            current.append(line)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    assert len(blocks) == 2  # 开放表 + 已关闭索引表
    for block in blocks:
        assert block[0].startswith("| 编号")
        assert set(block[1]) <= {"|", "-"}


# ---------------------------------------------------------------------------
# 存量迁移（md -> 初始事件流）
# ---------------------------------------------------------------------------

MIGRATION_ISSUES = """# 问题台账

（导语略——迁移守恒只对表格区）

## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|
| F-10 | 规范 | 迁移样例甲 | e1 | i1 | 50 [2,4,1,2,4] | P1 | 待修 | - |
| F-11 | 入口 | 迁移样例乙 | e2 | i2 | 55 [4,2,1,3,4] | P1 | 已派发(c1) | 承接: it-x/w-x/feature/x |

## 已关闭（索引）

| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |
|---|---|---|---|
| F-01 | 已修 | close-x（merge abc） | 2026-11-12 |
"""

MIGRATION_BACKLOG = """# 需求台账

（导语略）

## 开放需求

| 编号 | 需求 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| D-03 | 迁移样例丙 | e3 | i3 | 42 [2,2,3,2,1] | P2 | 暂缓 | 复议触发点：x |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| D-14 | 已拒绝 | 被取代 | 理由：方向废弃 | 2026-11-18 |
"""


def test_migrate_dry_run_invariants_green(tmp_path):
    root = _make_repo(tmp_path, MIGRATION_ISSUES, MIGRATION_BACKLOG)
    proc = subprocess.run(
        [sys.executable, str(root / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"),
         "migrate", "--root", str(root), "--dry-run"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    result = json.loads(proc.stdout)
    assert result["events"] == 5  # F 开放2 + F 索引1 + D 开放1 + D 索引1
    assert result["invariants_ok"] is True
    assert not (root / "dev-notes" / "ledger" / "events").exists()  # dry-run 不落盘


def test_migrate_rejects_second_run(tmp_path):
    root = _make_repo(tmp_path, MIGRATION_ISSUES, MIGRATION_BACKLOG)
    _seed_events(root, [_f_register("F-98")])
    proc = subprocess.run(
        [sys.executable, str(root / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"),
         "migrate", "--root", str(root)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 1
    assert any("二次迁移" in f for f in json.loads(proc.stdout)["findings"])


def test_migrate_full_run_render_and_check(tmp_path):
    root = _make_repo(tmp_path, MIGRATION_ISSUES, MIGRATION_BACKLOG)
    proc = subprocess.run(
        [sys.executable, str(root / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"),
         "migrate", "--root", str(root)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    result = json.loads(proc.stdout)
    assert result["render_ok"] is True
    # 事件流在位、md 已变 render 产物（含投影声明）、checker 对拍绿
    assert _event_file(root).read_text(encoding="utf-8").count("\n") == 5
    for name in ("issues.md", "backlog.md"):
        text = (root / "dev-notes" / name).read_text(encoding="utf-8")
        assert "只读投影" in text and "**版本**：e5" in text
        assert not text.encode("utf-8").startswith(b"\xef\xbb\xbf")
    findings, rc = _check_issue.check(root / "dev-notes" / "issues.md")
    assert rc == 0, findings
    findings, rc = _check_demand.check(root / "dev-notes" / "backlog.md")
    assert rc == 0, findings


def test_migrate_red_on_illegal_score(tmp_path):
    bad = MIGRATION_ISSUES.replace("50 [2,4,1,2,4]", "五十分")  # 评分记法非法
    root = _make_repo(tmp_path, bad, MIGRATION_BACKLOG)
    proc = subprocess.run(
        [sys.executable, str(root / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"),
         "migrate", "--root", str(root), "--dry-run"],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 1
    assert any("评分记法非法" in f for f in json.loads(proc.stdout)["findings"])


# ---------------------------------------------------------------------------
# query / stats（D-11 查询面）
# ---------------------------------------------------------------------------

def _seed_query_fixture(root):
    f11 = _f_register("F-11")
    f11["payload"].update({"评分": "66 [4,3,4,2,3]", "优先级": "P1"})
    events = [
        _f_register("F-10"),
        f11,
        {**EVENT_OK, "ts": "2026-11-01T00:00:00+08:00", "type": "dispatch", "id": "F-11",
         "payload": {"状态": "已派发(c1)", "去向": "承接: it-x/w-x/feature/x", "change": "c1"}},
        {**EVENT_OK, "ts": "2026-10-01T00:00:00+08:00", "type": "register", "id": "F-99",
         "payload": {**_f_register("F-99")["payload"]}},
        {"ts": "2026-11-20T10:00:00+08:00", "actor": "t", "type": "register", "ledger": "D",
         "id": "D-01", "stage": "pre-dispatch",
         "payload": {"编号": "D-01", "需求": "需求行", "证据（短指针）": "e", "影响": "i",
                     "评分": "42 [2,2,3,2,1]", "优先级": "P2", "状态": "待立项", "去向": "-"}},
    ]
    _seed_events(root, events)


def test_query_summary_counts_and_grouping(tmp_path):
    """F-185：query 摘要计数 / 状态前缀分组 / top-N；filters 原值回显。"""
    _seed_query_fixture(tmp_path)
    rows = ledger.query_ledger(tmp_path, ledger_key="F", priority="P1")
    summary = ledger.build_query_summary(rows, {"ledger": "F", "priority": "P1"}, tmp_path, top_n=1)
    assert summary["count"] == len(rows) == 1
    assert summary["filters"] == {"ledger": "F", "priority": "P1"}
    assert summary["by_ledger"]["F"] == 1
    assert all("(" not in key and "（" not in key for key in summary["by_status"])
    assert summary["by_priority"]["P1"] == 1
    assert len(summary["top"]) == 1


def test_query_filters_and_sort(tmp_path):
    _seed_query_fixture(tmp_path)
    all_rows = ledger.query_ledger(tmp_path)
    assert {r["id"] for r in all_rows} == {"F-10", "F-11", "F-99", "D-01"}
    by_ledger = ledger.query_ledger(tmp_path, ledger_key="F")
    assert {r["id"] for r in by_ledger} == {"F-10", "F-11", "F-99"}
    dispatched = ledger.query_ledger(tmp_path, status="已派发")
    assert [r["id"] for r in dispatched] == ["F-11"]
    by_domain = ledger.query_ledger(tmp_path, domain="skill")
    assert {r["id"] for r in by_domain} == {"F-10", "F-11", "F-99"}
    p1 = ledger.query_ledger(tmp_path, priority="P1")
    assert {r["id"] for r in p1} == {"F-11"}
    high = ledger.query_ledger(tmp_path, min_total=60)
    assert {r["id"] for r in high} == {"F-11"}  # 66 分
    picked = ledger.query_ledger(tmp_path, ids=["F-10"])
    assert [r["id"] for r in picked] == ["F-10"]
    assert ledger.query_ledger(tmp_path, domain="不存在") == []  # 空集合法
    assert all_rows[0]["total"] >= all_rows[-1]["total"]  # 降序


def test_stats_counts_and_batches(tmp_path):
    _seed_query_fixture(tmp_path)
    stats = ledger.ledger_stats(tmp_path)
    assert stats["open"] == {"F": 3, "D": 1, "M": 0, "T": 0}
    assert stats["status_distribution"]["待修"] == 2
    assert stats["status_distribution"]["已派发(c1)"] == 1
    assert stats["registers_by_month"] == {"2026-10": 1, "2026-11": 3}  # 月切分边界（F-99 在 10 月）
    assert stats["in_flight_ids"] == ["F-11"]
    assert stats["dispatch_batches"]["c1"]["ids"] == ["F-11"]


# ---------------------------------------------------------------------------
# accept 受理判定（D-15，assess 非 gate）：四态各一
# ---------------------------------------------------------------------------

def test_accept_dispositions(tmp_path):
    _seed_query_fixture(tmp_path)
    # 受理：正常候选（Q2 留人判字段）
    ok = ledger.accept(tmp_path, {"title": "新缺陷", "evidence": "scripts/run.py:42"})
    assert ok["disposition"] == "受理" and any("理念冲突" in f for f in ok["human_fields"])
    # 拒绝：证据缺失
    no_ev = ledger.accept(tmp_path, {"title": "无证据候选"})
    assert no_ev["disposition"] == "拒绝" and "Q3" in no_ev["rationale"]
    # 暂缓：证据指 norms 面
    norm_ev = ledger.accept(tmp_path, {"title": "规范问题", "evidence": "norms/core/AGENTS-docs.md:141"})
    assert norm_ev["disposition"] == "暂缓" and norm_ev["checks"]["q1"].startswith("证据指向")
    # 合并：在途同源（F-10 证据 report.md:12）
    dup = ledger.accept(tmp_path, {"title": "重复候选", "evidence": "report.md:12"})
    assert dup["disposition"] == "合并" and dup["merge_into"] == "F-10"


def test_accept_recurrence_lineage(tmp_path):
    root = _make_repo(tmp_path, MIGRATION_ISSUES, MIGRATION_BACKLOG)
    events = ledger.migrate_from_files(root)["events"]  # 先迁移出事件流（含 F-01 关闭索引）
    _seed_events(root, events)
    # F-01 已在迁移索引段（关闭依据 close-x）——同证据复发 -> 受理 + lineage
    result = ledger.accept(root, {"title": "复发样例", "evidence": "close-x（merge abc）"})
    assert result["disposition"] == "受理"
    assert result["lineage"]["first"] == "F-01" and result["lineage"]["count"] == 2


# ---------------------------------------------------------------------------
# 复发投影形态（D4 注记）与 reject 落点（4.2）
# ---------------------------------------------------------------------------

def test_render_recurrence_prefix_in_disposition(tmp_path):
    reg = _f_register("F-30")
    reg["payload"]["lineage"] = {"first": "F-24", "count": 2}
    _seed_events(tmp_path, [reg])
    text = ledger.render_ledger(tmp_path, "F")
    assert "| F-30 | skill |" in text  # 编号列保持纯 ID（ID_RE 兼容）
    assert "复发2（首次 F-24）" in text  # 注记在去向列


def test_render_reject_event_lands_in_index(tmp_path):
    reg = _f_register("F-31")
    rej = {"ts": "2026-11-20T23:00:00+08:00", "actor": "t", "type": "reject", "ledger": "F",
           "id": "F-31", "stage": "governance",
           "payload": {"一句话": "理念类不受理", "关闭依据（change / commit）": "理由：与 charter §二 冲突", "关闭日": "2026-11-20"}}
    _seed_events(tmp_path, [reg, rej])
    text = ledger.render_ledger(tmp_path, "F")
    index = text.split("## 已关闭（索引）")[-1]
    assert "| F-31 | 理念类不受理 | 理由：与 charter §二 冲突 | 2026-11-20 |" in index
    assert "| F-31 |" not in text.split("## 已关闭（索引）")[0]


# ---- ledger-write-chain：append 即渲染 + payload 必填键（D1/D2）----------------------


def test_commit_event_renders_projection_without_manual_step(tmp_path):
    """append 成功后两本投影已对齐事件流（无需手工 render）。"""
    repo = _git_repo(tmp_path)
    result = ledger.append_event(repo, dict(EVENT_OK))
    assert result["ok"] is True
    commit = ledger.commit_event(repo, dict(EVENT_OK), result)
    assert commit["ok"] is True, commit
    text = ledger.render_ledger(repo, "F")
    on_disk = (repo / "dev-notes/issues.md").read_text(encoding="utf-8")
    assert "| F-01 |" in on_disk
    assert on_disk == text


def test_validate_event_requires_payload_keys():
    """register 事件缺 编号 / 领域 -> schema 拒（不进投影）。"""
    missing_id = dict(EVENT_OK, payload={k: v for k, v in EVENT_OK["payload"].items() if k != "编号"})
    assert any("编号" in f for f in ledger.validate_event(missing_id))
    missing_domain = dict(EVENT_OK, payload={k: v for k, v in EVENT_OK["payload"].items() if k != "领域"})
    assert any("领域" in f for f in ledger.validate_event(missing_domain))


def test_validate_event_change_type_needs_change_column():
    """update 空 payload -> 拒（必须至少含一个变更列）。"""
    event = {"ts": "2026-11-20T23:00:00+08:00", "actor": "t", "type": "update", "ledger": "F",
             "id": "F-01", "stage": "pre-dispatch", "payload": {"编号": "F-01"}}
    findings = ledger.validate_event(event)
    assert any("变更列" in f for f in findings), findings


def test_dispatch_verify_entry_positions(tmp_path):
    """双入口（D4）：master 侧 ok（entry=master）；非目标树 / 非 master -> 红。"""
    repo = _git_repo(tmp_path)
    texts = ["| F-01 | 样例 |"]
    master_res = ledger.verify_dispatch_targets(repo, "demo", items=["F-01"], ledger_texts=texts)
    assert master_res["ok"] is True and master_res["entry"] == "master"
    subprocess.run(["git", "-C", str(repo), "checkout", "-q", "-b", "feature/other"], check=True)
    bad = ledger.verify_dispatch_targets(repo, "demo", items=["F-01"], ledger_texts=texts)
    assert bad["ok"] is False and bad["entry"] is None
    assert any("复核位置非法" in f for f in bad["findings"])

def test_dispatch_plan_excludes_task_ledger(tmp_path):
    """T 册不参与派发取数（design D2）：即使给了 tasks.md，候选也不含 T-*。"""
    root = _make_repo(tmp_path, GOOD_ISSUES, GOOD_BACKLOG)
    ledger_script = ROOT / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"
    proc = subprocess.run(
        [
            sys.executable, str(ledger_script), "dispatch-plan",
            "--ledger", str(root / "dev-notes" / "issues.md"),
            "--ledger", str(root / "dev-notes" / "tasks.md"),
            "--root", str(root),
        ],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert not any(row["id"].startswith("T-") for row in payload["candidates"])
    assert not any(row["id"].startswith("T-") for row in payload["rejected"])

# --- change fix-inflight-carrier-closure：承接载体四态 / 入口同构 / legacy 写入口拒收 ---


def _carrier_info(worktree="demo-tree"):
    return ledger.parse_carrier(f"承接: 2026.11.20-x/{worktree}/feature/{worktree}")


def test_classify_carrier_four_states(tmp_path):
    """四态判定顺序 legacy -> live -> dangling -> stale（design D1）。"""
    repo = _git_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "branch", "feature/demo-tree"], check=True)
    info = _carrier_info()
    tree = repo / ".agents" / "worktrees" / "demo-tree"

    tree.mkdir(parents=True)
    live = ledger._classify_carrier(repo, info)
    assert live == {"state": "live", "worktree_exists": True, "branch_exists": True}

    tree.rmdir()
    dangling = ledger._classify_carrier(repo, info)
    assert dangling == {"state": "dangling", "worktree_exists": False, "branch_exists": True}

    subprocess.run(["git", "-C", str(repo), "branch", "-D", "feature/demo-tree"], check=True)
    stale = ledger._classify_carrier(repo, info)
    assert stale == {"state": "stale", "worktree_exists": False, "branch_exists": False}

    legacy = ledger._classify_carrier(repo, ledger.parse_carrier("承接: 历史（原去向：closeout-chain-gaps）"))
    assert legacy["state"] == "legacy"


def test_derive_in_flight_entries_agree_on_assignment_state(tmp_path):
    """md 兜底入口与事件源入口对同一现场产同构 assignment_state（design D6）。"""
    issues = GOOD_ISSUES.replace(
        "| F-98 | skill | 测试样例行 | e | i | 30 [2,1,0,1,5] | P2 | 已派发(c1) | 承接: it-x/w-x/feature/c1 |",
        "| F-91 | skill | 活行 | e | i | 30 [2,1,0,1,5] | P2 | 已派发(c1) | 承接: it/live-tree/feature/live-tree |\n"
        "| F-92 | skill | 死行 | e | i | 30 [2,1,0,1,5] | P2 | 已派发(c2) | 承接: it/dead-tree/feature/dead-tree |",
    )
    md_root = _make_repo(tmp_path / "md", issues, GOOD_BACKLOG)
    (md_root / ".agents" / "worktrees" / "live-tree").mkdir(parents=True)
    md_text = (md_root / "dev-notes" / "issues.md").read_text(encoding="utf-8")
    md_derived = ledger.derive_in_flight([md_text], root=md_root)
    md_states = {c["id"]: c["assignment_state"] for c in md_derived["carriers"]}
    assert md_states == {"F-91": "live", "F-92": "stale"}
    assert md_derived["ids"] == {"F-91"}
    assert any("载体已回收" in a for a in md_derived["anomalies"])
    assert not any("分支仍在" in a for a in md_derived["anomalies"])

    ev_root = tmp_path / "ev"
    ev_root.mkdir()
    ev_repo = _git_repo(ev_root)
    (ev_repo / ".agents" / "worktrees" / "live-tree").mkdir(parents=True)
    _seed_events(ev_repo, [
        _f_register("F-91"), _f_register("F-92"),
        {"ts": "2026-11-20T11:00:00+08:00", "actor": "t", "type": "dispatch", "ledger": "F", "id": "F-91",
         "stage": "dispatch", "payload": {"编号": "F-91", "状态": "已派发(c1)",
                                         "去向": "承接: it/live-tree/feature/live-tree", "change": "c1"}},
        {"ts": "2026-11-20T12:00:00+08:00", "actor": "t", "type": "dispatch", "ledger": "F", "id": "F-92",
         "stage": "dispatch", "payload": {"编号": "F-92", "状态": "已派发(c2)",
                                         "去向": "承接: it/dead-tree/feature/dead-tree", "change": "c2"}},
    ])
    ev_derived = ledger.derive_in_flight_from_events(ev_repo)
    ev_states = {c["id"]: c["assignment_state"] for c in ev_derived["carriers"]}
    assert ev_states == md_states
    assert ev_derived["ids"] == {"F-91"}


def test_validate_event_rejects_new_legacy_carrier():
    """写入口拒收新增 `承接: 历史…`；迁移前存量读取仍放行（design D4）。"""
    event = {
        **EVENT_OK,
        "type": "dispatch", "id": "F-08", "stage": "dispatch",
        "payload": {"编号": "F-08", "状态": "已派发(c1)",
                    "去向": "承接: 历史（原去向：closeout-chain-gaps）", "change": "c1"},
    }
    findings = ledger.validate_event(event)
    assert any("历史" in f for f in findings)
    info = ledger.parse_carrier("承接: 历史（原去向：closeout-chain-gaps）")
    assert info["legacy"] is True and info["problems"] == []


# --- change ledger-reversal-linkage：决策反转可追溯（F-206）三处机制 ---
# 用例形态跟随 :847-860 validate_event 用例与 _seed_events 事件流沙箱（test_ledger_retype.py:34-40 同构）。


def _d_register(item, evidence="e"):
    return {
        "ts": f"2026-11-20T09:00:00+08:00", "actor": "t", "type": "register", "ledger": "D",
        "id": item, "stage": "pre-dispatch",
        "payload": {"编号": item, "需求": "样例需求", "证据（短指针）": evidence, "影响": "i",
                    "评分": "30 [2,1,0,1,5]", "优先级": "P2", "状态": "待立项", "去向": "-"},
    }


def _d_close(item, evidence_key="依据", evidence="成本侧裁决"):
    return {
        "ts": "2026-11-20T10:00:00+08:00", "actor": "t", "type": "close", "ledger": "D",
        "id": item, "stage": "post-merge",
        "payload": {"编号": item, "结果": "已交付", "一句话": "已交付",
                    evidence_key: evidence, "日期": "2026-11-20"},
    }


def test_validate_event_close_reject_requires_evidence():
    """① close / reject payload 依据键（经 _closed_cell 归一）为空 -> finding（append 层拒收）。"""
    close = _d_close("D-06", evidence_key="__无依据键__", evidence="")
    del close["payload"]["__无依据键__"]
    assert any("缺依据" in f for f in ledger.validate_event(close))
    reject = _d_close("D-06", evidence_key="__无依据键__", evidence="")
    del reject["payload"]["__无依据键__"]
    reject.update({"type": "reject", "payload": {k: v for k, v in reject["payload"].items() if k != "结果"}})
    assert any("缺依据" in f for f in ledger.validate_event(reject))
    ok_cell_key = _d_close("D-06", evidence_key="依据（change / 理由）")
    assert not any("缺依据" in f for f in ledger.validate_event(ok_cell_key))
    ok_generic_key = _d_close("D-06", evidence_key="依据")
    assert not any("缺依据" in f for f in ledger.validate_event(ok_generic_key))


def test_replay_close_appends_linked_ledgers(tmp_path):
    """② close / reject payload 带「关联台账」键 -> 索引行依据列追加「；关联台账：<ids>」。"""
    reg = _d_register("D-11")
    rej = {
        "ts": "2026-11-20T10:00:00+08:00", "actor": "t", "type": "reject", "ledger": "D",
        "id": "D-11", "stage": "post-merge",
        "payload": {"编号": "D-11", "一句话": "已拒绝", "依据": "成本侧裁决",
                    "日期": "2026-11-20", "关联台账": "D-06, D-20"},
    }
    _seed_events(tmp_path, [reg, rej])
    replayed = ledger.replay_ledger(tmp_path, "D")
    assert replayed["findings"] == []
    cells = {row["id"]: row["cells"] for row in replayed["closed_rows"]}["D-11"]
    # D 册 closed_header[3] = 依据（change / 理由）；顿号连接、去空格
    assert cells[3] == "成本侧裁决；关联台账：D-06、D-20"


def test_validate_event_rejects_bad_linked_ids():
    """② 「关联台账」键内非法编号 -> finding；键缺席不校验。"""
    event = _d_close("D-06")
    assert ledger.validate_event(event) == []
    event["payload"]["关联台账"] = "D-06, xx, D-20"
    findings = ledger.validate_event(event)
    assert any("关联台账" in f and "xx" in f for f in findings), findings
    ok = _d_close("D-07")
    ok["payload"]["关联台账"] = "D-06,D-20"
    assert not any("关联台账" in f for f in ledger.validate_event(ok))


def test_replay_close_without_key_unchanged(tmp_path):
    """② 无「关联台账」键不动作——存量索引行（无 register）与存量投影零变化。"""
    rej = {
        "ts": "2026-11-20T10:00:00+08:00", "actor": "t", "type": "reject", "ledger": "D",
        "id": "D-06", "stage": "post-merge",
        "payload": {"编号": "D-06", "一句话": "已拒绝", "依据": "成本侧裁决",
                    "日期": "2026-11-20"},
    }
    _seed_events(tmp_path, [rej])
    replayed = ledger.replay_ledger(tmp_path, "D")
    cells = {row["id"]: row["cells"] for row in replayed["closed_rows"]}["D-06"]
    assert cells[3] == "成本侧裁决"


def test_update_note_on_closed_row_lands_in_projection(tmp_path):
    """③ 终态注记通道：update 仅依据键作用于已关闭行 -> append 放行且落投影。"""
    _seed_events(tmp_path, [_d_register("D-11"), _d_close("D-11")])
    note = {
        "ts": "2026-11-20T11:00:00+08:00", "actor": "t", "type": "update", "ledger": "D",
        "id": "D-11", "stage": "governance",
        "payload": {"编号": "D-11",
                    "依据": "成本侧裁决；改判：D-20 + split-skills-single-mode（交付证伪拒绝理由）"},
    }
    result = ledger.append_event(tmp_path, note)
    assert result["ok"] is True and result["status"] == "appended", result
    rendered = ledger.render_ledger(tmp_path, "D")
    assert "改判：D-20 + split-skills-single-mode" in rendered
    assert "成本侧裁决" in rendered  # 同一单元格保留原依据


def test_append_rejects_note_keys_on_open_row(tmp_path):
    """③ 注记键 [禁止] 作用于开放行（防静默忽略漂移）-> append 拒。"""
    _seed_events(tmp_path, [_d_register("D-11")])
    note = {
        "ts": "2026-11-20T11:00:00+08:00", "actor": "t", "type": "update", "ledger": "D",
        "id": "D-11", "stage": "pre-dispatch",
        "payload": {"编号": "D-11", "依据": "xxx"},
    }
    result = ledger.append_event(tmp_path, note)
    assert result["ok"] is False and result["status"] == "invalid"
    assert any("开放行" in f for f in result["findings"])


def test_append_rejects_change_keys_on_closed_row(tmp_path):
    """③ update 作用于已关闭行越键（状态等开放行键）-> append 拒、不入流。"""
    _seed_events(tmp_path, [_d_register("D-11"), _d_close("D-11")])
    bad = {
        "ts": "2026-11-20T11:00:00+08:00", "actor": "t", "type": "update", "ledger": "D",
        "id": "D-11", "stage": "governance",
        "payload": {"编号": "D-11", "状态": "待立项"},
    }
    result = ledger.append_event(tmp_path, bad)
    assert result["ok"] is False and result["status"] == "invalid"
    assert any("越键" in f for f in result["findings"])
    assert _event_file(tmp_path).read_text(encoding="utf-8").count("\n") == 2


def test_grade_on_closed_row_still_ignored(tmp_path):
    """③ grade 对已关闭行维持拒（replay 记未登记 finding，已关闭行不被改动）。"""
    _seed_events(tmp_path, [_d_register("D-11"), _d_close("D-11")])
    grade = {
        "ts": "2026-11-20T11:00:00+08:00", "actor": "t", "type": "grade", "ledger": "D",
        "id": "D-11", "stage": "pre-dispatch",
        "payload": {"编号": "D-11", "评分": "55 [3,3,1,2,3]", "优先级": "P1"},
    }
    result = ledger.append_event(tmp_path, grade)
    assert result["ok"] is True  # append 层维持现行为（grade 无目标行校验）
    replayed = ledger.replay_ledger(tmp_path, "D")
    assert any("未登记即 grade" in f for f in replayed["findings"])
    cells = {row["id"]: row["cells"] for row in replayed["closed_rows"]}["D-11"]
    assert cells[3] == "成本侧裁决"  # 依据列未被 grade 改动
