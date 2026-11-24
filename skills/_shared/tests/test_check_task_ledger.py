"""check_task_ledger 单测：正例 + 造坏样例。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECK = ROOT / "skills" / "_shared" / "tests" / "check_task_ledger.py"

VALID = """# 任务台账

## 开放任务

| 编号 | 任务 | 关联 | 证据（短指针） | 状态 | 去向 |
|---|---|---|---|---|---|
| T-01 | 探讨 sdk 接入 | 待登记:D-22 | `dev-notes/analysis/x.md` | 待办 | - |
| T-02 | 追踪 upstream 变更 | 待登记:M-90 | `dev-notes/analysis/y.md` | 进行中 | - |

## 已完成 / 已转出（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| T-03 | 已转 | 转为需求 | D-90 | 2026-11-20 |
"""


def run(tmp_path, text):
    path = tmp_path / "tasks.md"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(CHECK), str(path)],
        capture_output=True,
        text=True,
    )


def test_valid_ledger_passes(tmp_path):
    r = run(tmp_path, VALID)
    assert r.returncode == 0, r.stdout


def test_column_count_mismatch_rejected(tmp_path):
    text = VALID.replace(
        "| T-01 | 探讨 sdk 接入 | 待登记:D-22 | `dev-notes/analysis/x.md` | 待办 | - |",
        "| T-01 | 探讨 sdk 接入 | 待登记:D-22 | `dev-notes/analysis/x.md` | 70 [4,4,1,3,3] | 待办 | - |",
    )
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "列数" in r.stdout


def test_open_status_rejected(tmp_path):
    text = VALID.replace("| 待办 | - |", "| 已完成(x) | - |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "状态非法" in r.stdout


def test_unresolvable_link_rejected(tmp_path):
    text = VALID.replace("待登记:M-90", "M-999")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "关联不可解析" in r.stdout


def test_link_format_rejected(tmp_path):
    text = VALID.replace("待登记:M-90", "docs/x.md")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "关联格式非法" in r.stdout


def test_index_result_closed_set(tmp_path):
    text = VALID.replace("| T-03 | 已转 |", "| T-03 | 关闭 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "结果非法" in r.stdout


def test_index_date_format_rejected(tmp_path):
    text = VALID.replace("| D-90 | 2026-11-20 |", "| D-90 | 11-20 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "日期非法" in r.stdout
