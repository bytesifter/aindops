"""check_trigger_load.py 契约测试（change add-trigger-mechanical-signals）。"""
import json
import subprocess
import sys
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_trigger_load.py"

TRIGGERS_YAML = """triggers:
  paths:
    - match: "skills/**"
      norms: ["norms/core/AGENTS-skill.md"]
    - match: "AGENTS.md"
      norms: ["norms/core/AGENTS-norm-authoring.md"]
    - match: "norms/**/AGENTS-*.md"
      norms: ["norms/core/AGENTS-norm-authoring.md"]
"""


def _run(root, *extra):
    return subprocess.run(
        [sys.executable, str(CHECK), "--root", str(root), *extra],
        capture_output=True, text=True, encoding="utf-8",
    )


def _setup(tmp_path):
    (tmp_path / "norms").mkdir(parents=True, exist_ok=True)
    (tmp_path / "norms" / "agents-defaults.yaml").write_text(TRIGGERS_YAML, encoding="utf-8")
    return tmp_path


def test_single_match(tmp_path):
    """① 路径命中单条映射 -> expected 含对应规范。"""
    root = _setup(tmp_path)
    proc = _run(root, "--paths", "skills/a/SKILL.md")
    data = json.loads(proc.stdout)
    assert data["expected"] == ["norms/core/AGENTS-skill.md"]
    assert proc.returncode == 1  # 无 declared，missing 非空


def test_multi_match_dedup(tmp_path):
    """② 一条路径命中多条映射 -> norms 去重合并。"""
    root = _setup(tmp_path)
    proc = _run(root, "--paths", "AGENTS.md")
    data = json.loads(proc.stdout)
    assert data["expected"] == ["norms/core/AGENTS-norm-authoring.md"]
    assert len(data["matches"]) == 1
    # 一次给两条路径，两条都指同一规范 -> 仍只 1 项
    proc2 = _run(root, "--paths", "AGENTS.md,norms/core/AGENTS-test.md")
    data2 = json.loads(proc2.stdout)
    assert data2["expected"] == ["norms/core/AGENTS-norm-authoring.md"]
    assert len(data2["matches"]) == 2


def test_no_match(tmp_path):
    """③ 未命中任何映射 -> expected 为空且 rc=0。"""
    root = _setup(tmp_path)
    proc = _run(root, "--paths", "README.md")
    data = json.loads(proc.stdout)
    assert data["expected"] == []
    assert data["missing"] == []
    assert proc.returncode == 0


def test_declared_from_report(tmp_path):
    """④ declared 从报告的「触发面加载清单」小节提取。"""
    root = _setup(tmp_path)
    report = tmp_path / "report.md"
    report.write_text(
        "## 留痕\n\n触发面加载清单（check_trigger_load.py）：expected 1 / declared 1 / missing 0"
        "（norms/core/AGENTS-skill.md）\n",
        encoding="utf-8",
    )
    proc = _run(root, "--paths", "skills/a/SKILL.md", "--report", str(report))
    data = json.loads(proc.stdout)
    assert data["declared"] == ["norms/core/AGENTS-skill.md"]
    assert data["missing"] == []
    assert proc.returncode == 0


def test_missing_diff(tmp_path):
    """⑤ missing = expected - declared。"""
    root = _setup(tmp_path)
    report = tmp_path / "report.md"
    report.write_text(
        "触发面加载清单（check_trigger_load.py）：expected 2 / declared 1（norms/core/AGENTS-skill.md）\n",
        encoding="utf-8",
    )
    proc = _run(root, "--paths", "skills/a/SKILL.md,AGENTS.md", "--report", str(report))
    data = json.loads(proc.stdout)
    assert data["missing"] == ["norms/core/AGENTS-norm-authoring.md"]
    assert proc.returncode == 1


def test_exit_codes_and_empty(tmp_path):
    """⑥ 退出码语义 + 空 paths 边界（tasks 2.3）。"""
    root = _setup(tmp_path)
    proc = _run(root, "--paths", "")
    data = json.loads(proc.stdout)
    assert data["expected"] == []
    assert proc.returncode == 0

    report = tmp_path / "report.md"
    report.write_text(
        "触发面加载清单：expected 1 / declared 1（norms/core/AGENTS-norm-authoring.md）\n",
        encoding="utf-8",
    )
    ok = _run(root, "--paths", "AGENTS.md", "--report", str(report))
    assert ok.returncode == 0


def test_yaml_missing(tmp_path):
    """边界：yaml 缺失 -> 明确 JSON + rc=2（不抛栈）。"""
    proc = _run(tmp_path, "--paths", "AGENTS.md")
    data = json.loads(proc.stdout)
    assert data["error"]
    assert proc.returncode == 2


def test_git_unavailable(tmp_path):
    """边界：非 git 目录走 --base -> 明确 JSON + rc=2（不抛栈）。"""
    root = _setup(tmp_path)
    proc = _run(root, "--base", "origin/master")
    data = json.loads(proc.stdout)
    assert data["error"]
    assert "git diff" in data["error"]
    assert proc.returncode == 2
