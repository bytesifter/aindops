"""check_issue_ledger 单测：正例 + 造坏样例。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECK = ROOT / "skills" / "_shared" / "tests" / "check_issue_ledger.py"

VALID = """# 问题台账

## 开放问题

| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| F-01 | 入口 | 问题 | 证据 | 影响 | P1 | 待修 | `fix-x` |
| F-03 | skill | 暂缓项 | 证据 | 影响 | P2 | 暂缓 | 复议触发点：下次改 carrier |

## 已关闭（索引）

| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |
|---|---|---|---|
| F-02 | 旧问题 | change-x | 2026-11-11 |
"""


def run(tmp_path, text):
    path = tmp_path / "issues.md"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(CHECK), str(path)],
        capture_output=True,
        text=True,
    )


def test_valid_ledger_passes(tmp_path):
    assert run(tmp_path, VALID).returncode == 0


def test_duplicate_id_rejected(tmp_path):
    text = VALID.replace("| F-02 | 旧问题 | change-x | 2026-11-11 |", "| F-01 | 重复 | change-x | 2026-11-11 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "编号重复" in r.stdout


def test_closed_status_in_open_rejected(tmp_path):
    text = VALID.replace("| P1 | 待修 | `fix-x` |", "| P1 | 已关闭(change-x) | `fix-x` |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "状态非法" in r.stdout


def test_deferred_without_trigger_rejected(tmp_path):
    text = VALID.replace("复议触发点：下次改 carrier", "`fix-y`")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "复议触发点" in r.stdout


def test_bad_domain_and_priority_rejected(tmp_path):
    text = VALID.replace("| F-01 | 入口 |", "| F-01 | 其他 |").replace("| P1 | 待修 |", "| P9 | 待修 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "领域非法" in r.stdout and "优先级非法" in r.stdout


def test_bad_closed_date_rejected(tmp_path):
    text = VALID.replace("| 2026-11-11 |", "| 2026/11/11 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "关闭日非法" in r.stdout


def test_repo_ledger_passes():
    ledger = ROOT / "dev-notes" / "issues.md"
    if ledger.exists():
        assert subprocess.run([sys.executable, str(CHECK), str(ledger)], capture_output=True, text=True).returncode == 0
