"""check_demand_backlog 单测：正例 + 造坏样例（先例 test_check_issue_ledger.py；评分列口径对齐 D9 融合）。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECK = ROOT / "skills" / "_shared" / "tests" / "check_demand_backlog.py"

VALID = """# 需求台账

## 开放需求

| 编号 | 需求 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|
| D-01 | 需求环节生产者 | 证据 | 影响 | 55 [3,4,1,3,2] | P1 | 待立项 | 未立项 |
| D-02 | 暂缓项 | 证据 | 影响 | 52 [3,4,1,2,2] | P2 | 暂缓 | 复议触发点：下次立项排期时 |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| D-03 | 已交付 | 已交付的旧需求 | change-x | 2026-11-12 |
| D-04 | 已拒绝 | 被否决的方向 | 理由：不值投入 | 2026-11-12 |
"""


def run(tmp_path, text):
    path = tmp_path / "backlog.md"
    path.write_text(text, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(CHECK), str(path)],
        capture_output=True,
        text=True,
    )


def test_valid_backlog_passes(tmp_path):
    assert run(tmp_path, VALID).returncode == 0


def test_duplicate_id_rejected(tmp_path):
    text = VALID.replace("| D-04 | 已拒绝 |", "| D-01 | 已拒绝 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "编号重复" in r.stdout


def test_bad_id_format_rejected(tmp_path):
    text = VALID.replace("| D-01 |", "| D-1 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "编号非法" in r.stdout


def test_bad_score_rejected(tmp_path):
    text = VALID.replace("| 55 [3,4,1,3,2] |", "| 55分 [3,4,1,3,2] |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "评分列非法" in r.stdout


def test_delivered_status_in_open_rejected(tmp_path):
    text = VALID.replace("| 55 [3,4,1,3,2] | P1 | 待立项 | 未立项 |", "| 55 [3,4,1,3,2] | P1 | 已交付(change-x) | change-x |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "状态非法" in r.stdout


def test_deferred_without_trigger_rejected(tmp_path):
    text = VALID.replace("复议触发点：下次立项排期时", "`change-y`")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "复议触发点" in r.stdout


def test_dispatched_without_target_rejected(tmp_path):
    text = VALID.replace("| 55 [3,4,1,3,2] | P1 | 待立项 | 未立项 |", "| 55 [3,4,1,3,2] | P1 | 已立项(change-x) |  |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "已立项但去向为空" in r.stdout


def test_rejected_without_reason_rejected(tmp_path):
    text = VALID.replace("| 理由：不值投入 |", "| change-x |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "理由" in r.stdout


def test_bad_result_in_index_rejected(tmp_path):
    text = VALID.replace("| D-03 | 已交付 |", "| D-03 | 已立项 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "结果非法" in r.stdout


def test_bad_priority_rejected(tmp_path):
    text = VALID.replace("| P1 | 待立项 |", "| P9 | 待立项 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "优先级非法" in r.stdout


def test_bad_index_date_rejected(tmp_path):
    text = VALID.replace("| 2026-11-12 |", "| 2026/11/12 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "日期非法" in r.stdout


def test_id_in_both_sections_rejected(tmp_path):
    text = VALID.replace("| D-03 | 已交付 |", "| D-01 | 已交付 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "同时出现" in r.stdout


def test_repo_backlog_passes():
    backlog = ROOT / "dev-notes" / "backlog.md"
    if backlog.exists():
        assert subprocess.run([sys.executable, str(CHECK), str(backlog)], capture_output=True, text=True).returncode == 0



DISPATCHED = VALID.replace(
    "| D-01 | 需求环节生产者 | 证据 | 影响 | 55 [3,4,1,3,2] | P1 | 待立项 | 未立项 |",
    "| D-01 | 需求环节生产者 | 证据 | 影响 | 55 [3,4,1,3,2] | P1 | 已立项(change-x) | 承接: it-x/w-x/feature/change-x |",
)


def test_carrier_three_segments_pass(tmp_path):
    assert run(tmp_path, DISPATCHED).returncode == 0


def test_carrier_two_segments_rejected(tmp_path):
    text = DISPATCHED.replace("承接: it-x/w-x/feature/change-x", "承接: it-x/w-x")
    result = run(tmp_path, text)
    assert result.returncode == 1
    assert "承接非三段" in result.stdout


def test_carrier_placeholder_iteration_rejected(tmp_path):
    text = DISPATCHED.replace("承接: it-x/w-x/feature/change-x", "承接: 待建迭代/w-x/feature/change-x")
    result = run(tmp_path, text)
    assert result.returncode == 1
    assert "占位值" in result.stdout


def test_carrier_legacy_history_exempt(tmp_path):
    text = DISPATCHED.replace("承接: it-x/w-x/feature/change-x", "承接: 历史（原去向：`x`）")
    assert run(tmp_path, text).returncode == 0

