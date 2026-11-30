#!/usr/bin/env python3
"""skill 自引用探测检查器的测试。

判定逻辑在 `check_skill_self_ref.py`。本用例同时做两件事：

1. 用临时目录 fixture 覆盖 I3 的**正反例**（写死自身 / 写死 `.opencode` 镜像 / 非 `tests` 豁免 /
   `_shared` 豁免 / 自推导写法不报）；
2. 薄封装跑**真实仓**，使收口套件（`python -m pytest skills/_shared/tests`）自动覆盖该探测，
   使「测试写死 skill 路径」在自家门禁即被抓到。
"""
import subprocess
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
CHECK = DIR / "check_skill_self_ref.py"

sys.path.insert(0, str(DIR))
import check_skill_self_ref as selfref  # noqa: E402

DERIVED = (
    'HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
    'SKILL="$(cd "${HERE}/.." && pwd)"\n'
    'RFILE="${SKILL}/scripts/provision/configure-k8s.sh"\n'
)


def _test_file(root: Path, skill: str, body: str, name: str = "x.test.sh") -> Path:
    d = root / "skills" / skill / "tests"
    d.mkdir(parents=True, exist_ok=True)
    f = d / name
    f.write_text(body, encoding="utf-8")
    return f


def _script_file(root: Path, skill: str, body: str) -> Path:
    d = root / "skills" / skill / "scripts"
    d.mkdir(parents=True, exist_ok=True)
    f = d / "thing.sh"
    f.write_text(body, encoding="utf-8")
    return f


# ---- 真实仓薄封装（收口套件覆盖）----

def test_real_repo_passes():
    proc = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True)
    assert proc.returncode == 0, f"探测非零退出：\n{proc.stdout}\n{proc.stderr}"


# ---- I3 正例：自推导写法不报 ----

def test_derived_path_not_flagged(tmp_path):
    _test_file(tmp_path, "aind-foo", DERIVED)
    assert selfref.hardcoded_skill_refs(tmp_path) == []


# ---- I3 反例：写死 skill 路径必报 ----

def test_hardcoded_self_path_detected(tmp_path):
    _test_file(tmp_path, "aind-foo", 'RFILE="${ROOT}/skills/aind-foo/scripts/a.sh"\n')
    hits = selfref.hardcoded_skill_refs(tmp_path)
    assert len(hits) == 1
    assert "skills/aind-foo/tests/x.test.sh:1:" in hits[0]


def test_hardcoded_dot_opencode_form_detected(tmp_path):
    _test_file(tmp_path, "aind-bar", 'ENTRY="${ROOT}/.opencode/skills/aind-bar/scripts/b.sh"\n')
    assert len(selfref.hardcoded_skill_refs(tmp_path)) == 1


def test_hardcoded_cross_skill_detected(tmp_path):
    _test_file(tmp_path, "aind-foo", 'X="${ROOT}/skills/aind-bar/scripts/b.sh"\n')
    assert len(selfref.hardcoded_skill_refs(tmp_path)) == 1


# ---- 射程：仅 aind-* 的 tests/*.test.sh ----

def test_non_test_script_exempt(tmp_path):
    _script_file(tmp_path, "aind-foo", 'RFILE="${ROOT}/skills/aind-foo/scripts/a.sh"\n')
    assert selfref.hardcoded_skill_refs(tmp_path) == []


def test_shared_tests_exempt(tmp_path):
    d = tmp_path / "skills" / "_shared" / "tests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "x.test.sh").write_text('X="skills/aind-foo/scripts/a.sh"\n', encoding="utf-8")
    assert selfref.hardcoded_skill_refs(tmp_path) == []


def test_non_test_suffix_exempt(tmp_path):
    d = tmp_path / "skills" / "aind-foo" / "tests"
    d.mkdir(parents=True, exist_ok=True)
    (d / "helper.sh").write_text('X="${ROOT}/skills/aind-foo/scripts/a.sh"\n', encoding="utf-8")
    assert selfref.hardcoded_skill_refs(tmp_path) == []


def test_root_defaults_to_repo():
    assert selfref.ROOT == ROOT
