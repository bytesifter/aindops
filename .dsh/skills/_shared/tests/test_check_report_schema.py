"""check_report_schema 非空断言自测（change anchor-discard-result）。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_report_schema as crs  # noqa: E402

SCHEMA = {"required": ["要点", "结果"], "optional": [], "tables": {}}


def _doc(bodies):
    headings = ["要点", "结果"]
    return {"headings": headings, "tables": [], "bodies": bodies}


def test_empty_result_section_is_red():
    doc = _doc({"要点": ["有内容"], "结果": ["<!--RESULTS-->"]})
    findings = crs.check(SCHEMA, doc, require_all=False, require_nonempty=True)
    assert any("必填小节为空：结果" in f for f in findings)


def test_comment_only_is_empty():
    assert crs._section_has_content("<!-- 待补 -->\n") is False


def test_placeholder_only_is_empty():
    doc = _doc({"要点": ["<一句话>"], "结果": ["<未发生>"]})
    findings = crs.check(SCHEMA, doc, require_all=False, require_nonempty=True)
    assert len([f for f in findings if "必填小节为空" in f]) == 2


def test_table_data_row_counts_as_content():
    body = "| 对象 | 结果 |\n|---|---|\n| a | 已回收 |"
    assert crs._section_has_content(body) is True


def test_real_text_is_green():
    doc = _doc({"要点": ["三条要点"], "结果": ["已回收 3 / 不应删 1"]})
    findings = crs.check(SCHEMA, doc, require_all=False, require_nonempty=True)
    assert not findings


def test_subheading_alone_is_empty():
    assert crs._section_has_content("### 明细\n") is False
