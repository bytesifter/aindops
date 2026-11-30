#!/usr/bin/env python3
"""local_copy_sync.py / check_skill_copy_sync.py 单元测试（pytest，宿主多镜像）。"""
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent))
import check_skill_copy_sync as copy_checker  # noqa: E402
import local_copy_sync as lcs  # noqa: E402


def build_src_tree(skills: Path) -> int:
    """构造源树，返回受管文件数（口径与 walk 一致）。"""
    (skills / "aind-foo").mkdir(parents=True)
    (skills / "aind-foo" / "SKILL.md").write_text("foo\n", encoding="utf-8")
    (skills / "aind-foo" / "references").mkdir()
    (skills / "aind-foo" / "references" / "a.md").write_text("a\n", encoding="utf-8")
    shared = skills / "_shared"
    shared.mkdir()
    (shared / "util.py").write_text("x = 1\n", encoding="utf-8")
    tests = shared / "tests"
    tests.mkdir()
    (tests / "t.py").write_text("def test_t():\n    pass\n", encoding="utf-8")
    pyc = shared / "__pycache__"
    pyc.mkdir()
    (pyc / "util.cpython-312.pyc").write_bytes(b"\x00")
    other = skills / "not-managed"
    other.mkdir()
    (other / "x.md").write_text("x\n", encoding="utf-8")
    return 4


def prepare(monkeypatch, tmp_path: Path, hosts=(".opencode",)):
    """建源树 + 宿主目录，返回 (root, 受管文件数)。"""
    root = tmp_path
    skills = root / "skills"
    expected = build_src_tree(skills)
    for host in hosts:
        (root / host).mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(lcs, "ROOT", root)
    monkeypatch.setattr(lcs, "SRC", skills)
    return root, expected


def test_walk_consistent_with_checker(tmp_path):
    skills = tmp_path / "skills"
    expected = build_src_tree(skills)
    assert lcs.walk(skills) == copy_checker.walk(skills)
    assert len(lcs.walk(skills)) == expected


def test_mirror_creates_then_idempotent(monkeypatch, tmp_path, capsys):
    _, expected = prepare(monkeypatch, tmp_path)

    assert lcs.main() == 0
    first = json.loads(capsys.readouterr().out)
    assert first["mirrored"] == expected
    assert first["removed"] == 0
    assert first["targets"] == [".opencode/skills"]

    assert lcs.main() == 0
    second = json.loads(capsys.readouterr().out)
    assert second["mirrored"] == 0


def test_mirror_two_hosts(monkeypatch, tmp_path, capsys):
    _, expected = prepare(monkeypatch, tmp_path, hosts=(".opencode", ".dsh"))

    assert lcs.main() == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["targets"] == [".opencode/skills", ".dsh/skills"]
    assert payload["mirrored"] == expected * 2
    assert (tmp_path / ".dsh" / "skills" / "aind-foo" / "SKILL.md").is_file()


def test_mirror_removes_only_dst(monkeypatch, tmp_path, capsys):
    prepare(monkeypatch, tmp_path)
    dst = tmp_path / ".opencode" / "skills"

    assert lcs.main() == 0
    capsys.readouterr()

    stale = dst / "aind-foo" / "stale.md"
    stale.parent.mkdir(parents=True, exist_ok=True)
    stale.write_text("stale\n", encoding="utf-8")

    assert lcs.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["removed"] == 1
    assert not stale.exists()


def test_missing_source_rejected(monkeypatch, tmp_path, capsys):
    prepare(monkeypatch, tmp_path)
    monkeypatch.setattr(lcs, "SRC", tmp_path / "nonexistent" / "skills")

    assert lcs.main() == 1
    payload = json.loads(capsys.readouterr().out)
    assert "error" in payload


def test_checker_flags_drift_in_second_host(monkeypatch, tmp_path, capsys):
    root, _ = prepare(monkeypatch, tmp_path, hosts=(".opencode", ".dsh"))
    assert lcs.main() == 0
    capsys.readouterr()

    drifted = root / ".dsh" / "skills" / "aind-foo" / "SKILL.md"
    drifted.write_text("drifted\n", encoding="utf-8")

    monkeypatch.setattr(copy_checker, "ROOT", root)
    monkeypatch.setattr(copy_checker, "SRC", root / "skills")
    assert copy_checker.main() == 1
    out = capsys.readouterr().out
    assert ".dsh/skills" in out

def test_mirror_does_not_inherit_source_mtime(monkeypatch, tmp_path, capsys):
    """同步后副本 mtime != 源 mtime（git stat 可见；change make-copy-sync-visible D1）。"""
    import os

    root, _ = prepare(monkeypatch, tmp_path)
    src = root / "skills" / "aind-foo" / "SKILL.md"
    old = 1_000_000_000
    os.utime(src, (old, old))
    assert lcs.main() == 0
    capsys.readouterr()
    dst = root / ".opencode" / "skills" / "aind-foo" / "SKILL.md"
    assert dst.read_text(encoding="utf-8") == src.read_text(encoding="utf-8")
    assert dst.stat().st_mtime != src.stat().st_mtime
    assert dst.stat().st_mtime > old