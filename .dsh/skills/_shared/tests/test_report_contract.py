"""report.py 单测：渲染 / 校验 / T2 追加。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared"))

import report  # noqa: E402


VALID = {
    "title": "集成收口报告 20261113-120000",
    "envelope": {
        "time": "2026-11-13 12:00:00",
        "app": "andops",
        "entry": "master worktree",
        "profile": "delivery",
        "standard_version": "2.9",
        "audience_faces": "人读=要点；交接=表格列；机器读=无",
        "status": "complete",
        "subject": "define-andops-2x",
        "entry_fingerprint": {
            "branch": "master",
            "worktree": "D:/code/andops",
            "host": "dsh",
            "session": "N/A（宿主不支持会话映射）",
        },
    },
    "sections": [
        {"heading": "要点", "body": "本轮合并 1 个分支。"},
        {"heading": "合并门禁与合并", "body": "门禁通过。"},
    ],
    "tables": [
        {
            "heading": "合并门禁与合并",
            "columns": ["分支", "门禁结果", "合并结果"],
            "rows": [["feature/x", "过", "已合并"]],
        }
    ],
}

SCHEMA = {"required_sections": ["要点", "合并门禁与合并"]}


def test_render_contains_envelope_and_sections():
    text = report.render(VALID)
    assert "# 集成收口报告" in text
    assert "- time：" in text
    assert "## 要点" in text
    assert "| 分支 | 门禁结果 | 合并结果 |" in text


def test_validate_valid_passes():
    assert report.validate(VALID, SCHEMA) == []


def test_missing_envelope_field_rejected():
    broken = dict(VALID)
    broken["envelope"] = dict(VALID["envelope"])
    broken["envelope"].pop("entry")
    findings = report.validate(broken, SCHEMA)
    assert any("envelope 缺字段：entry" in item for item in findings)


def test_invalid_status_rejected():
    broken = dict(VALID)
    broken["envelope"] = dict(VALID["envelope"])
    broken["envelope"]["status"] = "done"
    findings = report.validate(broken, SCHEMA)
    assert any("status 非法" in item for item in findings)


def test_missing_required_section_rejected():
    broken = dict(VALID)
    broken["sections"] = [{"heading": "要点", "body": "x"}]
    findings = report.validate(broken, SCHEMA)
    assert any("缺必填小节：合并门禁与合并" in item for item in findings)


def test_table_column_mismatch_rejected():
    broken = dict(VALID)
    broken["tables"] = [{"heading": "x", "columns": ["a", "b"], "rows": [["only-one"]]}]
    findings = report.validate(broken)
    assert any("列数" in item for item in findings)


def test_append_only_accepts_appended_text():
    old = "# 报告\n\n## 要点\n\nx\n"
    assert report.ensure_append_only(old, old + "\n## 追加\n\ny\n")


# ---------- entry_fingerprint（change align-skill-entry-anchors 4.2 / 4.3） ----------

FINGER_FIELDS = ("branch", "worktree", "host", "session")


def _with_fingerprint(**overrides):
    broken = dict(VALID)
    broken["envelope"] = dict(VALID["envelope"])
    broken["envelope"]["entry_fingerprint"] = dict(VALID["envelope"]["entry_fingerprint"], **overrides)
    return broken


def test_fingerprint_missing_rejected():
    broken = dict(VALID)
    broken["envelope"] = dict(VALID["envelope"])
    broken["envelope"].pop("entry_fingerprint")
    findings = report.validate(broken, SCHEMA)
    assert any("entry_fingerprint" in item for item in findings)


def test_fingerprint_not_object_rejected():
    broken = dict(VALID)
    broken["envelope"] = dict(VALID["envelope"])
    broken["envelope"]["entry_fingerprint"] = "master/dsh"
    findings = report.validate(broken, SCHEMA)
    assert any("entry_fingerprint" in item for item in findings)


def test_fingerprint_field_missing_or_empty_rejected():
    for field in FINGER_FIELDS:
        broken = _with_fingerprint()
        broken["envelope"]["entry_fingerprint"].pop(field)
        findings = report.validate(broken, SCHEMA)
        assert any(field in item and "entry_fingerprint" in item for item in findings), (field, findings)
    for field in FINGER_FIELDS:
        broken = _with_fingerprint(**{field: "  "})
        findings = report.validate(broken, SCHEMA)
        assert any(field in item and "entry_fingerprint" in item for item in findings), (field, findings)


def test_fingerprint_na_session_passes():
    """缺映射能力记 `N/A（<原因>）` 合法（降级记法同 base-definition §七）。"""
    assert report.validate(_with_fingerprint(session="N/A（宿主不支持会话映射）"), SCHEMA) == []


def test_append_only_rejects_rewrite():
    old = "# 报告\n\n## 要点\n\nx\n"
    new = old.replace("x", "y")
    assert not report.ensure_append_only(old, new)
