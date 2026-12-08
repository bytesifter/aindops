#!/usr/bin/env python3
"""runs_evidence 外置 / 复核 / 幂等测试（F-142）。"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import runs_evidence  # noqa: E402


def _repo(tmp_path):
    subprocess.run(["git", "-C", str(tmp_path), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.email", "a@b.c"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "config", "user.name", "a"], check=True)
    root = tmp_path / "dev-notes" / "feature" / "x" / "test-reports" / "x"
    for i in range(4):
        d = root / "runs" / f"2026010{i}-000000-abcdef{i}"
        d.mkdir(parents=True)
        (d / "summary.json").write_text(json.dumps({"i": i}), encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "seed"], check=True)
    return root


def test_externalize_keep_three_and_verify(tmp_path):
    root = _repo(tmp_path)
    evidence = tmp_path / "evidence"
    stats = runs_evidence.externalize(tmp_path, keep=3, evidence_root=evidence, namespace="test")
    assert stats["to_externalize"] == 1 and stats["zips"] == 1
    manifest = root / "runs" / "manifest.jsonl"
    rows = [json.loads(l) for l in manifest.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1 and rows[0]["bytes"] == len('{"i": 0}')
    assert not (root / "runs" / "20260100-000000-abcdef0" / "summary.json").exists()
    rc = runs_evidence.verify(tmp_path, evidence_root=evidence, namespace="test")
    assert rc == 0

    # 幂等：同一批已外置路径不再重复
    stats2 = runs_evidence.externalize(tmp_path, keep=3, evidence_root=evidence, namespace="test")
    assert stats2["to_externalize"] == 0


def test_verify_fails_on_tampered_zip(tmp_path):
    root = _repo(tmp_path)
    evidence = tmp_path / "evidence"
    runs_evidence.externalize(tmp_path, keep=3, evidence_root=evidence, namespace="test")
    zip_path = next((evidence / "test" / "runs").glob("*.zip"))
    import zipfile
    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
        payloads = {n: z.read(n) for n in names}
    payloads[names[0]] = b"tampered"
    with zipfile.ZipFile(zip_path, "w") as z:
        for n in names:
            z.writestr(n, payloads[n])
    assert runs_evidence.verify(tmp_path, evidence_root=evidence, namespace="test") == 1
