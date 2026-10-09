#!/usr/bin/env python3
"""收口闸门：调用基础定义不变量检查器，断言当前 skill 体系满足不变量。

薄封装：真正的判定逻辑在 `check_base_definition.py`。
本用例使收口套件（`python -m pytest skills/_shared/tests`）自动覆盖基础定义不变量。
"""
import subprocess
import sys
from pathlib import Path

CHECK = Path(__file__).resolve().parent / "check_base_definition.py"


def test_base_definition_invariants():
    proc = subprocess.run([sys.executable, str(CHECK)], capture_output=True, text=True)
    assert proc.returncode == 0, f"检查器非零退出：\n{proc.stdout}\n{proc.stderr}"
