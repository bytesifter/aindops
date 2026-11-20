#!/usr/bin/env python3
"""raw_evidence 单测（change repo-volume-budget）：外置守恒 / 幂等 / verify 对账。"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts"))

import raw_evidence  # noqa: E402


def _fixture_file(root, name="probe.txt", content=b"raw-bytes-" * 10):
    source = root / "dev-notes" / "feature" / "iter-x" / "test-reports" / "raw" / name
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_bytes(content)
    return source, content


def test_externalize_verify_roundtrip(tmp_path):
    root = tmp_path / "repo"
    (root / "dev-notes").mkdir(parents=True)
    source, content = _fixture_file(root)
    result = raw_evidence.externalize(
        root, [source], round_id="iter-x", evidence_root=tmp_path / "ev"
    )
    assert result["ok"] is True, result["findings"]
    assert len(result["appended"]) == 1
    row = result["appended"][0]
    assert row["path"] == Path(source).relative_to(root).as_posix()
    manifest = (root / "dev-notes" / "raw" / "manifest.jsonl").read_text(encoding="utf-8")
    assert "sha256" in manifest
    verify = raw_evidence.verify(root, tmp_path / "ev")
    assert verify["ok"] is True and verify["checked"] == 1, verify["findings"]


def test_externalize_duplicate_idempotent(tmp_path):
    root = tmp_path / "repo"
    (root / "dev-notes").mkdir(parents=True)
    source, _ = _fixture_file(root)
    first = raw_evidence.externalize(root, [source], round_id="iter-x", evidence_root=tmp_path / "ev")
    assert first["ok"] is True
    second = raw_evidence.externalize(root, [source], round_id="iter-x", evidence_root=tmp_path / "ev")
    assert second["ok"] is True
    assert second["skipped_duplicate"] == [Path(source).relative_to(root).as_posix()]
    assert second["appended"] == []


def test_externalize_hash_mismatch_blocks(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    (root / "dev-notes").mkdir(parents=True)
    source, _ = _fixture_file(root)
    # 构造：外置包内已存在同名条目（round 复用）→ 守卫 finding，manifest 不增
    evidence = tmp_path / "ev" / "iter-x"
    evidence.mkdir(parents=True)
    raw_evidence.zipfile.ZipFile(evidence / "raw.zip", "a").writestr(
        Path(source).relative_to(root).as_posix(), b"stale"
    )
    result = raw_evidence.externalize(root, [source], round_id="iter-x", evidence_root=tmp_path / "ev")
    assert result["ok"] is False
    assert any("同名条目" in f for f in result["findings"])
    assert not (root / "dev-notes" / "raw" / "manifest.jsonl").exists()


def test_verify_reports_missing_archive(tmp_path):
    root = tmp_path / "repo"
    (root / "dev-notes" / "raw").mkdir(parents=True)
    (root / "dev-notes" / "raw" / "manifest.jsonl").write_text(
        json.dumps({"path": "a/b.txt", "sha256": "0" * 64, "bytes": 1,
                    "archive": "gone/raw.zip", "round": "r", "ts": "t"}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    result = raw_evidence.verify(root, tmp_path / "ev")
    assert result["ok"] is False
    assert any("外置包缺失" in f for f in result["findings"])
