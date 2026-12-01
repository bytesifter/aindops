#!/usr/bin/env python3
"""声明面根探测原语单测（pytest）。

不变量（规则权威 `skills/_shared/references/base-definition.md` §六）：
- 仅 `.opencode/aindops.yaml` → 返回 `.opencode`（旧名 andops.yaml 兼容）
- 仅 `.dsh/aindops.yaml` → 返回 `.dsh`（旧名 andops.yaml 兼容）
- 两者都有 → 分裂（fail-closed）
- 都没有 → 未安装
"""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import declaration_root  # noqa: E402


def _install(project: Path, hosts):
    for host in hosts:
        (project / host).mkdir(parents=True, exist_ok=True)
        (project / host / "aindops.yaml").write_text("env: auto\n", encoding="utf-8")


def test_detect_opencode_only(tmp_path):
    _install(tmp_path, [".opencode"])
    assert declaration_root.detect(tmp_path) == (".opencode", "ok")


def test_detect_dsh_only(tmp_path):
    _install(tmp_path, [".dsh"])
    assert declaration_root.detect(tmp_path) == (".dsh", "ok")


def test_detect_split_is_fail_closed(tmp_path):
    _install(tmp_path, [".opencode", ".dsh"])
    host, status = declaration_root.detect(tmp_path)
    assert host is None
    assert status == "split:.opencode,.dsh"


def test_detect_missing(tmp_path):
    assert declaration_root.detect(tmp_path) == (None, "missing")


def test_detect_legacy_marker_compat(tmp_path):
    """旧名 andops.yaml 兼容回退：新名缺省时仍能识别声明面（产品更名过渡期）。"""
    (tmp_path / ".opencode").mkdir()
    (tmp_path / ".opencode" / "andops.yaml").write_text("env: auto\n", encoding="utf-8")
    assert declaration_root.detect(tmp_path) == (".opencode", "ok")


def test_cli_exit_codes(tmp_path):
    script = Path(declaration_root.__file__)
    _install(tmp_path, [".dsh"])
    ok = subprocess.run([sys.executable, str(script), str(tmp_path)], capture_output=True, text=True)
    assert ok.returncode == 0
    assert ok.stdout.strip() == ".dsh"

    split = tmp_path / "split"
    split.mkdir()
    _install(split, [".opencode", ".dsh"])
    bad = subprocess.run([sys.executable, str(script), str(split)], capture_output=True, text=True)
    assert bad.returncode == 2
    assert "声明面分裂" in bad.stderr

    empty = tmp_path / "empty"
    empty.mkdir()
    missing = subprocess.run([sys.executable, str(script), str(empty)], capture_output=True, text=True)
    assert missing.returncode == 1
    assert "未安装" in missing.stderr


# ---------- 分裂处置三要素（change harden-declaration-face-uniqueness 4.x） ----------

def _split_face(tmp_path: Path):
    _install(tmp_path, [".opencode", ".dsh"])
    (tmp_path / ".opencode" / "machines").mkdir()
    (tmp_path / ".opencode" / "machines" / "active").write_text("m1\n", encoding="utf-8")
    (tmp_path / ".opencode" / ".andops-manifest.json").write_text("{}", encoding="utf-8")
    return tmp_path


def test_split_disposal_has_three_elements_and_keeps_richer_face(tmp_path):
    """处置三要素：保留哪一份 / 依据 / 删除命令；评分优先 machines 非空 + manifest 在位。"""
    project = _split_face(tmp_path)
    advice = declaration_root.split_disposal(project, [".opencode", ".dsh"])
    assert "建议保留 .opencode/aindops.yaml" in advice
    assert "依据：" in advice
    assert "rm -rf .dsh/" in advice
    assert "禁止" in advice and "自动执行" in advice


def test_split_cli_prints_disposal_and_deletes_nothing(tmp_path):
    project = _split_face(tmp_path)
    before = sorted(p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file())
    proc = subprocess.run([sys.executable, str(Path(declaration_root.__file__)), str(project)],
                          capture_output=True, text=True)
    assert proc.returncode == 2
    assert "声明面分裂" in proc.stderr
    assert "建议保留" in proc.stderr and "依据" in proc.stderr and "rm -rf" in proc.stderr
    after = sorted(p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file())
    assert before == after, "分裂处置 [禁止] 自动删除（文件集合不得变化）"


def test_hosts_config_from_defaults_and_fallback(monkeypatch, tmp_path):
    """候选清单来自 defaults `hosts` 段；缺失时回落内置兜底同值。"""
    repo = tmp_path / "repo"
    (repo / "norms").mkdir(parents=True)
    (repo / "norms" / "agents-defaults.yaml").write_text(
        "hosts:\n  dirs: [.opencode, .dsh]\n  marker: \"aindops.yaml\"\n", encoding="utf-8")
    monkeypatch.setattr(declaration_root, "_repo_root", lambda: repo)
    assert declaration_root._hosts_config() == ((".opencode", ".dsh"), "aindops.yaml")
    (repo / "norms" / "agents-defaults.yaml").write_text("toolchain: {}\n", encoding="utf-8")
    assert declaration_root._hosts_config() == ((".opencode", ".dsh"), "aindops.yaml")


# ---------- F-173：分发副本取声明值而非内置兜底 ----------


def _load_mirror(path: Path, name: str):
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return mod


def test_host_dirs_resolve_from_mirror_root(tmp_path):
    """分发副本（`<repo>/.dsh/skills/_shared/`）读临时仓的 hosts 段，而非内置兜底。"""
    import shutil

    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    (repo / "norms").mkdir()
    (repo / "norms" / "agents-defaults.yaml").write_text(
        "hosts:\n  dirs: [.foo, .bar]\n  marker: \"custom.yaml\"\n", encoding="utf-8")
    shutil.copytree(Path(__file__).resolve().parents[1], repo / ".dsh" / "skills" / "_shared")
    mirrored = repo / ".dsh" / "skills" / "_shared" / "declaration_root.py"
    mod = _load_mirror(mirrored, "dr_mirror_f173")
    assert mod.HOST_DIRS == (".foo", ".bar")
    assert mod.MARKER == "custom.yaml"
