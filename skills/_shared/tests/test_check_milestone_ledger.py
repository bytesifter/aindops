"""check_milestone_ledger 单测：正例 + 造坏样例。"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECK = ROOT / "skills" / "_shared" / "tests" / "check_milestone_ledger.py"

VALID = """# 里程碑台账

## 开放里程碑项

| 编号 | 里程碑项 | 阶段 | 子项 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |
|---|---|---|---|---|---|---|---|---|---|
| M-01 | 路线图项 | Phase 1 | 待登记:D-22 | `docs/charter.md` | 影响面 | 55 [3,3,1,2,3] | P1 | 待立项 | `add-x` |
| M-04 | 在途项 | Phase 2 | - | `dev-notes/issues.md` | 影响面 | 69 [4,4,1,5,3] | P0 | 已立项(change-x) | 承接: it-x/w-x/feature/change-x |

## 已交付 / 已拒绝（索引）

| 编号 | 结果 | 一句话 | 依据（change / 理由） | 日期 |
|---|---|---|---|---|
| M-02 | 已交付 | 旧里程碑 | change-y | 2026-11-20 |
"""


def run(tmp_path, text):
    path = tmp_path / "milestones.md"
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
        "| M-01 | 路线图项 | Phase 1 | 待登记:D-22 | `docs/charter.md` | 影响面 | 55 [3,3,1,2,3] | P1 | 待立项 | `add-x` |",
        "| M-01 | 路线图项 | Phase 1 | 待登记:D-22 | `docs/charter.md` | 55 [3,3,1,2,3] | P1 | 待立项 | `add-x` |",
    )
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "列数" in r.stdout


def test_invalid_score_rejected(tmp_path):
    text = VALID.replace("55 [3,3,1,2,3]", "55 (3,3,1,2,3)")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "评分列非法" in r.stdout


def test_unresolvable_child_rejected(tmp_path):
    text = VALID.replace("待登记:D-22", "D-999")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "子项不可解析" in r.stdout


def test_child_format_rejected(tmp_path):
    text = VALID.replace("待登记:D-22", "docs/x.md")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "子项格式非法" in r.stdout


def test_in_flight_requires_carrier(tmp_path):
    text = VALID.replace("承接: it-x/w-x/feature/change-x", "无承接记录")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "缺承接记录" in r.stdout


def test_deferred_requires_reconsideration_trigger(tmp_path):
    text = VALID.replace("| M-01 | 路线图项 | Phase 1 | 待登记:D-22 | `docs/charter.md` | 影响面 | 55 [3,3,1,2,3] | P1 | 待立项 | `add-x` |",
                         "| M-01 | 路线图项 | Phase 1 | 待登记:D-22 | `docs/charter.md` | 影响面 | 55 [3,3,1,2,3] | P1 | 暂缓 | `add-x` |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "复议触发点" in r.stdout


def test_index_date_format_rejected(tmp_path):
    text = VALID.replace("| M-02 | 已交付 | 旧里程碑 | change-y | 2026-11-20 |", "| M-02 | 已交付 | 旧里程碑 | change-y | 11-20 |")
    r = run(tmp_path, text)
    assert r.returncode == 1
    assert "日期非法" in r.stdout
