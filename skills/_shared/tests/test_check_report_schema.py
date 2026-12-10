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


# ---------------- 真实报告体例断言（F-06 / F-166，design D2-D7） ----------------

_REQUIRED = ["要点", "门禁判定", "验证闭环步骤", "偏差记账",
             "三件套语义对齐结论", "内容面审计", "实施发现 + 去向 / 待登记清单"]
QUALIFY_SCHEMA = crs.parse_schema(crs.SCHEMA_DIR / "qualify.md")


def _report_text(*, profile="delivery", evidence="unit/aindops 723 pass",
                 steps=None, step4=None, sections=None):
    """构造一份合规报告文本；参数用于注入缺陷。"""
    if steps is None:
        steps = [f"{i}. 步骤{i}" for i in range(1, 12)]
    if step4 is None:
        step4 = "4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0"
    head = [f"# 验证报告 feature/x", "",
            "- 时间：2026-12-09 22:00:00",
            "- 分支：feature/x",
            "- 受众面：人读面 = 要点",
            f"- 档位（profile）：{profile}" if profile is not None else "- 档位（profile）：",
            "- 验证标准版本：2.11",
            "- 代码指纹：1003020f", ""]
    body = []
    for name in (_REQUIRED if sections is None else sections):
        if name == "要点":
            body += ["## 要点（先看这里）", "", "- 本轮验证：全链绿",
                     f"- 证据：{evidence}" if evidence is not None else "- 证据：",
                     "- 需要你处理 / 异常：无", ""]
        elif name == "门禁判定":
            body += ["## 门禁判定", "", "| 项 | 判定 | 理由 |", "|---|---|---|",
                     "| change 完整性 | complete | ok |", ""]
        elif name == "验证闭环步骤":
            body += ["## 验证闭环步骤", "", "| 步骤 | 结局 | 结果 / 理由 |", "|---|---|---|"]
            for i, s in enumerate(steps, 1):
                if i == 4 and step4 is not None:
                    body.append(f"| {step4} |")
                else:
                    body.append(f"| {s} | 执行 | ok |")
            body += [""]
        elif name == "三件套语义对齐结论":
            body += ["## 三件套语义对齐结论（AI 判定）", "", "| 迭代 | 链覆盖 | 结论 | 理由 |",
                     "|---|---|---|---|", "| it | 全覆盖 | 对齐 | ok |", ""]
        elif name == "内容面审计":
            body += ["## 内容面审计", "", "| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |",
                     "|---|---|---|---|---|", "| it | code | 不适用 | pass | - |", ""]
        elif name == "实施发现 + 去向 / 待登记清单":
            body += ["## 实施发现 + 去向 / 待登记清单", "",
                     "| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |", "|---|---|---|---|",
                     "| F-1 | F | x | y |", ""]
        else:
            body += [f"## {name}", "", f"| 列 | 列2 | 列3 |", "|---|---|---|", "| a | b | c |", ""]
    return "\n".join(head + body)


def _body(text, path=None, evidence_root=None):
    if path is None:
        path = _write_tmp(text)
    doc = crs.parse_markdown(path)
    return crs.check_report_body(text, doc, QUALIFY_SCHEMA, path, evidence_root)


def _write_tmp(text, name="qualify-report.md"):
    import tempfile
    d = Path(tempfile.mkdtemp())
    p = d / name
    p.write_text(text, encoding="utf-8")
    return p


def test_missing_profile_is_red():
    findings = _body(_report_text(profile=None))
    assert any("档位（profile）" in f for f in findings), findings


def test_profile_value_out_of_set_is_red():
    findings = _body(_report_text(profile="full"))
    assert any("档位（profile）" in f and "full" in f for f in findings), findings


def test_duplicate_required_section_is_red():
    text = _report_text() + "\n## 偏差记账\n\n| 位置 | 偏差 | 判定依据 |\n|---|---|---|\n| a | b | c |\n"
    findings = _body(text)
    assert any("重复" in f for f in findings), findings


def test_steps_table_short_is_red():
    findings = _body(_report_text(steps=[f"{i}. 步{i}" for i in range(1, 10)]))
    assert any("11" in f and "步骤" in f for f in findings), findings


def test_step_verdict_out_of_set_is_red():
    steps = [f"{i}. 步{i}" for i in range(1, 12)]
    text = _report_text(steps=steps).replace("| 5. 步5 | 执行 | ok |", "| 5. 步5 | 完成 | ok |")
    findings = _body(text)
    assert any("结局" in f and "完成" in f for f in findings), findings


def test_step4_missing_critical_count_is_red():
    findings = _body(_report_text(step4="4. 一致性核对 | 执行 | 明细见 consistency-report.md"))
    assert any("可复核 CRITICAL 数" in f for f in findings), findings


def test_step4_executed_without_consistency_report_is_red(tmp_path=None):
    text = _report_text()
    p = _write_tmp(text)
    findings = _body(text, path=p)
    assert any("consistency-report.md" in f for f in findings), findings


def test_valid_report_is_green():
    p = _write_tmp(_report_text())
    (p.parent / "consistency-report.md").write_text("# 一致性\n", encoding="utf-8")
    findings = _body(_report_text(), path=p)
    assert findings == [], findings


INTEGRATION_SCHEMA = crs.parse_schema(crs.SCHEMA_DIR / "integration.md")


def _integration_text():
    """构造一份 compliance 的 integration 报告：9 节 + 档位，无步骤表 / 无证据行。"""
    lines = ["# 集成收口报告", "", "- 档位（profile）：delivery", ""]
    for name in INTEGRATION_SCHEMA["required"]:
        lines += [f"## {name}", "", "- 本轮无异常", ""]
    return "\n".join(lines)


def test_integration_report_not_subject_to_qualify_rules():
    """F-204：qualify 专有体例（11 行步骤表 / 要点证据行）不得套用到 integration。"""
    text = _integration_text()
    p = _write_tmp(text, name="integration-report.md")
    doc = crs.parse_markdown(p)
    findings = crs.check_report_body(
        text, doc, INTEGRATION_SCHEMA, p, None, "integration")
    assert findings == [], findings


def test_qualify_rules_still_enforced_after_type_dispatch():
    """类型分派后 qualify 的步骤表 / 证据行断言强度不降。"""
    findings = _body(_report_text(steps=[f"{i}. 步{i}" for i in range(1, 10)]))
    assert any("11" in f and "步骤" in f for f in findings), findings
    findings = _body(_report_text(evidence=""))
    assert any("证据行" in f or "证据" in f for f in findings), findings


# ---------------- 计数对拍（F-166，design D6/D7） ----------------

import json  # noqa: E402


def _evidence_root(base, *, unit_passed=723, e2e_cases=1, check_rc=0):
    root = base / "latest"
    (root / "unit" / "aindops").mkdir(parents=True, exist_ok=True)
    (root / "unit" / "aindops" / "summary.json").write_text(
        json.dumps({"status": "pass", "counts": {"passed": unit_passed}}), encoding="utf-8")
    (root / "e2e").mkdir(parents=True, exist_ok=True)
    (root / "e2e" / "summary.json").write_text(
        json.dumps({"status": "pass", "counts": {"cases": e2e_cases}}), encoding="utf-8")
    (root / "checks").mkdir(parents=True, exist_ok=True)
    (root / "checks" / "shell-syntax.json").write_text(
        json.dumps({"name": "shell-syntax", "rc": check_rc}), encoding="utf-8")
    return root


def _full_evidence_line():
    return "unit/aindops 723 pass、e2e 1 case pass、checks/shell-syntax rc=0"


def test_evidence_count_mismatch_is_red(tmp_path):
    text = _report_text(evidence="unit/aindops 29 pass、e2e 1 case pass、checks/shell-syntax rc=0")
    root = _evidence_root(tmp_path)
    p = _write_tmp(text)
    (p.parent / "consistency-report.md").write_text("# 一致性\n", encoding="utf-8")
    findings = _body(text, path=p, evidence_root=root)
    assert any("证据计数不符 unit/aindops" in f and "723" in f and "29" in f for f in findings), findings


def test_evidence_count_match_is_green(tmp_path):
    text = _report_text(evidence=_full_evidence_line())
    root = _evidence_root(tmp_path)
    p = _write_tmp(text)
    (p.parent / "consistency-report.md").write_text("# 一致性\n", encoding="utf-8")
    findings = _body(text, path=p, evidence_root=root)
    assert findings == [], findings


def test_evidence_checks_rc_mismatch_is_red(tmp_path):
    text = _report_text(evidence="checks/shell-syntax rc=1")
    root = _evidence_root(tmp_path, check_rc=0)
    p = _write_tmp(text)
    (p.parent / "consistency-report.md").write_text("# 一致性\n", encoding="utf-8")
    findings = _body(text, path=p, evidence_root=root)
    assert any("rc 不符" in f for f in findings), findings


def test_no_evidence_root_only_validates_grammar():
    text = _report_text(evidence="unit/aindops 999999 pass")
    p = _write_tmp(text)
    (p.parent / "consistency-report.md").write_text("# 一致性\n", encoding="utf-8")
    findings = _body(text, path=p)   # 不传证据根：只校语法，不做对拍
    assert findings == [], findings


def test_evidence_grammar_violation_is_red():
    text = _report_text(evidence="3 层产出全绿")
    findings = _body(text)
    assert any("证据行语法不符" in f for f in findings), findings


GOVERNANCE_HEADINGS = ("要点", "总览", "候选对象（未合并）", "派生残留（无主）",
                       "已合并载体残留（无主）", "结果")


def _write_governance_report(path, headings):
    lines = ["# 治理报告", ""]
    for head in headings:
        lines += [f"## {head}", "", "内容", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def test_governance_report_mode_green(tmp_path):
    schema = crs.parse_schema(crs.SCHEMA_DIR / "governance.md")
    report = tmp_path / "report.md"
    _write_governance_report(report, GOVERNANCE_HEADINGS)
    findings = crs.check(schema, crs.parse_markdown(report), require_all=False, require_nonempty=True)
    assert not findings


def test_governance_report_mode_red_without_result(tmp_path):
    schema = crs.parse_schema(crs.SCHEMA_DIR / "governance.md")
    report = tmp_path / "report.md"
    _write_governance_report(report, GOVERNANCE_HEADINGS[:-1])
    findings = crs.check(schema, crs.parse_markdown(report), require_all=False, require_nonempty=True)
    assert any("缺必填小节：结果" in f for f in findings)
