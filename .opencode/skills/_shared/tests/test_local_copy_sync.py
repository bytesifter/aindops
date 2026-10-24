#!/usr/bin/env python3
"""local_copy_sync.py 单元测试（pytest）。"""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent))
import check_skill_copy_sync as copy_checker  # noqa: E402
import local_copy_sync as lcs  # noqa: E402


def build_src_tree(skills: Path) -> int:
    """构造源树，返回受管文件数（口径与 walk 一致）。"""
    (skills / "and-foo").mkdir(parents=True)
    (skills / "and-foo" / "SKILL.md").write_text("foo\n", encoding="utf-8")
    (skills / "and-foo" / "references").mkdir()
    (skills / "and-foo" / "references" / "a.md").write_text("a\n", encoding="utf-8")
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
    managed = [
        "and-foo/SKILL.md",
        "and-foo/references/a.md",
        "_shared/util.py",
        "_shared/tests/t.py",
    ]
    return len(managed)


def test_walk_consistent_with_checker(tmp_path):
    skills = tmp_path / "skills"
    expected = build_src_tree(skills)
    assert lcs.walk(skills) == copy_checker.walk(skills)
    assert len(lcs.walk(skills)) == expected


def test_mirror_creates_then_idempotent(monkeypatch, tmp_path, capsys):
    skills = tmp_path / "skills"
    expected = build_src_tree(skills)
    monkeypatch.setattr(lcs, "SRC", skills)
    monkeypatch.setattr(lcs, "DST", tmp_path / ".opencode" / "skills")

    assert lcs.main() == 0
    first = __import__("json").loads(capsys.readouterr().out)
    assert first["mirrored"] == expected
    assert first["removed"] == 0

    assert lcs.main() == 0
    second = __import__("json").loads(capsys.readouterr().out)
    assert second["mirrored"] == 0


def test_mirror_removes_only_dst(monkeypatch, tmp_path, capsys):
    skills = tmp_path / "skills"
    build_src_tree(skills)
    dst = tmp_path / ".opencode" / "skills"
    monkeypatch.setattr(lcs, "SRC", skills)
    monkeypatch.setattr(lcs, "DST", dst)

    assert lcs.main() == 0
    capsys.readouterr()

    stale_rel = Path("and-foo") / "stale.md"
    stale = dst / stale_rel
    stale.parent.mkdir(parents=True, exist_ok=True)
    stale.write_text("stale\n", encoding="utf-8")

    assert lcs.main() == 0
    result = __import__("json").loads(capsys.readouterr().out)
    assert result["removed"] == 1
    assert not stale.exists()


def test_missing_source_rejected(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(lcs, "SRC", tmp_path / "nonexistent" / "skills")
    monkeypatch.setattr(lcs, "DST", tmp_path / ".opencode" / "skills")

    assert lcs.main() == 1
    payload = __import__("json").loads(capsys.readouterr().out)
    assert "error" in payload
