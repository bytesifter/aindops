#!/usr/bin/env python3
"""check_skill_contracts.py 单元测试（pytest）。"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_contracts as guard  # noqa: E402

POINTER_SPEC = """# and-demo Specification

## Purpose

本项目采用 `and-demo` skill。其行为标准唯一权威为 skill 内部文件 `skills/and-demo/references/`（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-demo` skill。本 spec 仅保留采用声明与指针，不复述行为规则正文。
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_root(tmp_path: Path) -> Path:
    root = tmp_path
    write(
        root / "skills" / "and-demo" / "SKILL.md",
        "---\nname: and-demo\nversion: 0.1.0\ndescription: demo\n---\n",
    )
    write(root / "openspec" / "specs" / "and-demo" / "spec.md", POINTER_SPEC)
    write(root / ".opencode" / "commands" / "and-demo.md", "demo\n")
    write(root / ".opencode" / "skills" / "and-demo" / "SKILL.md", "demo\n")
    write(
        root / "norms" / "retired-names.yaml",
        yaml.safe_dump(
            {
                "retired": [
                    {"old": "legacy-skill", "new": "and-demo", "since": "2026-10-20"}
                ],
                "allow": [],
            },
            allow_unicode=True,
        ),
    )
    return root


def setup_root(monkeypatch, tmp_path: Path) -> Path:
    root = make_root(tmp_path)
    monkeypatch.setattr(guard, "ROOT", root)
    monkeypatch.setattr(guard, "LEDGER", root / "norms" / "retired-names.yaml")
    return root


def test_clean(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    ledger = guard.load_ledger()
    assert guard.five_surface_issues() == []
    assert guard.old_name_hits(ledger) == []
    assert guard.pointer_issues() == []


def test_old_name_hit(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "docs" / "old.md", "this mentions legacy-skill\n")
    hits = guard.old_name_hits(guard.load_ledger())
    assert len(hits) == 1
    assert "legacy-skill" in hits[0]


def test_allow_exempts(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "docs" / "old.md", "this mentions legacy-skill\n")
    ledger = guard.load_ledger()
    ledger["allow"] = [{"path": "docs/old.md", "reason": "fixture"}]
    assert guard.old_name_hits(ledger) == []


def test_non_pointer_spec(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        "# and-demo Specification\n\n## Purpose\n\nA demo.\n\n## Requirements\n\n### Requirement: X\n\nX.\n",
    )
    issues = guard.pointer_issues()
    assert len(issues) == 2


def test_five_surface_mismatch(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-demo" / "SKILL.md",
        "---\nname: and-other\nversion: 0.1.0\ndescription: demo\n---\n",
    )
    issues = guard.five_surface_issues()
    assert any("name=and-other" in issue for issue in issues)


def test_placeholder_skipped(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-version-release" / "SKILL.md",
        "---\nname: and-version-release\nversion: 0.0.0\ndescription: placeholder\n---\n",
    )
    write(root / ".opencode" / "commands" / "and-version-release.md", "placeholder\n")
    write(root / ".opencode" / "skills" / "and-version-release" / "SKILL.md", "placeholder\n")
    issues = guard.five_surface_issues() + guard.pointer_issues()
    assert not any("and-version-release" in issue for issue in issues)
