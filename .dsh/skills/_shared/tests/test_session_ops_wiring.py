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
    assert "and-feature-admit" in cells[4]
    assert "and-env-tidy" in cells[4]
    assert "工具" in cells[4]
    assert "人" in cells[4]


def test_lifecycle_delete_session_action_row():
    """F-94：`delete-session` 的 phase 扩为 discard / tidy、executor 增 and-env-tidy，
    前置增「代码工作已入 git」（未满足降逐对象授权）。"""
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    cells = _row(text, "| delete-session |")
    assert len(cells) == 10
    assert cells[1] == "discard / tidy"
    assert cells[2] == "session"
    assert cells[3] == "deleted"
    assert "and-feature-discard" in cells[4]
    assert "and-env-tidy" in cells[4]
    assert "archive-session" in cells[5]
    assert "代码工作已入 git" in cells[5]
    assert cells[6] == "required"
    assert "失败即停" in cells[9]


def test_lifecycle_discard_owner_and_host_invariant():
    text = _read("skills/_shared/references/lifecycle-object-contract.md")
    discard = _row(text, "| discard |")
    assert "delete-session" in " | ".join(discard)
    assert "archive-session --> delete-session" in text
    assert "经宿主工具通道 archive / delete" in text


def test_docs_reclaim_projection_matches_contract():
    text = _read("docs/architecture/contracts/reclaim.md")
    assert "archive-session" in text
    assert "delete-session" in text
    assert "宿主工具" in text
    assert "人经宿主 UI 归档" not in text


# ------------------------------------------------------------ 3. admit 执行标准


def test_admit_archives_via_tool_before_worktree_removal():
    paths = (
        "skills/and-feature-admit/SKILL.md",
        "skills/and-feature-admit/references/integration-standards.md",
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


# ------------------------------------------------------- 4. tidy 与治理报告


def test_tidy_archives_and_deletes_archived_sessions_via_tool():
    """F-94：tidy 可删已归档会话（前置 = 已归档 + 代码工作已入 git + `dry_run` + 批清单一次授权）；
    旧「只归档不删除」红线已退役，宿主工具仍是唯一通道、[禁止] 未经授权删。"""
    skill_rel = "skills/and-env-tidy/SKILL.md"
    gs_rel = "skills/and-env-tidy/references/governance-standards.md"
    for rel in (skill_rel, gs_rel):
        text = _read(rel)
        assert "archive_session" in text, rel
        assert "delete_session" in text, rel
        assert "宿主拒绝" in text, rel
        assert "通道不可用" in text, rel
        assert "当前会话" in text, rel
        assert "代码工作已入 git" in text, rel
    skill = _read(skill_rel)
    assert "只归档" not in skill
    assert "批清单一次人工授权" in skill
    assert "dry_run" in skill
    assert "[禁止] 未经授权删" in skill
    assert "~/.dsh/sessions" in skill


def test_governance_report_session_values():
    text = _read("skills/_shared/templates/governance-report.md")
    body = text.split("## 版本记录")[0]
    assert "已归档（cleanup=" in body
    assert "保留（宿主拒绝）" in body
    assert "通道不可用" in body
    assert "N/A（dsh 不支持 会话删除）" not in body


# --------------------------------------------------------- 5. discard 执行标准


def test_discard_deletes_archived_session_via_tool():
    text = _read("skills/and-feature-discard/references/discard-standards.md")
    assert "delete_session" in text
    assert "dry_run:true" in text
    assert "dry_run:false" in text
    assert "已归档" in text
    assert "present: true" in text
    assert "通道不可用" in text
