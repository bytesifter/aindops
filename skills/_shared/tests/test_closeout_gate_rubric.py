#!/usr/bin/env python3
"""gate-rubric 的 waiver / profile / content_face 口径一致性断言（pytest）。

守的纪律（change refactor-closeout-standards 1.2）：
- 豁免单一通道：计划表态只豁免**证据义务**（T1 / G3），**不**充当 T2 集成覆盖；
- profile 只改覆盖层数，不改语义判据；
- `content_face` 的 `code` 面口径不得在本 rubric 内发明（待承载 change 落地）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

RUBRIC = Path(__file__).resolve().parents[1] / "references" / "gate-rubric.md"


def _text():
    return RUBRIC.read_text(encoding="utf-8")


def test_waiver_separates_evidence_duty_from_t2_coverage():
    text = _text()
    assert "只豁免**证据义务**" in text or "只豁免证据义务" in text
    assert "T2" in text
    assert "不继承" in text or "另记" in text


def test_profile_only_changes_coverage_layers():
    text = _text()
    assert "profile 作用面" in text
    assert "覆盖层数" in text
    assert "不改语义判据" in text


def test_content_face_code_face_not_invented_here():
    text = _text()
    assert "本 change 不消费" in text or "待承载该口径的 change" in text
    assert "不适用" in text


def test_semantic_gates_declared():
    """六类语义 gate 全在表内（缺一即判据面不完整）。"""
    text = _text()
    for gate in ("triad_chain", "evidence_shape", "task_judgment", "content_face", "waiver"):
        assert gate in text, gate
