#!/usr/bin/env python3
"""check_report_schema 的用例（change closeout-evidence-chain D4）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_report_schema as crs  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


def _schema_and_doc():
    schema = crs.parse_schema(ROOT / "skills/_shared/templates/reports/qualify.md")
    doc = crs.parse_markdown(ROOT / "skills/_shared/templates/qualify-report.md")
    return schema, doc


def test_qualify_template_matches_schema():
    """骨架与 schema 一致（节名 / 顺序 / 表列）。"""
    schema, doc = _schema_and_doc()
    assert crs.check(schema, doc, require_all=True) == []


def test_missing_required_section_flagged():
    """删掉第 7 必选节 -> 报缺必填小节。"""
    schema, doc = _schema_and_doc()
    doc["headings"] = [h for h in doc["headings"] if "实施发现" not in h]
    findings = crs.check(schema, doc, require_all=True)
    assert any("实施发现" in f for f in findings), findings


def test_table_columns_mismatch_flagged():
    """表列被截断 -> 报列名不一致。"""
    schema, doc = _schema_and_doc()
    doc["tables"] = [t[:4] for t in doc["tables"]]
    findings = crs.check(schema, doc, require_all=True)
    assert any("列名不一致" in f for f in findings), findings


def test_optional_sections_tolerated():
    """可选节缺失不报错（只校验必填）。"""
    schema, doc = _schema_and_doc()
    doc["headings"] = [h for h in doc["headings"] if "图例" not in h]
    findings = crs.check(schema, doc, require_all=False)
    assert not any("图例" in f for f in findings), findings
