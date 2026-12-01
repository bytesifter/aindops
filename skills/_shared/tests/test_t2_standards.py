#!/usr/bin/env python3
"""T2（master 集成验证）三条口径断言（change refactor-closeout-standards 3.4）。

守的纪律（对应台账 F-31 / F-43 / F-44 与 design D3 / D4 / D5 / D6）：
  T1 门禁读面 = feature worktree（[禁止] `--dir master` 读未合并分支的计划与证据）
  T2 隔离工作树 = `master-t2-<时间戳>` detached @ `origin/master`（不复用共享 master worktree）
  T2 证据入库前 = 复跑 `check_issue_ledger.py` / `check_norms.py`，红则先修
  T2 覆盖 = 按 profile、不继承计划 `not_needed`（豁免语义分离）
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ADMIT = ROOT / "skills/aind-feature-admit/references/integration-standards.md"


def _text():
    return ADMIT.read_text(encoding="utf-8")


def test_gate_reads_feature_worktree():
    text = _text()
    assert "--dir" in text
    assert "feature worktree" in text
    # 禁令必须到位：不得以 --dir master 读未合并分支
    assert re.search(r"\[禁止\]\s*以 `--dir master`", text), "缺「[禁止] --dir master 读未合并分支」"


def test_t2_isolated_worktree():
    text = _text()
    assert "master-t2-" in text, "缺 T2 隔离树命名（master-t2-<时间戳>）"
    assert "detached" in text, "缺 detached 工作树形态"
    assert "origin/master" in text, "缺隔离树基线 origin/master"
    assert re.search(r"\[禁止\]\s*复用共享", text), "缺「[禁止] 复用共享 master worktree」"


def test_t2_evidence_gate_rerun():
    text = _text()
    assert "check_issue_ledger.py" in text, "缺台账 checker 名"
    assert "check_norms.py" in text, "缺规范 checker 名"
    # 红则先修 / 禁红树证据入库
    assert re.search(r"红则|先修正|先修", text), "缺「红则先修」语义"
    assert re.search(r"\[禁止\].{0,20}红树证据入库", text), "缺「[禁止] 红树证据入库」"


def test_t2_coverage_not_inheriting_plan_waiver():
    text = _text()
    assert "不继承" in text, "缺「T2 不继承计划 not_needed」"
    assert re.search(r"独立人工确认", text), "缺 T2 跳层的独立人工确认记录要求"
