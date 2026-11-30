"""aind-feature-assess 评估器单测：机械映射 / disposition / 语义合并。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "aind-feature-assess" / "scripts"))

import assess  # noqa: E402


def test_all_pass_allows():
    engine = {
        "allowed": True,
        "reasons": [],
        "docs_triad": {"iteration": "ok", "requirements": "ok", "design": "ok", "test_plan": "ok", "cross_refs": "ok"},
        "iteration_binding": {"ok": True},
        "task_completeness": {"incomplete": False},
        "per_layer": {"unit": "pass", "systest": "skipped"},
        "pure_doc": {"review": "not_declared"},
    }
    findings = assess.findings_from_engine(engine)
    assert findings == []
    assert assess.disposition(findings) == "allow"


def test_allowed_false_blocks():
    engine = {"allowed": False, "reasons": ["证据缺失"], "docs_triad": {}, "per_layer": {}}
    findings = assess.findings_from_engine(engine)
    assert any(item["status"] == "fail" for item in findings)
    assert assess.disposition(findings) == "block"


def test_docs_triad_fail_blocks():
    engine = {"allowed": True, "docs_triad": {"requirements": "missing"}, "per_layer": {}}
    findings = assess.findings_from_engine(engine)
    assert any(item["gate"] == "docs_triad.requirements" and item["status"] == "fail" for item in findings)
    assert assess.disposition(findings) == "block"


def test_task_incomplete_needs_human():
    engine = {"allowed": True, "docs_triad": {}, "task_completeness": {"incomplete": True}, "per_layer": {}}
    findings = assess.findings_from_engine(engine)
    assert any(item["gate"] == "task_completeness" for item in findings)
    assert assess.disposition(findings) == "needs_human"


def test_evidence_not_executed_blocks():
    engine = {"allowed": True, "docs_triad": {}, "per_layer": {"unit": "not_executed"}}
    findings = assess.findings_from_engine(engine)
    assert any(item["gate"] == "evidence.unit" and item["status"] == "fail" for item in findings)
    assert assess.disposition(findings) == "block"


def test_semantic_unknown_needs_human():
    mechanical: list[dict] = []
    semantic = [{"gate": "triad_chain", "status": "unknown", "source": "design.md:10", "reason": "无法核对"}]
    findings = assess.merge_semantic(mechanical, semantic)
    assert assess.disposition(findings) == "needs_human"


def test_semantic_fail_blocks():
    findings = assess.merge_semantic(
        [],
        [{"gate": "evidence_shape", "status": "fail", "source": "summary.json", "reason": "carrier 不符"}],
    )
    assert assess.disposition(findings) == "block"
