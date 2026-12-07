#!/usr/bin/env python3
"""volume_report 摘要信封与落盘回归（F-185）。"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import volume_report  # noqa: E402


def test_main_envelope_and_sections(tmp_path, capsys):
    rc = volume_report.main([str(tmp_path)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["schema"] == "volume-report/v1"
    assert out["engine"] == "volume_report"
    assert {"runs", "raw_manifest", "events", "archive"} <= set(out["sections"])
    assert isinstance(out["any_over"], bool)


def test_out_file_matches_sections(tmp_path, capsys):
    target = tmp_path / "vol.json"
    rc = volume_report.main([str(tmp_path), "--out", str(target)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    saved = json.loads(target.read_text(encoding="utf-8"))
    assert out["sections"] == saved["sections"]
    assert out["detail_path"] == str(target)
