#!/usr/bin/env python3
"""check_skill_budget 单测（D-45）：棘轮增长 / 新 skill 上限 / 总量。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_budget as cb  # noqa: E402


def make(root: Path, name: str, *, body_bytes: int = 10, desc: str = "d") -> None:
    d = root / "skills" / name
    d.mkdir(parents=True, exist_ok=True)
    text = f"---\nname: {name}\ndescription: {desc}\n---\n" + "x" * body_bytes
    (d / "SKILL.md").write_text(text, encoding="utf-8")


def test_existing_growth_flagged(tmp_path: Path):
    make(tmp_path, "aind-a", body_bytes=10)
    base = {"skills": cb.scan(tmp_path)}
    base["total_skill_md_bytes"] = sum(r["skill_md_bytes"] for r in base["skills"].values())
    make(tmp_path, "aind-a", body_bytes=100)
    findings = cb.check(tmp_path, base)
    assert any("SKILL.md 增长" in f for f in findings), findings


def test_existing_description_growth_flagged(tmp_path: Path):
    make(tmp_path, "aind-a", desc="short")
    base = {"skills": cb.scan(tmp_path)}
    base["total_skill_md_bytes"] = sum(r["skill_md_bytes"] for r in base["skills"].values())
    make(tmp_path, "aind-a", desc="longer description")
    findings = cb.check(tmp_path, base)
    assert any("description 增长" in f for f in findings), findings


def test_new_skill_over_hard_cap_flagged(tmp_path: Path):
    make(tmp_path, "aind-new", body_bytes=cb.NEW_SKILL_MAX_BYTES)
    findings = cb.check(tmp_path, {"skills": {}, "total_skill_md_bytes": 10**9})
    assert any("新增 skill SKILL.md" in f for f in findings), findings


def test_within_baseline_passes(tmp_path: Path):
    make(tmp_path, "aind-a", body_bytes=10)
    base = {"skills": {"aind-a": {"skill_md_bytes": 1000, "description_chars": 10}},
            "total_skill_md_bytes": 2000}
    assert cb.check(tmp_path, base) == []
