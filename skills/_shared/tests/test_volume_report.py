#!/usr/bin/env python3
"""volume_report 摘要信封与落盘回归（F-185）。"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import volume_report  # noqa: E402


def test_load_budget_reads_current_path(tmp_path):
    (tmp_path / "norms").mkdir()
    (tmp_path / "norms" / "agents-defaults.yaml").write_text(
        "volume:\n  runs_max_bytes: 12582912\n  raw_manifest_max_bytes: 1048576\n",
        encoding="utf-8",
    )
    budget = volume_report.load_budget(tmp_path)
    assert budget["runs_max_bytes"] == 12582912


def test_measure_git_head_basis(tmp_path):
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "a@b.c"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "a"], check=True)
    d = tmp_path / "dev-notes" / "feature" / "x" / "test-reports" / "x" / "runs" / "20260101-000000-abcdef1"
    d.mkdir(parents=True)
    (d / "junit.xml").write_text("<testsuite/>", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "seed"], check=True)
    out = volume_report.measure(tmp_path)
    runs = out["sections"]["runs"]
    assert runs["basis"] == "git-head"
    assert runs["bytes"] == len("<testsuite/>")
    assert runs["files"] == 1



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
