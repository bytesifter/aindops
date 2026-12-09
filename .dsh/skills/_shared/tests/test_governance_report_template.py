#!/usr/bin/env python3
"""环境治理报告模板结构回归测试（三新契约小节）。

只守结构与稳定性，不守报告内容：断言模板保留三个新增交接面小节、
位置相邻关系成立、填写规则各有一条目、版本记录有对应新增行。

时序（本轮治理是否真的按新小节落报告）由 `aind-env-tidy` 的
`references/governance-standards.md` 义务约束，本测试不声称校验时序。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEMPLATE = ROOT / "skills" / "_shared" / "templates" / "governance-report.md"

NEW_SECTIONS = (
    "## 目标机分支残留（无主）",
    "## 已归档会话（可删候选）",
    "## 幽灵会话（工作树已不在磁盘）",
    "## stash 残留",
)
ANCHOR_BEFORE = "## 已合并载体残留（无主）"
ANCHOR_AFTER = "## 生命周期对象清单"
FILLING_RULES = "## 填写规则"


def template_text() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def test_template_exists():
    assert TEMPLATE.is_file(), f"模板缺失：{TEMPLATE}"


def test_each_new_section_appears_once():
    text = template_text()
    for title in NEW_SECTIONS:
        assert text.count(title) == 1, f"小节 {title} 出现 {text.count(title)} 次（应为 1）"


def test_sections_positioned_between_anchors():
    """三小节必须夹在「已合并载体残留」与「生命周期对象清单」之间，且顺序固定。"""
    text = template_text()
    order = [ANCHOR_BEFORE, *NEW_SECTIONS, ANCHOR_AFTER]
    positions = [text.index(title) for title in order]
    assert positions == sorted(positions), f"小节顺序不符：{list(zip(order, positions))}"


def test_each_section_has_empty_set_rule():
    """空集也 [必须] 落行——三节都要有，避免被省略。"""
    text = template_text()
    for title in NEW_SECTIONS:
        start = text.index(title)
        end = text.index(NEW_SECTIONS[NEW_SECTIONS.index(title) + 1]) if title != NEW_SECTIONS[-1] else text.index(ANCHOR_AFTER)
        body = text[start:end]
        assert "空集也 [必须] 落行" in body, f"{title} 缺「空集也 [必须] 落行」"


def test_filling_rules_cover_each_section():
    """填写规则节必须为三小节各有一条，且各带其数据面字段名。"""
    text = template_text()
    rules = text[text.index(FILLING_RULES):]
    for title, field in zip(NEW_SECTIONS, ("target_branches", "archived_sessions",
                                           "ghost_sessions", "stashes")):
        name = title.lstrip("# ").strip()
        line = next((ln for ln in rules.splitlines() if name in ln), None)
        assert line is not None, f"填写规则缺「{name}」条目"
        assert field in line, f"填写规则「{name}」条目缺数据面字段 {field}"


def test_filling_rules_point_to_authorization_discipline():
    """「候选 ≠ 授权」纪律必须指向 discard 标准，而不是在模板里复述。"""
    text = template_text()
    rules = text[text.index(FILLING_RULES):]
    assert "候选 ≠ 授权" in rules, "填写规则缺「候选 ≠ 授权」纪律"
    assert "discard-standards.md" in rules, "填写规则未指向 discard 标准的授权纪律"


def test_unobserved_vs_empty_distinction():
    """未观测不得记成空集（F-28 口径）。"""
    text = template_text()
    assert "未观测（原因）" in text, "模板缺「未观测（原因）」记法"
    assert "observed / unobserved" in text, "模板缺 source 三态取值"


def test_version_log_has_entry():
    text = template_text()
    log = text[text.index("## 版本记录"):]
    assert "2026-11-16" in log, "版本记录缺本次改动日期行"
    assert "目标机分支残留" in log, "版本记录新增行未提及新增小节"
    assert "幽灵会话" in log, "版本记录未提及幽灵会话小节"

RESULT_SECTION = "## 结果"
ACTION_SECTION = "## 动作结果（证据）"
LEGEND_SECTION = "## 图例"


def test_result_section_exists_once():
    text = template_text()
    heading = "\n" + RESULT_SECTION + "\n"
    assert text.count(heading) == 1, f"「结果」节出现 {text.count(heading)} 次（应为 1）"


def test_result_section_positioned_between_action_and_legend():
    text = template_text()
    positions = [text.index(ACTION_SECTION), text.index(RESULT_SECTION), text.index(LEGEND_SECTION)]
    assert positions == sorted(positions), f"结果节位置不符：{positions}"
