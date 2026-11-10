#!/usr/bin/env python3
"""声明面根探测原语单测（pytest）。

不变量（规则权威 `skills/_shared/references/base-definition.md` §六）：
- 仅 `.opencode/andops.yaml` → 返回 `.opencode`
- 仅 `.dsh/andops.yaml` → 返回 `.dsh`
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
        (project / host / "andops.yaml").write_text("env: auto\n", encoding="utf-8")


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
