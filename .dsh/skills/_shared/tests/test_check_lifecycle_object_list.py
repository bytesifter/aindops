#!/usr/bin/env python3
"""check_lifecycle_object_list 的正 / 负样例单测。

不依赖真实仓库文件：用临时目录构造契约 + 实例，直接调 main()。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_lifecycle_object_list import (  # noqa: E402
    iter_json_files,
    parse_contract,
    validate_instance,
)

CONTRACT = """# 生命周期对象契约

## 二、A 对象生命周期表

| object_type | lifetime | owner | produced_by | consumed_by | close_disposition | identity_kind | identity_pattern | authority | validation |
|---|---|---|---|---|---|---|---|---|---|
| session | ephemeral | host | qualify | merge | archive | session-id | 宿主生成 | inventory | archivedSessionIds |
| k8s-ns | ephemeral | machine | up | collect | reclaim | name | ns 规则 | deploy | validate-identity |

## 三、B 动作表

| action_id | phase | consumes | produces | executor | requires | requirement | skip_policy | evidence | failure |
|---|---|---|---|---|---|---|---|---|---|
| validate-identity | admit | feature-branch | 校验结论 | admit | — | required | 无 | 记录 | 停 |
| handoff | admit | session | 待归档清单 | admit | merge | required | 无会话 → not_applicable | 清单 | blocked-host |
| archive-session | admit | session | 已归档会话 | host UI | handoff | required | 无 | archivedSessionIds | blocked-host |
| reclaim | admit | k8s-ns | deleted | entry | merge | required | 对象不存在 → not_applicable | 四态 | 不应删 |
| audit | tidy | ephemeral 孤儿 | 盘点发现 | tidy | — | required | 无 | 报告 | 未观测 |
| delete | discard | 经授权孤儿 | deleted | discard | audit | required | 无候选 → not_applicable | 报告 | 停 |
| release | release | master-commit | release-artifact | release | push-master | manual | 无版本计划 → not_applicable | tag | 失败 |
"""


@pytest.fixture()
def ctx(tmp_path: Path):
    ref = tmp_path / "lifecycle-object-contract.md"
    ref.write_text(CONTRACT, encoding="utf-8")
    objects, actions, issues, _ = parse_contract(ref)
    assert issues == []
    return objects, actions


def obj(**kw):
    base = {
        "object_id": "o1",
        "object_type": "session",
        "identity_value": "ses_x",
        "lifetime": "ephemeral",
        "owner": "host",
        "stage": "admit",
        "state": "pending-archive",
        "last_action": "handoff",
        "next_action": "archive-session",
        "evidence": "ev",
        "blocked": None,
        "skip_reason": None,
        "skip_authority": None,
    }
    base.update(kw)
    return base


def test_valid_session_row(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(), 0, objects, actions, "t", issues)
    assert issues == []


def test_frozen_terminal_row_accepts_historical_action_alias(ctx):
    """F-191：冻结终态行可用 B 表历史动作名 recycle（别名归一为 reclaim）。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(
        obj(
            object_type="k8s-ns",
            identity_value="ns-x",
            lifetime="ephemeral",
            owner="machine",
            state="reclaimed",
            last_action="recycle",
            next_action=None,
        ),
        0, objects, actions, "t", issues,
    )
    assert issues == [], issues


def test_non_terminal_row_rejects_historical_action_alias(ctx):
    """别名只对终态行生效：非终态写 recycle 仍判红。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(
        obj(
            object_type="k8s-ns",
            identity_value="ns-x",
            lifetime="ephemeral",
            owner="machine",
            state="active",
            last_action="recycle",
            next_action=None,
        ),
        0, objects, actions, "t", issues,
    )
    assert any("未在 B 表声明" in f and "recycle" in f for f in issues), issues


def test_terminal_row_rejects_unknown_action(ctx):
    """别名表之外的未知动作在终态行仍判红。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(
        obj(
            object_type="k8s-ns",
            identity_value="ns-x",
            lifetime="ephemeral",
            owner="machine",
            state="reclaimed",
            last_action="purge",
            next_action=None,
        ),
        0, objects, actions, "t", issues,
    )
    assert any("未在 B 表声明" in f and "purge" in f for f in issues), issues


def test_iter_json_files_iteration_filter(tmp_path: Path):
    """`--iteration` 只校当前迭代；缺省全仓（change scope-iteration-gates D2）。

    根内放两份实例：当前迭代合规、历史迭代不合规——缺省全仓 rc=1；
    `--iteration <当前>` rc=0（历史债不进入本轮门禁）。
    """
    from check_lifecycle_object_list import main

    root = tmp_path
    ref_dir = root / "skills" / "_shared" / "references"
    ref_dir.mkdir(parents=True)
    (ref_dir / "lifecycle-object-contract.md").write_text(CONTRACT, encoding="utf-8")

    cur = root / "dev-notes" / "feature" / "2026.11.26-current"
    cur.mkdir(parents=True)
    valid_row = {
        "object_id": "s1",
        "object_type": "session",
        "identity_value": "ses_x",
        "lifetime": "ephemeral",
        "owner": "host",
        "stage": "admit",
        "state": "pending-archive",
        "last_action": "handoff",
        "next_action": "archive-session",
        "evidence": "ev",
        "blocked": None,
        "skip_reason": None,
        "skip_authority": None,
    }
    (cur / "lifecycle.json").write_text(
        json.dumps({"iteration": "2026.11.26-current", "branch": "feature/current",
                    "run_id": "x", "objects": [valid_row]}, ensure_ascii=False),
        encoding="utf-8",
    )

    old = root / "dev-notes" / "feature" / "2026.11.20-old"
    old.mkdir(parents=True)
    bad_row = dict(valid_row, object_id="s2", next_action="-")
    (old / "lifecycle.json").write_text(
        json.dumps({"iteration": "2026.11.20-old", "branch": "feature/old",
                    "run_id": "x", "objects": [bad_row]}, ensure_ascii=False),
        encoding="utf-8",
    )

    assert main(["prog", str(root)]) == 1
    assert main(["prog", str(root), "--iteration", "2026.11.26-current"]) == 0
    assert iter_json_files(root, "2026.11.26-current") == [cur / "lifecycle.json"]


def test_target_worktree_detached_identity_passes(tmp_path: Path):
    """F-85：A 表 identity_pattern 泛化为 `<worktree-name>` 后，detached 路径实例合法。

    detached 树没有 `<branch>` 段可填，故闭集校验不得因「无名分支」判非法。
    """
    extra = (
        "| target-worktree | ephemeral | machine | qualify | merge | reclaim | path | "
        "`~/.andops/worktrees/<project>/<worktree-name>` | deploy | validate-identity |"
    )
    contract = CONTRACT.replace(
        "| k8s-ns | ephemeral | machine | up | collect | reclaim | name | ns 规则 | deploy | validate-identity |",
        "| k8s-ns | ephemeral | machine | up | collect | reclaim | name | ns 规则 | deploy | validate-identity |\n"
        + extra,
    )
    ref = tmp_path / "lifecycle-object-contract.md"
    ref.write_text(contract, encoding="utf-8")
    objects, actions, issues, _ = parse_contract(ref)
    assert issues == []
    assert "target-worktree" in objects
    assert "<worktree-name>" in contract

    inst = obj(
        object_id="tw-detached",
        object_type="target-worktree",
        identity_value="/root/.andops/worktrees/proj/master-t2-20261115-001218",
        owner="machine",
        state="kept",
        last_action="audit",
        next_action=None,
    )
    findings: list[str] = []
    validate_instance(inst, 0, objects, actions, "f", findings)
    assert findings == []


def test_unknown_object_type(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(object_type="unicorn"), 0, objects, actions, "t", issues)
    assert any("未在 A 表声明" in i for i in issues)


def test_unknown_action(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(next_action="fly-to-moon"), 0, objects, actions, "t", issues)
    assert any("未在 B 表声明" in i for i in issues)


def test_lifetime_mismatch(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(lifetime="durable"), 0, objects, actions, "t", issues)
    assert any("lifetime 与 A 表不一致" in i for i in issues)


def test_owner_mismatch(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(owner="machine"), 0, objects, actions, "t", issues)
    assert any("owner 与 A 表不一致" in i for i in issues)


def test_bad_state(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="closed"), 0, objects, actions, "t", issues)
    assert any("state 未在状态闭集" in i for i in issues)


def test_required_cannot_skip(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(
        obj(
            state="skipped(waived)",
            next_action="archive-session",
            skip_reason="太忙",
            skip_authority="plan",
        ),
        0,
        objects,
        actions,
        "t",
        issues,
    )
    assert any("required 动作" in i for i in issues)


def test_skipped_needs_reason_and_authority(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(
        obj(state="skipped(waived)", skip_reason=None, skip_authority=None),
        0,
        objects,
        actions,
        "t",
        issues,
    )
    assert any("缺 skip_reason / skip_authority" in i for i in issues)


def test_blocked_needs_reason(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="blocked", blocked=None), 0, objects, actions, "t", issues)
    assert any("缺 blocked 原因" in i for i in issues)


def test_blocked_reason_closed_set(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="blocked", blocked="blocked-sun"), 0, objects, actions, "t", issues)
    assert any("blocked 原因非法" in i for i in issues)


def test_blocked_only_in_blocked_state(ctx):
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="active", blocked="blocked-host"), 0, objects, actions, "t", issues)
    assert any("非 blocked 状态却填了 blocked" in i for i in issues)


def test_multi_owner_cell_accepted(tmp_path: Path):
    contract = CONTRACT.replace(
        "| k8s-ns | ephemeral | machine |", "| k8s-ns | ephemeral | repo / machine |"
    )
    ref = tmp_path / "c.md"
    ref.write_text(contract, encoding="utf-8")
    objects, actions, issues, _ = parse_contract(ref)
    assert issues == []
    assert objects["k8s-ns"][1] == "repo / machine"


def test_iter_json_files_empty_when_no_instances(tmp_path: Path):
    root = tmp_path
    (root / "dev-notes" / "feature").mkdir(parents=True)
    assert iter_json_files(root) == []


def test_iter_json_files_finds_iteration_instance(tmp_path: Path):
    root = tmp_path
    it = root / "dev-notes" / "feature" / "2026.11.15-x"
    it.mkdir(parents=True)
    f = it / "lifecycle.json"
    f.write_text(json.dumps({"objects": []}), encoding="utf-8")
    assert f in iter_json_files(root)

DELETE_SESSION_OK = "| delete-session | discard | session | deleted | aind-feature-discard | archive-session | required | 未归档 → blocked | C 行 | 失败即停 |"
DELETE_SESSION_BAD = "| delete-session | discard / tidy | session | deleted | aind-feature-discard / aind-env-tidy | archive-session | required | 未归档 → blocked | C 行 | 失败即停 |"


def _contract_with(tmp_path: Path, delete_row: str):
    text = CONTRACT.replace("| audit | tidy |", delete_row + "\n| audit | tidy |")
    ref = tmp_path / "c.md"
    ref.write_text(text, encoding="utf-8")
    return parse_contract(ref)


def test_delete_session_single_owner_ok(tmp_path: Path):
    """B 表 delete-session 单 owner（discard）→ 契约解析无 issue。"""
    _, _, issues, _ = _contract_with(tmp_path, DELETE_SESSION_OK)
    assert issues == []


def test_delete_session_tidy_executor_flagged(tmp_path: Path):
    """B 表 delete-session executor 含 tidy → 与 A 表「discard 实删唯一」矛盾，判红。"""
    _, _, issues, _ = _contract_with(tmp_path, DELETE_SESSION_BAD)
    assert any("delete-session" in i for i in issues), issues


def test_blocked_shell_now_valid(ctx):
    """`blocked-shell` 入闭集后合法（载体被进程占用 / 可退避重试）。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="blocked", blocked="blocked-shell"), 0, objects, actions, "t", issues)
    assert issues == [], issues


def test_blocked_out_of_set_still_flagged(ctx):
    """闭集外原因仍红（扩项不放宽判据强度）。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(state="blocked", blocked="blocked-foo"), 0, objects, actions, "t", issues)
    assert any("blocked 原因非法" in i for i in issues), issues


def test_next_action_dash_still_flagged(ctx):
    """`next_action: "-"` 仍红（占位符不作为 null 的宽容读法）。"""
    objects, actions = ctx
    issues: list[str] = []
    validate_instance(obj(next_action="-"), 0, objects, actions, "t", issues)
    assert any("next_action" in i for i in issues), issues


# --- F-151：一行一对象 / 子会话父锚 -----------------------------------------

CHILD_A_ROW = (
    "| child-session | ephemeral | host | 宿主编排（qualify 运行） | merge | cascade | "
    "child-session-id | 宿主生成（subagent 裸 UUID） | inventory | validate-identity |"
)
CASCADE_B_ROW = (
    "| cascade | admit / tidy / discard | child-session | archived / deleted | host | "
    "archive-session | required | 父对象不在宿主账 → blocked-host | 清单 | blocked-host |"
)


def _ctx_with_rows(tmp_path: Path, a_rows=(), b_rows=()):
    """在基础契约的 A / B 表各追加行，返回 (objects, actions)。"""
    text = CONTRACT
    if a_rows:
        text = text.replace(
            "| k8s-ns | ephemeral | machine | up | collect | reclaim | name | ns 规则 | deploy | validate-identity |",
            "| k8s-ns | ephemeral | machine | up | collect | reclaim | name | ns 规则 | deploy | validate-identity |\n"
            + "\n".join(a_rows),
        )
    if b_rows:
        text = text.replace(
            "| reclaim | admit | k8s-ns | deleted | entry | merge | required | 对象不存在 → not_applicable | 四态 | 不应删 |",
            "| reclaim | admit | k8s-ns | deleted | entry | merge | required | 对象不存在 → not_applicable | 四态 | 不应删 |\n"
            + "\n".join(b_rows),
        )
    ref = tmp_path / "lifecycle-object-contract.md"
    ref.write_text(text, encoding="utf-8")
    objects, actions, issues, _ = parse_contract(ref)
    assert issues == []
    return objects, actions


def child_obj(**kw):
    base = obj(
        object_id="c1",
        object_type="child-session",
        identity_value="uuid-1",
        stage="admit",
        state="blocked",
        last_action="cascade",
        next_action="cascade",
        blocked="blocked-host",
    )
    base.update(kw)
    return base


def test_host_aggregate_identity_rejected(ctx):
    """host 对象 identity_value 聚合（`×N` / 多 id 分隔）→ 红（一行一对象）。"""
    objects, actions = ctx
    for bad in ("ses_a / ses_b", "ses ×2", "ses_a、ses_b"):
        issues: list[str] = []
        validate_instance(obj(identity_value=bad), 0, objects, actions, "t", issues)
        assert any("一行一对象" in i for i in issues), (bad, issues)


def test_child_session_missing_parent_rejected(tmp_path: Path):
    """child-session 缺 parent_object_id → 红。"""
    objects, actions = _ctx_with_rows(tmp_path, [CHILD_A_ROW], [CASCADE_B_ROW])
    issues: list[str] = []
    validate_instance(child_obj(), 0, objects, actions, "t", issues)
    assert any("缺 parent_object_id" in i for i in issues), issues


def test_child_session_parent_not_found_or_wrong_type_rejected(tmp_path: Path):
    """父行不在同文件（且非 blocked-host）/ 父行不是 session → 红。"""
    objects, actions = _ctx_with_rows(tmp_path, [CHILD_A_ROW], [CASCADE_B_ROW])
    issues: list[str] = []
    validate_instance(
        child_obj(
            parent_object_id="p-missing",
            state="pending-archive",
            blocked=None,
            last_action="audit",
            next_action=None,
        ),
        0, objects, actions, "t", issues, {},
    )
    assert any("指向不存在的行" in i for i in issues), issues

    issues2: list[str] = []
    siblings = {"p1": {"object_id": "p1", "object_type": "k8s-ns"}}
    validate_instance(child_obj(parent_object_id="p1"), 0, objects, actions, "t", issues2, siblings)
    assert any("不是 session" in i for i in issues2), issues2


def test_child_session_orphan_parent_allowed_when_blocked_host(tmp_path: Path):
    """父行缺席仅当 blocked=blocked-host 合法（F-138 例外：父已从宿主账消失）。"""
    objects, actions = _ctx_with_rows(tmp_path, [CHILD_A_ROW], [CASCADE_B_ROW])
    issues: list[str] = []
    validate_instance(child_obj(parent_object_id="p-gone"), 0, objects, actions, "t", issues, {})
    assert issues == [], issues


def test_non_host_aggregate_rows_not_flagged(tmp_path: Path):
    """历史 report / job 行含分隔符不误伤（聚合判据只对 host 对象生效）。"""
    a_rows = [
        "| report | durable | repo | report 动作 | 人 / 审计 | keep | path | dev-notes/governance/<ts>/ | docs | 落盘 |",
        "| job | ephemeral | machine | test --async | collect | reclaim | handle | 入口句柄 | entry | .handle |",
    ]
    objects, actions = _ctx_with_rows(tmp_path, a_rows)
    issues: list[str] = []
    validate_instance(
        obj(
            object_type="report",
            identity_value="dev-notes/a/report.md / dev-notes/b/report.md",
            lifetime="durable",
            owner="repo",
            state="kept",
            last_action=None,
            next_action=None,
        ),
        0, objects, actions, "t", issues,
    )
    assert issues == [], issues

    issues2: list[str] = []
    validate_instance(
        obj(
            object_type="job",
            identity_value="h1 / h2",
            lifetime="ephemeral",
            owner="machine",
            state="reclaimed",
            last_action="reclaim",
            next_action=None,
        ),
        0, objects, actions, "t", issues2,
    )
    assert issues2 == [], issues2


# --- F-70：stash 对象与 drop-stash -------------------------------------------

STASH_A_ROW = (
    "| stash | ephemeral | repo / machine | any（保全 / 开发） | audit / drop-stash | "
    "drop（经授权） | ref | <machine>:stash@{<n>} | git | git stash list |"
)
DROP_STASH_B_ROW = (
    "| drop-stash | discard | stash | deleted | aind-feature-discard（经 git） | audit | "
    "required | 无候选 → not_applicable；不可还原件未获授权 → blocked-human | 丢件清单 | 失败即停 |"
)


def test_stash_row_with_drop_stash_passes(tmp_path: Path):
    """F-70：stash 行（owner 多值 `repo / machine`）与 drop-stash 动作合法。

    非 host 对象不触发聚合判据（与历史 `report` / `job` 同口径）。
    """
    objects, actions = _ctx_with_rows(tmp_path, [STASH_A_ROW], [DROP_STASH_B_ROW])
    assert actions["drop-stash"]["requirement"] == "required"
    issues: list[str] = []
    validate_instance(
        obj(
            object_type="stash",
            identity_value="local:stash@{0}",
            owner="machine",
            state="pending-reclaim",
            last_action="audit",
            next_action="drop-stash",
        ),
        0, objects, actions, "t", issues,
    )
    assert issues == [], issues
