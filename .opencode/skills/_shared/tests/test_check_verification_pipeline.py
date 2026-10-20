#!/usr/bin/env python3
"""验证流水线契约检查器单测（pytest）。

TDD 顺序：先让契约结构 / 步骤覆盖为绿，skill 侧与引用声明为红；随后在
qualify / admit / 规范 / 引用声明任务中逐项转绿。
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_verification_pipeline as c  # noqa: E402

CHECK = Path(__file__).resolve().parent / "check_verification_pipeline.py"


def test_contract_structure():
    assert c.check_contract() == []


def test_qualify_cites_contract():
    for path in (c.QUALIFY_STD, c.QUALIFY_SKILL):
        assert "verification-pipeline.md" in c.read(path), f"{path} 未引用契约"


def test_qualify_no_build_before_unit():
    assert not c.contains_ordered(c.read(c.QUALIFY_STD), c.QUALIFY_OLD_ORDER)


def test_admit_cites_contract():
    for path in (c.ADMIT_STD, c.ADMIT_SKILL):
        assert "verification-pipeline.md" in c.read(path), f"{path} 未引用契约"


def test_admit_no_old_order():
    text = c.read(c.ADMIT_STD)
    for old in c.ADMIT_OLD_ORDER:
        assert old not in text, f"admit 仍保留旧顺序句：{old}"


def test_admit_profile_renamed():
    text = c.read(c.ADMIT_STD)
    assert c.ADMIT_PROFILE_HEADER not in text
    assert "unit-only" in text
    assert c.ADMIT_PROFILE_NOTE not in text
    assert c.ADMIT_SKILL_SMOKE not in c.read(c.ADMIT_SKILL)


def test_deploy_layers_covered():
    assert c.check_deploy_layers() == []


def test_deploy_order_clause_removed():
    assert c.check_deploy_order() == []


def test_norm_refs_resolve_and_declared():
    assert c.check_norm_refs() == []


def test_checker_exit_zero():
    proc = subprocess.run(
        [sys.executable, str(CHECK)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, f"检查器非零退出：\n{proc.stdout}\n{proc.stderr}"
