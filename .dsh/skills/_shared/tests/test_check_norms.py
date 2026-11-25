#!/usr/bin/env python3
"""收口闸门：调用规范体系自带一致性检查器，断言当前规范体系无确定性违规。

薄封装：真正的判定逻辑在 `check_norms.py`（规范体系自带，位置由根 `AGENTS.md` §六 声明）。
本用例使收口套件（`python -m pytest skills/_shared/tests`）自动覆盖规范一致性检查。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECK = Path(__file__).resolve().parent / "check_norms.py"


def test_norms_consistency():
    proc = subprocess.run(
        [sys.executable, str(CHECK), str(ROOT), "--format", "json"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, f"检查器非零退出：\n{proc.stdout}\n{proc.stderr}"
    data = json.loads(proc.stdout)
    assert data["summary"]["errors"] == 0, f"存在确定性违规：{data['findings']}"


def test_wrong_root_rejected():
    """传 `norms/` 子目录 -> 用法错误 rc=2 且只报一条 finding（F-63 / F-163）。

    根目录的定义是「含根 `AGENTS.md`」的那一级；传错根时报错 [必须] 可执行、
    且 [禁止] 伪装成 22+ 条「规范文件缺失」。
    """
    proc = subprocess.run(
        [sys.executable, str(CHECK), str(ROOT / "norms"), "--format", "json"],
        capture_output=True, text=True,
    )
    assert proc.returncode == 2, (
        f"期望用法错误 rc=2，实际 rc={proc.returncode}：\n{proc.stdout}\n{proc.stderr}"
    )
    data = json.loads(proc.stdout)
    issues = [item["issue"] for item in data["findings"]]
    assert len(issues) == 1, f"期望恰 1 条 finding，实际 {len(issues)} 条：{issues[:5]}"
    assert "根 AGENTS.md" in issues[0], f"finding 未指向根目录问题：{issues[0]}"
