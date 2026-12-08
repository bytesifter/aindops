#!/usr/bin/env python3
"""session-ops 接线契约测试：能力槽位 / 生命周期 A/B 表 / 三个 skill 执行标准。

本文件只断言**契约文本**，不依赖真实插件工具；工具行为由 dsh-plugins 仓自测。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _row(text: str, prefix: str) -> list[str]:
    """取以 prefix 开头的数据行并切分为单元格。"""
    for line in text.splitlines():
        if line.startswith(prefix):
            return [cell.strip() for cell in line.strip().strip("|").split("|")]
    raise AssertionError(f"未找到表格行：{prefix}")


# ---------------------------------------------------------------- 1. 能力与安全


def test_inventory_capability_declares_tool_channel_with_fallback():
    text = _read("skills/_shared/references/inventory-contract.md")
    cells = _row(text, "| dsh |")
    row = " | ".join(cells)
    assert "archive_session" in row
    assert "delete_session" in row
    assert "host-ui" in row
    assert "当前会话实际可用工具" in text
    assert "dsh 的 `sessions` 删除仍为" not in text


def test_reclaim_contract_session_channel():
    text = _read("skills/_shared/references/reclaim-contract.md")
    assert "archive-session" in text
    assert "delete-session" in text
    assert "回退" in text
    assert "人经宿主 UI 归档" not in text


def test_safety_redlines_distinguish_tool_channel_from_file_delete():
    text = _read("skills/_shared/references/safety-redlines.md")
    assert "delete_session" in text
    assert "宿主工具" in text
    assert "~/.dsh/sessions" in text


# ------------------------------------------------- 2. A / B / C 生命周期契约


def test_lifecycle_session_close_disposition_allows_authorized_delete():
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    cells = _row(text, "| session |")
    assert "archive" in cells[5]
    assert "delete" in cells[5]


def test_lifecycle_archive_session_executor_includes_skills_and_tool():
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    cells = _row(text, "| archive-session |")
    assert "aind-feature-admit" in cells[4]
    assert "aind-env-tidy" in cells[4]
    assert "工具" in cells[4]
    assert "人" in cells[4]


def test_lifecycle_delete_session_action_row():
    """F-172（重裁 F-94 D1）：`delete-session` 归 discard **单 owner**（phase=discard、
    executor 仅 aind-feature-discard），前置增「闲置 ≥ `idle_days`（删除时刻复验实时值）」。

    F-151：`consumes` 扩为 `session / child-session`（父动作覆盖子对象；子会话随父级联）。
    """
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    cells = _row(text, "| delete-session |")
    assert len(cells) == 10
    assert cells[1] == "discard"
    assert cells[2] == "session / child-session"
    assert cells[3] == "deleted"
    assert "aind-feature-discard" in cells[4]
    assert "aind-env-tidy" not in cells[4]
    assert "archive-session" in cells[5]
    assert "代码工作已入 git" in cells[5]
    assert "idle_days" in cells[5]
    assert cells[6] == "required"
    assert "失败即停" in cells[9]


def test_lifecycle_discard_owner_and_host_invariant():
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    discard = _row(text, "| discard |")
    assert "delete-session" in " | ".join(discard)
    assert "archive-session --> delete-session" in text
    assert "经宿主工具通道 archive / delete" in text


def test_docs_reclaim_projection_matches_contract():
    text = _read("docs/reference/contracts/reclaim.md")
    assert "archive-session" in text
    assert "delete-session" in text
    assert "宿主工具" in text
    assert "人经宿主 UI 归档" not in text


# ------------------------------------------------------------ 3. admit 执行标准


def test_admit_archives_via_tool_before_worktree_removal():
    paths = (
        "skills/aind-feature-admit/SKILL.md",
        "skills/aind-feature-admit/references/integration-standards.md",
    )
    for rel in paths:
        text = _read(rel)
        assert "archive_session" in text, rel
        assert "wait_cleanup_ms" in text, rel
        assert "archivedSessionIds" in text, rel
        assert "cleanup" in text, rel
        assert "宿主拒绝" in text, rel
        assert "通道不可用" in text, rel
        assert "回退" in text, rel
    skill = _read(paths[0])
    assert "会话已归档或不存在" in skill


def test_admit_requires_host_attribution_and_ghost_source():
    """工作树删除前置：attribution=ok + ghost_sessions_source=observed，[禁止] 无目录/无映射自证不存在。"""
    text = _read("skills/aind-feature-admit/references/integration-standards.md")
    assert "`data_plane.attribution` 为 `ok`" in text
    assert "`ghost_sessions_source` 为 `observed`" in text
    assert "blocked-host" in text
    assert "[禁止] 以无目录 / 无映射自证不存在" in text


# ------------------------------------------------------- 4. tidy 与治理报告


def test_tidy_archives_and_hands_off_sessions_via_tool():
    """F-172：tidy 只做可恢复动作（归档 + 出候选批清单 + 显式交接 discard），**不执行实删**；
    宿主工具仍是唯一归档通道、[禁止] 未经授权删。"""
    skill_rel = "skills/aind-env-tidy/SKILL.md"
    gs_rel = "norms/flow/governance-standards.md"
    for rel in (skill_rel, gs_rel):
        text = _read(rel)
        assert "archive_session" in text, rel
        assert "宿主拒绝" in text, rel
        assert "通道不可用" in text, rel
        assert "当前会话" in text, rel
        assert "出候选批清单" in text, rel
        assert "交接" in text, rel
    skill = _read(skill_rel)
    assert "delete_session" not in skill
    assert "不执行实删" in skill
    discard = _read("norms/flow/discard-standards.md")
    assert "delete_session" in discard
    assert "idle_days" in discard
    assert "[禁止] 直接删 `~/.dsh/sessions`" in skill


def test_governance_report_session_values():
    text = _read("skills/_shared/templates/governance-report.md")
    body = text.split("## 版本记录")[0]
    assert "已归档（cleanup=" in body
    assert "保留（宿主拒绝）" in body
    assert "通道不可用" in body
    assert "N/A（dsh 不支持 会话删除）" not in body


# --------------------------------------------------------- 5. discard 执行标准


def test_discard_deletes_archived_session_via_tool():
    text = _read("norms/flow/discard-standards.md")
    assert "delete_session" in text
    assert "dry_run:true" in text
    assert "dry_run:false" in text
    assert "已归档" in text
    assert "present: true" in text
    assert "通道不可用" in text
