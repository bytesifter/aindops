#!/usr/bin/env python3
"""skill 残留探测检查器的测试。

判定逻辑在 `check_skill_residue.py`。本用例同时做两件事：

1. 用临时目录 fixture 覆盖两条不变式的**正反例**（I1 空壳 skill、I2 悬空 spec，含 `_shared`
   与非 `and-*` 能力 spec 的豁免）；
2. 薄封装跑**真实仓**，使收口套件（`python -m pytest skills/_shared/tests`）自动覆盖残留探测，
   使「空壳 skill 目录 / 旧名 spec 目录」在自家门禁即被抓到。
"""
import subprocess
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CHECK = DIR / "check_skill_residue.py"

sys.path.insert(0, str(DIR))
import check_skill_residue as residue  # noqa: E402


def _skill(root: Path, name: str, with_skill_md: bool = True) -> Path:
    d = root / "skills" / name
    d.mkdir(parents=True, exist_ok=True)
    if with_skill_md:
        (d / "SKILL.md").write_text(f"---\nname: {name}\n---\n", encoding="utf-8")
    return d


def _spec(root: Path, name: str) -> Path:
    d = root / "openspec" / "specs" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "spec.md").write_text(f"# {name}\n", encoding="utf-8")
    return d


# ---- 真实仓薄封装（收口套件覆盖）----

def test_clean_repo_passes():
    proc = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True)
    assert proc.returncode == 0, f"检查器非零退出：\n{proc.stdout}\n{proc.stderr}"


# ---- I1 空壳 skill ----

def test_hollow_skill_detected(tmp_path):
    _skill(tmp_path, "and-foo", with_skill_md=False)
    (tmp_path / "skills" / "and-foo" / "__pycache__").mkdir()
    assert residue.hollow_skill_dirs(tmp_path) == ["skills/and-foo/（缺 SKILL.md）"]


def test_hollow_in_dot_opencode_detected(tmp_path):
    (tmp_path / ".opencode" / "skills" / "and-bar").mkdir(parents=True)
    assert residue.hollow_skill_dirs(tmp_path) == [".opencode/skills/and-bar/（缺 SKILL.md）"]


def test_shared_and_real_skill_not_flagged(tmp_path):
    (tmp_path / "skills" / "_shared").mkdir(parents=True)
    _skill(tmp_path, "and-env-tidy")
    assert residue.hollow_skill_dirs(tmp_path) == []


# ---- I2 悬空 and-* 能力 spec ----

def test_dangling_spec_detected(tmp_path):
    _spec(tmp_path, "and-retired-cap")
    assert residue.dangling_and_specs(tmp_path) == ["and-retired-cap（无 skills/and-retired-cap/SKILL.md）"]


def test_non_and_spec_exempt(tmp_path):
    _spec(tmp_path, "andops-cli")
    _spec(tmp_path, "exec-env")
    assert residue.dangling_and_specs(tmp_path) == []


def test_clean_fixture_all_green(tmp_path):
    _skill(tmp_path, "and-foo")
    _spec(tmp_path, "and-foo")
    _spec(tmp_path, "andops-cli")
    (tmp_path / "skills" / "_shared").mkdir(parents=True)
    assert residue.hollow_skill_dirs(tmp_path) == []
    assert residue.dangling_and_specs(tmp_path) == []


def test_root_defaults_to_repo():
    assert residue.ROOT == ROOT
