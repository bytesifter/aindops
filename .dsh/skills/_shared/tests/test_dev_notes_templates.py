#!/usr/bin/env python3
"""迭代三件套模板结构回归测试。

守的是**三段契约**（fence 外说明 / 骨架 H2 / `<占位>` 未填），不守语义内容：
「某节写得够不够好」由 AI 门禁判定留痕，机械面只判结构与是否填过。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared"))

import dev_notes_layout as L  # noqa: E402

TEMPLATES = ("requirements", "design", "test-plan")

# 三件套骨架必须覆盖的小节（模板丢失任一即失守判据面）
REQUIRED_H2 = {
    "requirements": ["需求清单", "优先级", "判据摘要", "下游承接项"],
    "design": ["背景与约束", "决策摘要", "关键取舍", "下游承接项"],
    "test-plan": ["覆盖取舍", "分层表态", "通过标准"],
}


def text_of(name):
    return L.template_path(name).read_text(encoding="utf-8")


def outside_of(name):
    """取顶层 fence 开始前的说明区；按行首匹配（test-plan 用 4 反引号，且说明区内含 4 反引号示例，子串切分会误断）。"""
    return re.split(r"(?m)^`{3,4}markdown\s*$", text_of(name))[0]


def skeleton_of(name):
    sk, err = L.parse_skeleton(text_of(name))
    assert err is None, f"{name} 模板骨架不可解析：{err}"
    return sk


def test_three_templates_exist():
    for name in TEMPLATES:
        assert L.template_path(name).is_file(), f"模板缺失：{L.template_path(name)}"


def test_skeleton_unique_and_parsable():
    for name in TEMPLATES:
        assert skeleton_of(name)


def test_required_sections_present():
    for name, expected in REQUIRED_H2.items():
        got = L.h2_set(skeleton_of(name))
        missing = [h for h in expected if h not in got]
        assert not missing, f"{name} 模板骨架缺小节 {missing}（实有 {got}）"


def test_no_html_comment_placeholders():
    """占位统一用角括号，禁止引入 HTML 注释哨兵。"""
    for name in TEMPLATES:
        assert "<!--" not in text_of(name), f"{name} 模板含 HTML 注释"


def test_three_part_contract_declared():
    """fence 外说明必须声明唯一权威 / 三段 / 角括号占位。"""
    for name in TEMPLATES:
        outside = text_of(name).split("```markdown")[0]
        assert "唯一权威" in outside, f"{name} 未声明结构唯一权威"
        assert "<占位>" in outside, f"{name} 未声明角括号占位约定"
        assert "不参与判据" in outside, f"{name} 未声明 fence 外不参与判据"


def test_audience_declaration_outside_fence():
    """fence 外必须声明受众三面（AGENTS-writing.md §11.1），且声明不进骨架。"""
    for name in TEMPLATES:
        outside = outside_of(name)
        sk = skeleton_of(name)
        assert "受众面" in outside, f"{name} fence 外缺受众面声明"
        assert "机器读面" in outside and "人读面" in outside, f"{name} 声明未覆盖机器读面/人读面"
        assert "受众面" not in sk, f"{name} 受众声明误入骨架（判据扰动）"


def test_skeleton_h2_set_frozen():
    """骨架二级标题集合冻结：模板骨架改动必须同步 REQUIRED_H2（防判据面无声漂移）。"""
    for name, expected in REQUIRED_H2.items():
        got = L.h2_set(skeleton_of(name))
        assert set(got) == set(expected), f"{name} 骨架小节集合漂移：实有 {got}，期望 {sorted(expected)}"


def test_test_plan_nested_fence_and_four_backticks():
    """test-plan 骨架内嵌 test-stances，外层必须 4 反引号且解析不误判。"""
    raw = text_of("test-plan")
    assert "````markdown" in raw, "test-plan 外层骨架未使用 4 反引号"
    sk = skeleton_of("test-plan")
    assert "```test-stances" in sk, "骨架未含 test-stances 表态段"
    assert sk.count("```test-stances") == 1, "骨架含多个 test-stances 段"


def test_unfilled_skeleton_is_caught():
    """照抄骨架但未填：每个必需小节都应被判未填。"""
    for name in TEMPLATES:
        sk = skeleton_of(name)
        reasons = L.check_doc(sk, sk, label=f"{name}.md")
        assert reasons, f"{name} 未填骨架未被判空壳"
        assert "未填内容" in reasons[0], f"{name} 未报「只有占位」：{reasons}"


def test_filled_skeleton_passes():
    """占位替换为正文后应通过结构判据。"""
    for name in TEMPLATES:
        sk = skeleton_of(name)
        filled = L._PLACEHOLDER_RE.sub("说明内容", sk)
        assert L.check_doc(filled, sk, label=f"{name}.md") == [], f"{name} 已填仍被判不合格"


def test_missing_section_is_caught():
    """删掉一个骨架小节即判缺节。"""
    sk = skeleton_of("requirements")
    doc = sk.replace("## 判据摘要", "## 其他")
    reasons = L.check_doc(doc, sk)
    assert any("缺少骨架小节" in r for r in reasons), reasons


def test_iter_dir_name_roundtrip():
    # 批次粒度 = 受理日（adjust-iteration-batch-granularity）：YYYY.MM.DD 精确匹配，月粒度退役
    assert L.iter_dir_name("2026.11.08", "add-x") == "2026.11.08-add-x"
    assert L.split_iter_dir("2026.11.08-add-x") == ("2026.11.08", "add-x")
    assert L.split_iter_dir("add-x") is None
    assert L.split_iter_dir("2026.11.8-add-x") is None
    assert L.split_iter_dir("2026.11-add-x") is None   # 月粒度目录名不再命中（退役）
