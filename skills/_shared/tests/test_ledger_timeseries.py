"""`ledger_timeseries` / `stats --daily` 单元测试（change derive-loop-ops-metrics 批次 1）。

覆盖：迁移批次单列（不入日序列）、关闭日回退、retype 同日一减一加、负存量防护、
grade_events / register_with_score、默认 `stats` 输出键不变、坏事件行只记因不中断。
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

import ledger  # noqa: E402


def _write(root, events, month="events-2026-11.jsonl"):
    events_dir = Path(root) / "dev-notes" / "ledger" / "events"
    events_dir.mkdir(parents=True, exist_ok=True)
    path = events_dir / month
    path.write_text(
        "".join(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n" for event in events),
        encoding="utf-8",
    )
    return path


def _event(ts, etype, item, ledger_key="F", actor="aind-workitem-register", payload=None):
    return {
        "ts": ts,
        "actor": actor,
        "type": etype,
        "ledger": ledger_key,
        "id": item,
        "stage": "pre-dispatch",
        "payload": payload or {"编号": item},
    }


def _migration_register(ts, item, ledger_key="F", score="55 [3,3,1,2,3]"):
    return _event(
        ts, "register", item, ledger_key, actor="ledger-migrate",
        payload={"编号": item, "评分": score},
    )


def _register(ts, item, ledger_key="F", score="55 [3,3,1,2,3]", actor="aind-workitem-register"):
    payload = {"编号": item}
    if score:
        payload["评分"] = score
    return _event(ts, "register", item, ledger_key, actor=actor, payload=payload)


def _close(ts, item, ledger_key="F", close_day=None, date_key="关闭日", actor="aind-workitem-close"):
    payload = {"编号": item, "一句话": "已关闭"}
    if close_day:
        payload[date_key] = close_day
    return _event(ts, "close", item, ledger_key, actor=actor, payload=payload)


def test_migration_batch_excluded_and_series_starts_next_day(tmp_path):
    _write(tmp_path, [
        _migration_register("2026-11-20T23:59:00+08:00", "F-01"),
        _close("2026-11-20T23:59:00+08:00", "F-00", actor="ledger-migrate"),
        _register("2026-11-21T10:00:00+08:00", "F-02"),
        _close("2026-11-22T10:00:00+08:00", "F-01", close_day="2026-11-22"),
    ])
    result = ledger.ledger_timeseries(
        tmp_path, since="2026-11-21", until="2026-11-23"
    )
    batch = result["migration_batch"]
    assert batch["actor"] == "ledger-migrate"
    assert batch["events"] == 2
    assert batch["register"] == 1
    assert batch["close"] == 1
    assert batch["reject"] == 0
    assert batch["dates"] == ["2026-11-20"]
    assert batch["excluded_from_daily"] is True

    assert [row["date"] for row in result["daily"]] == ["2026-11-21", "2026-11-22", "2026-11-23"]
    assert result["daily"][0]["register"] == 1
    assert result["daily"][0]["close"] == 0
    assert result["daily"][1]["close"] == 1
    assert result["window"]["series_start"] == "2026-11-21"
    # 迁移批次留下 1 条开放行（F-01）；11-21 +1 登记 = 2，11-22 关闭 F-01 回到 1
    assert [row["open_end"] for row in result["daily"]] == [2, 1, 1]
    assert result["daily"][1]["net"] == -1
    # 关闭 F-01 的登记属迁移批次 -> 不配对；迁移索引行 F-00 本无 register -> 记 no-register
    assert result["lead_time"]["pairs_usable"] == 0
    assert result["lead_time"]["reasons"] == {"register-migration": 1, "no-register": 1}
    assert result["coverage"]["migration_events_excluded"] == 2


def test_close_date_prefers_payload_and_falls_back_to_ts(tmp_path):
    _write(tmp_path, [
        _register("2026-11-21T10:00:00+08:00", "F-10"),
        _close("2026-11-24T10:00:00+08:00", "F-10", close_day="2026-11-22"),
        _register("2026-11-21T10:00:00+08:00", "F-11"),
        _close("2026-11-23T10:00:00+08:00", "F-11", close_day=None),
        _register("2026-11-25T10:00:00+08:00", "F-12"),
        _close("2026-11-27T10:00:00+08:00", "F-12", close_day="2026-11-26", date_key="日期"),
    ])
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-30")
    lead = result["lead_time"]
    assert lead["closes_total"] == 3
    assert lead["pairs_usable"] == 2
    # F-10：关闭日取 payload 11-22（不是 ts 11-24）-> 1 天；F-12：`日期` 回退键 -> 1 天
    assert lead["median_days"] == 1
    assert lead["max_days"] == 1
    assert lead["reasons"] == {"close-date-fallback": 1}


def test_retype_moves_open_stock_between_ledgers_same_day(tmp_path):
    _write(tmp_path, [
        _register("2026-11-21T10:00:00+08:00", "D-50", ledger_key="D"),
        {
            "ts": "2026-11-22T10:00:00+08:00",
            "actor": "aind-workitem-register",
            "type": "retype",
            "ledger": "D",
            "id": "D-50",
            "stage": "pre-dispatch",
            "payload": {
                "编号": "D-50",
                "to_id": "M-50",
                "to_ledger": "M",
                "理由": "重定为里程碑项",
                "row": {"编号": "M-50"},
            },
        },
        _register("2026-11-23T10:00:00+08:00", "F-60"),
    ])
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-23")
    assert result["daily"][1]["retype"] == 1
    assert result["daily"][1]["net"] == 0  # 聚合净变为 0（源册 -1 / 目标册 +1）
    per_day = {row["date"]: row["open_end"] for row in result["backlog"]["per_day"]}
    assert per_day["2026-11-21"]["D"] == 1
    assert per_day["2026-11-22"]["D"] == 0
    assert per_day["2026-11-22"]["M"] == 1
    assert result["backlog"]["open_current"] == {"F": 1, "D": 0, "M": 1, "T": 0}


def test_negative_stock_guard_never_emits_negative_backlog(tmp_path):
    # 同一编号重复 register：net 逐日累加，但 replay 只产出一条开放行 ->
    # 反推早段存量会为负，必须 clamp 到 0 并记因。
    _write(tmp_path, [
        _register("2026-11-21T10:00:00+08:00", "F-70"),
        _register("2026-11-22T10:00:00+08:00", "F-71"),
        _register("2026-11-22T11:00:00+08:00", "F-71"),
        _register("2026-11-23T10:00:00+08:00", "F-71"),
    ])
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-23")
    assert result["status"] == "partial"
    assert any(reason.startswith("negative-stock-guard") for reason in result["reasons"])
    assert all(row["open_end"] >= 0 for row in result["daily"])
    assert result["backlog"]["open_total_current"] == 2
    guard_rows = [row for row in result["backlog"]["per_day"]]
    assert all(sum(row["open_end"].values()) >= 0 for row in guard_rows)


def test_grade_events_and_register_with_score_reported_side_by_side(tmp_path):
    _write(tmp_path, [
        _register("2026-11-21T10:00:00+08:00", "F-80", score="55 [3,3,1,2,3]"),
        _register("2026-11-22T10:00:00+08:00", "F-81", score=""),
        {
            "ts": "2026-11-23T10:00:00+08:00",
            "actor": "aind-workitem-grade",
            "type": "grade",
            "ledger": "F",
            "id": "F-81",
            "stage": "pre-dispatch",
            "payload": {"编号": "F-81", "评分": "40 [2,3,1,1,3]", "优先级": "P2"},
        },
    ])
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-23")
    assert result["grade"] == {"grade_events": 1, "register_with_score": 1}
    assert result["daily"][2]["grade"] == 1
    assert result["daily"][0]["register"] == 1


def test_bad_event_line_recorded_without_aborting(tmp_path):
    _write(tmp_path, [_register("2026-11-21T10:00:00+08:00", "F-90")])
    path = tmp_path / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl"
    with path.open("a", encoding="utf-8") as handle:
        handle.write("{not json}\n")
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-21")
    assert result["status"] == "partial"
    assert result["coverage"]["bad_event_lines"] == 1
    assert "bad-event-line:events-2026-11.jsonl:2" in result["reasons"]
    assert result["daily"][0]["register"] == 1


def test_window_excludes_events_outside_range_and_reports_unavailable(tmp_path):
    _write(tmp_path, [
        _register("2026-11-21T10:00:00+08:00", "F-100"),
        _register("2026-12-01T10:00:00+08:00", "F-101"),
    ])
    result = ledger.ledger_timeseries(tmp_path, since="2026-11-21", until="2026-11-22")
    assert [row["date"] for row in result["daily"]] == ["2026-11-21", "2026-11-22"]
    assert result["totals"]["register"] == 1
    assert result["backlog"]["open_total_current"] == 2
    # 12-01 登记在窗口之后：反推时先扣掉，窗口末日存量仍是 1
    assert result["daily"][-1]["open_end"] == 1

    empty = tmp_path / "empty"
    empty.mkdir()
    missing = ledger.ledger_timeseries(empty, since="2026-11-21", until="2026-11-22")
    assert missing["status"] == "unavailable"
    assert missing["daily"] is None
    assert missing["reasons"] == ["no-event-stream"]


def test_invalid_window_arguments_raise(tmp_path):
    _write(tmp_path, [_register("2026-11-21T10:00:00+08:00", "F-110")])
    try:
        ledger.ledger_timeseries(tmp_path, since="2026-13-01")
    except ValueError as error:
        assert "since" in str(error)
    else:  # pragma: no cover - 断言分支
        raise AssertionError("非法日期应抛 ValueError")
    try:
        ledger.ledger_timeseries(tmp_path, since="2026-11-25", until="2026-11-21")
    except ValueError as error:
        assert "晚于" in str(error)
    else:  # pragma: no cover
        raise AssertionError("since > until 应抛 ValueError")


def test_stats_cli_default_keys_unchanged(tmp_path, capsys):
    _write(tmp_path, [
        _migration_register("2026-11-20T23:59:00+08:00", "F-01"),
        _register("2026-11-21T10:00:00+08:00", "F-02"),
    ])
    assert ledger.main(["stats", "--root", str(tmp_path)]) == 0
    data = json.loads(capsys.readouterr().out)
    assert sorted(data) == sorted([
        "open", "closed_total", "status_distribution", "registers_by_month",
        "in_flight_ids", "in_flight_anomalies", "dispatch_batches",
    ])
    assert "timeseries" not in data


def test_stats_cli_daily_appends_timeseries(tmp_path, capsys):
    _write(tmp_path, [
        _migration_register("2026-11-20T23:59:00+08:00", "F-01"),
        _register("2026-11-21T10:00:00+08:00", "F-02"),
    ])
    assert ledger.main([
        "stats", "--root", str(tmp_path), "--daily",
        "--since", "2026-11-21", "--until", "2026-11-22",
    ]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "timeseries" in data
    assert sorted(data["timeseries"]) == sorted([
        "status", "window", "daily", "totals", "lead_time", "grade",
        "migration_batch", "backlog", "coverage", "reasons",
    ])
    assert data["timeseries"]["migration_batch"]["events"] == 1
    assert data["timeseries"]["grade"]["grade_events"] == 0


def test_stats_cli_rejects_bad_window(tmp_path, capsys):
    _write(tmp_path, [_register("2026-11-21T10:00:00+08:00", "F-120")])
    assert ledger.main(["stats", "--root", str(tmp_path), "--daily", "--since", "2026-11-31"]) == 2
    assert "since" in capsys.readouterr().err
