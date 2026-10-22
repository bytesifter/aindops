#!/usr/bin/env python3
"""集成收口报告模板结构回归测试。

只守结构，不守时序：断言模板保留 T1 骨架的第三态与 T2 追加约束。
「T1 是否真的写过」由 `integration-standards.md` §六 的编排义务约束，
本测试**不声称**能校验时序（design D4）。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEMPLATE = ROOT / "skills" / "_shared" / "templates" / "integration-report.md"


def template_text() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def test_template_exists():
    assert TEMPLATE.is_file(), f"模板缺失：{TEMPLATE}"


def test_t1_skeleton_third_state():
    """T1 骨架必须能与「已执行 / 不适用」区分。"""
    assert "未执行(待 T2)" in template_text()


def test_write_timing_declared():
    text = template_text()
    assert "写入时机" in text, "模板未声明写入时机"
    assert "落报告骨架" in text, "模板未声明 T1 落骨架"
    assert "T2 只填空与追加" in text, "模板未声明 T2 只追加"


def test_t2_append_only():
    """T2 不得改写 T1 判定。"""
    assert "[禁止] 改写" in template_text()


def test_skeleton_commit_row():
    """收口提交表必须允许报告骨架单独一次提交。"""
    assert "报告骨架提交" in template_text()
