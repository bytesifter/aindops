#!/usr/bin/env python3
"""台账条目复效单测（D-51 / F-189 / F-190）：证据锚、四态、close 键归一、retype 引用改写。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ledger"))
import ledger  # noqa: E402


def _write(root: Path, rel: str, lines: int = 3) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(f"line {i}" for i in range(1, lines + 1)) + "\n", encoding="utf-8")
    return path


def test_evidence_pointer_ok_accepts_path_and_commit():
    assert not ledger.evidence_pointer_ok("纯文字结论，无定位锚")
    assert ledger.evidence_pointer_ok("`norms/core/AGENTS-docs.md:144`")
    assert ledger.evidence_pointer_ok("`deadbeef`")
    assert not ledger.evidence_pointer_ok("`../AGENTS.md`")
    assert not ledger.evidence_pointer_ok("`git -C D:/code/x status`")


def test_freshness_four_states(tmp_path: Path):
    _write(tmp_path, "docs/a.md", 10)
    assert ledger.evidence_anchor_status("`docs/a.md:3`", tmp_path)["state"] == "fresh"
    assert ledger.evidence_anchor_status("`docs/missing.md:3`", tmp_path)["state"] == "broken"
    status = ledger.evidence_anchor_status("`docs/a.md:3`；`docs/missing.md:3`", tmp_path)
    assert status["state"] == "partial"
    assert status["suggestion"] == "redispatch_after_fix"
    assert ledger.evidence_anchor_status("只有文字", tmp_path)["state"] == "unverifiable"


def test_freshness_line_range_out_of_bounds_is_broken(tmp_path: Path):
    _write(tmp_path, "docs/a.md", 3)
    assert ledger.evidence_anchor_status("`docs/a.md:9`", tmp_path)["state"] == "broken"
    assert ledger.evidence_anchor_status("`docs/a.md:1-2`", tmp_path)["state"] == "fresh"


def test_closed_cell_normalizes_generic_close_payload():
    issue = ledger.LEDGER_TEMPLATES["F"]
    payload = {"编号": "F-1", "一句话": "x", "关闭依据": "change a", "关闭日": "2026-12-01"}
    cells = [ledger._closed_cell(issue, payload, cell, "close") for cell in issue["closed_header"]]
    assert cells == ["F-1", "x", "change a", "2026-12-01"]


def test_closed_cell_supports_demand_header_keys():
    demand = ledger.LEDGER_TEMPLATES["D"]
    payload = {"一句话": "x", "结果": "已交付", "依据": "change b", "日期": "2026-12-01"}
    cells = [ledger._closed_cell(demand, payload, cell, "close") for cell in demand["closed_header"]]
    assert cells == ["", "已交付", "x", "change b", "2026-12-01"]


def test_closed_cell_reject_defaults_result():
    demand = ledger.LEDGER_TEMPLATES["D"]
    payload = {"一句话": "x", "理由": "不做"}
    cells = [ledger._closed_cell(demand, payload, cell, "reject") for cell in demand["closed_header"]]
    assert cells[1] == "已拒绝"


def test_retype_rewrites_only_structured_reference_tokens():
    aliases = {"D-23": "M-23", "F-12": "T-12"}
    assert ledger._rewrite_reference_ids("D-23, F-12", aliases) == "M-23, T-12"
    assert ledger._rewrite_reference_ids("D-230, F-120", aliases) == "D-230, F-120"


def test_evidence_enforcement_ids_uses_cutover(tmp_path: Path):
    events = tmp_path / "dev-notes" / "ledger" / "events"
    events.mkdir(parents=True)
    (events / "events-2026-11.jsonl").write_text(
        json.dumps({"ts": "2026-11-20T10:00:00+08:00", "type": "register", "ledger": "F",
                    "id": "F-100", "payload": {"编号": "F-100"}}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (events / "events-2026-12.jsonl").write_text(
        json.dumps({"ts": "2026-12-10T10:00:00+08:00", "type": "register", "ledger": "F",
                    "id": "F-101", "payload": {"编号": "F-101"}}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    assert ledger.evidence_enforcement_ids(tmp_path, "F") == {"F-101"}
