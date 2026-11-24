"""`retype` 事件单测：schema 闭集 / 重放双册生效 / append 目标册重号拒绝。"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

import ledger  # noqa: E402

TS = "2026-11-24T20:00:00+08:00"

REGISTER_D = {
    "ts": "2026-11-20T09:00:00+08:00",
    "actor": "and-workitem-register",
    "type": "register",
    "ledger": "D",
    "stage": "pre-dispatch",
    "id": "D-90",
    "payload": {
        "编号": "D-90",
        "需求": "路线图级目标",
        "证据（短指针）": "docs/charter.md:1",
        "影响": "影响面",
        "评分": "55 [3,3,1,2,3]",
        "优先级": "P1",
        "状态": "待立项",
        "去向": "未立项",
    },
}


def _seed(tmp_path):
    (tmp_path / "dev-notes" / "ledger" / "events").mkdir(parents=True)
    events = tmp_path / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl"
    events.write_text(
        json.dumps(REGISTER_D, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8"
    )
    return tmp_path


def _retype_event(**overrides):
    event = {
        "ts": TS,
        "actor": "and-workitem-register",
        "type": "retype",
        "ledger": "D",
        "stage": "pre-dispatch",
        "id": "D-90",
        "payload": {
            "编号": "D-90",
            "to_id": "M-90",
            "to_ledger": "M",
            "理由": "跨迭代多阶段目标，重定为里程碑项",
            "row": {
                "里程碑项": "路线图级目标",
                "阶段": "Phase 1",
                "子项": "-",
                "证据（短指针）": "docs/charter.md:1",
                "影响": "影响面",
                "评分": "55 [3,3,1,2,3]",
                "优先级": "P1",
                "状态": "待立项",
                "去向": "未立项",
            },
        },
    }
    event.update(overrides)
    return event


def test_validate_event_accepts_retype(tmp_path):
    assert ledger.validate_event(_retype_event()) == []


def test_validate_event_rejects_missing_row(tmp_path):
    event = _retype_event()
    del event["payload"]["row"]
    assert any("row" in finding for finding in ledger.validate_event(event))


def test_validate_event_rejects_prefix_mismatch():
    event = _retype_event()
    event["payload"]["to_id"] = "F-90"  # 形态合法但与 to_ledger=M 前缀不符
    assert any("前缀与 to_ledger 不符" in finding for finding in ledger.validate_event(event))


def test_validate_event_rejects_unregistered_ledger_prefix():
    event = _retype_event()
    event["payload"]["to_id"] = "T-90"  # T 册未注册时先报形态非法（册集合闭集）
    assert any("形态非法" in finding for finding in ledger.validate_event(event))


def test_validate_event_rejects_wrong_stage():
    event = _retype_event(stage="dispatch")
    assert any("pre-dispatch" in finding for finding in ledger.validate_event(event))


def test_replay_moves_row_between_ledgers(tmp_path):
    root = _seed(tmp_path)
    result = ledger.append_event(root, _retype_event())
    assert result["status"] == "appended", result

    source = ledger.replay_ledger(root, "D")
    assert [row["id"] for row in source["open_rows"]] == []

    target = ledger.replay_ledger(root, "M")
    assert [row["id"] for row in target["open_rows"]] == ["M-90"]
    moved = target["open_rows"][0]
    assert moved["里程碑项"] == "路线图级目标"
    assert moved["评分"] == "55 [3,3,1,2,3]"
    assert moved["阶段"] == "Phase 1"


def test_append_rejects_duplicate_target_id(tmp_path):
    root = _seed(tmp_path)
    existing = dict(REGISTER_D)
    existing.update({"ledger": "M", "id": "M-90", "payload": {
        "编号": "M-90", "里程碑项": "已有项", "阶段": "Phase 1", "子项": "-",
        "证据（短指针）": "e", "影响": "i", "评分": "55 [3,3,1,2,3]",
        "优先级": "P1", "状态": "待立项", "去向": "未立项",
    }})
    assert ledger.append_event(root, existing)["status"] == "appended"

    result = ledger.append_event(root, _retype_event(
        ts="2026-11-24T20:10:00+08:00",
    ))
    assert result["ok"] is False
    assert "已存在 M-90" in " ".join(result["findings"])


def test_render_reflects_retype_both_sides(tmp_path):
    root = _seed(tmp_path)
    ledger.append_event(root, _retype_event())
    rendered = ledger.render_to_files(root)
    assert rendered["ok"], rendered
    issues_d = (root / "dev-notes" / "backlog.md").read_text(encoding="utf-8")
    milestones_m = (root / "dev-notes" / "milestones.md").read_text(encoding="utf-8")
    assert "D-90" not in issues_d.split("## 开放需求", 1)[1].split("## 已交付", 1)[0]
    assert "M-90" in milestones_m
