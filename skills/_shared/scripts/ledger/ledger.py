#!/usr/bin/env python3
"""ledger.py —— 工作项台账评分 / 登记计划 / 派发取数 / 事件写入（纯标准库）

评分判据：`norms/flow/AGENTS-priority.md` §四-§六；记法：§七。取数提示位与保底数值取
`agents-defaults.yaml` 的 `priority` 段（缺省用内置兜底）。机械计算、查重与目标
校验之外，本脚本自 ledger-event-store 起承载台账**唯一写入口**：`append` 事件
追加（CAS 互斥 + 幂等查重），两本 md 是 render 的只读投影——[禁止] 直接编辑投影。
"""

import argparse
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

WEIGHTS = {"impact": 30, "frequency": 25, "irreversibility": 20, "leverage": 15, "cost": 10}
FLOORS = {"impact_blocking": 65, "irreversibility_max": 60}
BANDS = {"p0_min": 68, "p1_min": 50}
PICK_N = 3

# 开放表行解析（与 check_issue_ledger / check_demand_backlog 的 _rows 同语义：
# 竖线分列、跳过表头与分隔行）；状态闭集在台账文件头，此处只认前缀。
DISPATCHABLE_PREFIX = ("待修", "待立项")
DISPOSITION_CARRIER = "承接:"


def score(labels: dict, weights: dict | None = None, floors: dict | None = None, bands: dict | None = None) -> dict:
    """labels: {impact, frequency, irreversibility, leverage, cost} 0-5。"""
    weights = weights or WEIGHTS
    floors = floors or FLOORS
    bands = bands or BANDS
    total = sum(weights[key] * labels[key] / 5 for key in weights)
    if labels.get("impact") == 5:
        total = max(total, floors["impact_blocking"])
    if labels.get("irreversibility") == 5:
        total = max(total, floors["irreversibility_max"])
    if total >= bands["p0_min"]:
        band = "P0"
    elif total >= bands["p1_min"]:
        band = "P1"
    else:
        band = "P2"
    return {"total": int(round(total)), "band": band}


def plan_registration(pending: list[dict], ledger_text: str) -> list[dict]:
    """按证据指针查重：证据已出现在台账中 -> exists=true，调用方改更新而非新增。"""
    plan: list[dict] = []
    for item in pending:
        evidence = str(item.get("evidence") or item.get("source") or "")
        plan.append({**item, "exists": bool(evidence) and evidence in ledger_text})
    return plan


def parse_open_rows(ledger_text: str) -> list[dict]:
    """解析台账开放表为行字典（编号/状态/评分总分/去向）。

    同 check_issue_ledger / check_demand_backlog 的行语义：竖线分列、跳过表头与
    分隔行；两本台账列数不同，但倒数三列恒为 评分 / 优先级 / 状态 / 去向 之前
    还有 影响 —— 这里按「首列=编号、含总分记法的列=评分」定位，不依赖列数。
    """
    rows: list[dict] = []
    for line in ledger_text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "":
            cells = cells[1:]
        if not cells or cells[0] == "编号" or set(cells[0]) <= {"-", " "}:
            continue
        if not EVENT_ID_RE.match(cells[0]):
            continue
        score_cell = next((c for c in cells if re.match(r"^\d{1,3} \[\d,\d,\d,\d,\d\]$", c)), "")
        total = int(score_cell.split(" ")[0]) if score_cell else -1
        rows.append(
            {
                "id": cells[0],
                "total": total,
                "status": cells[-2],
                "disposition": cells[-1],
                "cells": cells,
                "text": " ".join(cells),
            }
        )
    return rows


# 承接记录（`承接: <迭代>/<worktree>/<branch>`）：派发锁定的唯一机械锚
CARRIER_MARK = "承接:"
CARRIER_PLACEHOLDERS = {"待建迭代", "待定", "-", ""}
LEGACY_CARRIER_PREFIX = "历史"
CARRIER_IN_FLIGHT_PREFIX = ("已派发", "已立项")
# 承接态四态（change fix-inflight-carrier-closure D1）：legacy / live / dangling / stale
CARRIER_STATES = ("legacy", "live", "dangling", "stale", "unknown")
STALE_CANDIDATE_REASON = "承接失效（载体已回收）→ 可重派"


def query_ledger(
    root: Path,
    *,
    ledger_key: str | None = None,
    status: str | None = None,
    domain: str | None = None,
    priority: str | None = None,
    min_total: int | None = None,
    ids: list[str] | None = None,
) -> list[dict]:
    """台账查询（D-11）：事件流重放得开放行状态，五维过滤（维度闭集见 --help）。

    过滤维度：ledger（F/D）、status（前缀匹配，如 `已派发`）、domain（F 册）、
    priority（P0/P1/P2）、min_total（评分下限）、ids（编号清单）。JSON 友好输出。
    """
    keys = [ledger_key] if ledger_key else list(LEDGER_KEYS)
    id_set = set(ids or [])
    rows: list[dict] = []
    for key in keys:
        for row in replay_ledger(root, key)["open_rows"]:
            score_cell = str(row.get("评分") or "")
            parsed = _parse_score_cell(score_cell)
            entry = {
                "ledger": key,
                "id": row.get("id", ""),
                "status": str(row.get("状态") or ""),
                "domain": str(row.get("领域") or ""),
                "priority": str(row.get("优先级") or ""),
                "total": parsed["total"] if parsed else -1,
                "disposition": str(row.get("去向") or ""),
            }
            if id_set and entry["id"] not in id_set:
                continue
            if status and not entry["status"].startswith(status):
                continue
            if domain and entry["domain"] != domain:
                continue
            if priority and entry["priority"] != priority:
                continue
            if min_total is not None and entry["total"] < min_total:
                continue
            rows.append(entry)
    rows.sort(key=lambda r: r["total"], reverse=True)
    return rows


def build_query_summary(rows, filters, root, top_n=10):
    """query 摘要信封（F-185）：计数 / 分组 / top-N，明细走 `--full` 或 `--out`。"""
    by_status = {}
    by_priority = {key: 0 for key in ("P0", "P1", "P2", "未知")}
    by_ledger = {key: 0 for key in LEDGER_KEYS}
    for row in rows:
        ledger_key = str(row.get("ledger") or "")
        if ledger_key in by_ledger:
            by_ledger[ledger_key] += 1
        status_key = re.split(r"[（(]", str(row.get("status") or ""))[0].strip() or "未知"
        by_status[status_key] = by_status.get(status_key, 0) + 1
        priority = str(row.get("priority") or "")
        by_priority[priority if priority in ("P0", "P1", "P2") else "未知"] += 1
    summary = {
        "schema": "ledger-query-summary/v1",
        "engine": "ledger.query",
        "as_of": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "root": str(root),
        "count": len(rows),
        "by_ledger": by_ledger,
        "by_status": by_status,
        "by_priority": by_priority,
        "filters": {k: v for k, v in filters.items() if v is not None},
    }
    if top_n:
        ordered = sorted(rows, key=lambda r: int(r.get("total") or -1), reverse=True)[:top_n]
        summary["top"] = [
            {"id": r.get("id"), "ledger": r.get("ledger"), "status": r.get("status"),
             "priority": r.get("priority"), "total": r.get("total")}
            for r in ordered
        ]
    return summary


def _atomic_write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def ledger_stats(root: Path) -> dict:
    """吞吐锚（D-11）：开放数 / 状态分布 / 按月净增（register）/ 在途数 / 派发批次链。"""
    open_count = {key: 0 for key in LEDGER_KEYS}
    status_dist: dict[str, int] = {}
    monthly: dict[str, int] = {}
    dispatch_batches: dict[str, list] = {}
    closed_count = 0
    for key in LEDGER_KEYS:
        replayed = replay_ledger(root, key)
        open_count[key] = len(replayed["open_rows"])
        for row in replayed["open_rows"]:
            status = str(row.get("状态") or "")
            status_dist[status] = status_dist.get(status, 0) + 1
        closed_count += len(replayed["closed_rows"])
    for path, lineno, event in _iter_event_lines(root):
        if event is None:
            continue
        month = str(event.get("ts") or "")[:7]
        if event.get("type") == "register":
            monthly[month] = monthly.get(month, 0) + 1
        if event.get("type") == "dispatch":
            change = str((event.get("payload") or {}).get("change") or "?")
            batch = dispatch_batches.setdefault(change, {"ids": [], "events": 0})
            batch["ids"].append(str(event.get("id")))
            batch["events"] += 1
    texts = [render_ledger(root, key) for key in LEDGER_KEYS]
    in_flight = derive_in_flight(texts)
    return {
        "open": open_count,
        "closed_total": closed_count,
        "status_distribution": status_dist,
        "registers_by_month": dict(sorted(monthly.items())),
        "in_flight_ids": sorted(in_flight["ids"]),
        "in_flight_anomalies": in_flight["anomalies"],
        "dispatch_batches": dispatch_batches,
    }


# ---------------------------------------------------------------------------
# 日序列读面（change derive-loop-ops-metrics D4）：只读派生，默认 stats 键不变。
# 口径：活动日按事件 `ts`；迁移批次（actor=ledger-migrate）单列、不入日序列；
# 开放存量按日净变反推（register − close − reject；retype 源册 −1 / 目标册 +1）；
# lead time 只配对「register 非迁移批次 + close 有效关闭日」。
# ---------------------------------------------------------------------------

MIGRATION_ACTOR = "ledger-migrate"
TIMESERIES_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIMESERIES_TYPES = ("register", "grade", "dispatch", "close", "reject", "retype")
CLOSE_DATE_KEYS = ("关闭日", "日期")


def _parse_day_arg(value, name: str) -> str | None:
    """校验 YYYY-MM-DD 入参（None / 空串透传）；非法抛 ValueError（CLI 转 rc=2）。"""
    if value is None or str(value).strip() == "":
        return None
    text = str(value).strip()
    if not TIMESERIES_DATE_RE.match(text):
        raise ValueError(f"{name} 须为 YYYY-MM-DD：{value}")
    try:
        date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"{name} 非法日期：{value}（{exc}）")
    return text


def _event_day(event: dict) -> str | None:
    """事件 ts -> 日期（YYYY-MM-DD）；ts 非 ISO 形态返回 None（不臆断）。"""
    match = EVENT_TS_RE.match(str((event or {}).get("ts") or ""))
    return match.group(0)[:10] if match else None


def _day_add(day: str, amount: int) -> str:
    return (date.fromisoformat(day) + timedelta(days=amount)).isoformat()


def _percentile(values: list, ratio: float):
    """最近秩百分位（可复核、不插值）；空集返回 None。"""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(ratio * len(ordered)))
    return ordered[min(rank - 1, len(ordered) - 1)]


def _median(values: list):
    if not values:
        return None
    result = statistics.median(values)
    return int(result) if float(result).is_integer() else result


def _ledger_net(event: dict, ledger_key: str) -> int:
    """单事件对某册开放存量的净变（retype 按源册 −1 / 目标册 +1 同日生效）。"""
    etype = event.get("type")
    if etype == "register":
        return 1 if event.get("ledger") == ledger_key else 0
    if etype in ("close", "reject"):
        return -1 if event.get("ledger") == ledger_key else 0
    if etype == "retype":
        target = str((event.get("payload") or {}).get("to_ledger") or "")
        return (-1 if event.get("ledger") == ledger_key else 0) + (
            1 if target == ledger_key else 0
        )
    return 0


def _close_day(payload: dict) -> tuple[str | None, str | None]:
    """close / reject 的关闭日：payload `关闭日` 优先，`日期` 回退。

    返回 (日期, 原因)：缺键 -> (None, "close-date-fallback")；形态非法 ->
    (None, "invalid-close-date")；合法 -> (日期, None)。
    """
    for key in CLOSE_DATE_KEYS:
        raw = payload.get(key)
        if raw in (None, ""):
            continue
        text = str(raw).strip()[:10]
        if TIMESERIES_DATE_RE.match(text):
            try:
                date.fromisoformat(text)
            except ValueError:
                return None, "invalid-close-date"
            return text, None
        return None, "invalid-close-date"
    return None, "close-date-fallback"


def ledger_timeseries(root: Path, since: str | None = None, until: str | None = None) -> dict:
    """台账日序列读面（D-46，只读）：日计数 / 开放存量 / lead time / 覆盖率。

    默认 `stats` 输出键不受影响（本函数单独调用 / 仅 `--daily` 追加 `timeseries`）。
    返回键：`status` / `window` / `daily` / `totals` / `lead_time` / `grade` /
    `migration_batch` / `backlog` / `coverage` / `reasons`。
    """
    root = Path(root)
    since_day = _parse_day_arg(since, "since")
    until_day = _parse_day_arg(until, "until")
    if since_day and until_day and since_day > until_day:
        raise ValueError(f"since 晚于 until：{since_day} .. {until_day}")

    events_dir = root / LEDGER_EVENTS_DIR
    event_files = sorted(events_dir.glob("events-*.jsonl")) if events_dir.is_dir() else []
    reasons: list[str] = []
    bad_lines: list[str] = []
    events: list[dict] = []
    undated = 0
    for path, lineno, event in _iter_event_lines(root):
        if event is None:
            bad_lines.append(f"{path.name}:{lineno}")
            continue
        events.append(event)
        if _event_day(event) is None:
            undated += 1

    window = {"since": since_day, "until": until_day, "series_start": None, "series_end": None}
    if not event_files:
        return {
            "status": "unavailable",
            "window": window,
            "daily": None,
            "totals": None,
            "lead_time": None,
            "grade": None,
            "migration_batch": None,
            "backlog": None,
            "coverage": {"event_files": 0, "events_total": 0, "bad_event_lines": len(bad_lines)},
            "reasons": ["no-event-stream"],
        }

    migration = [event for event in events if event.get("actor") == MIGRATION_ACTOR]
    migration_types: dict[str, int] = {}
    for event in migration:
        key = str(event.get("type") or "")
        migration_types[key] = migration_types.get(key, 0) + 1
    migration_dates = sorted({day for day in (_event_day(e) for e in migration) if day})

    dated = [day for day in (_event_day(event) for event in events) if day]
    if migration_dates:
        start = _day_add(migration_dates[-1], 1)
    else:
        start = min(dated) if dated else None
    if since_day:
        start = max(start, since_day) if start else since_day
    end = until_day or (max(dated) if dated else start)
    if start is None:
        start = end

    daily: list[dict] = []
    days: list[str] = []
    if start and end and start <= end:
        cursor = date.fromisoformat(start)
        stop = date.fromisoformat(end)
        while cursor <= stop:
            days.append(cursor.isoformat())
            cursor += timedelta(days=1)

    daily_counts = {
        day: {etype: 0 for etype in TIMESERIES_TYPES} for day in days
    }
    per_ledger_net_day = {
        key: {day: 0 for day in days} for key in LEDGER_KEYS
    }
    events_in_series = 0
    for event in events:
        if event.get("actor") == MIGRATION_ACTOR:
            continue
        day = _event_day(event)
        if day is None or day not in daily_counts:
            continue
        events_in_series += 1
        etype = str(event.get("type") or "")
        if etype in daily_counts[day]:
            daily_counts[day][etype] += 1
        for key in LEDGER_KEYS:
            per_ledger_net_day[key][day] += _ledger_net(event, key)

    totals = {etype: sum(row[etype] for row in daily_counts.values()) for etype in TIMESERIES_TYPES}
    totals["net"] = totals["register"] - totals["close"] - totals["reject"]

    # 开放存量：以 replay 当前开放数为终点，先扣窗口之后事件的净变，再按日反推。
    dated_events = [
        (day, event) for event in events for day in [_event_day(event)] if day is not None
    ]
    open_current: dict[str, int] = {}
    replay_findings = 0
    for key in LEDGER_KEYS:
        replayed = replay_ledger(root, key)
        open_current[key] = len(replayed["open_rows"])
        replay_findings += len(replayed["findings"])
    stock_end: dict[str, int] = {}
    for key in LEDGER_KEYS:
        value = open_current[key] - sum(
            _ledger_net(event, key) for day, event in dated_events if day > end
        )
        if value < 0:
            value = 0
            reasons.append(f"negative-stock-guard:{key}:window-end")
        stock_end[key] = value
    by_ledger_per_day = {day: {} for day in days}
    running = dict(stock_end)
    for day in reversed(days):
        guarded = False
        for key in LEDGER_KEYS:
            if running[key] < 0:
                running[key] = 0
                guarded = True
        by_ledger_per_day[day] = dict(running)
        if guarded:
            reasons.append(f"negative-stock-guard:{day}")
        for key in LEDGER_KEYS:
            running[key] -= per_ledger_net_day[key][day]

    for day in days:
        counts = daily_counts[day]
        daily.append(
            {
                "date": day,
                **counts,
                "net": counts["register"] - counts["close"] - counts["reject"],
                "open_end": sum(by_ledger_per_day[day].values()),
            }
        )

    registers: dict[str, dict] = {}
    for event in events:
        if event.get("type") == "register":
            registers.setdefault(str(event.get("id") or ""), event)
    closes = [event for event in events if event.get("type") in ("close", "reject")]
    lead_reasons: dict[str, int] = {}
    pairs: list[int] = []

    def _lead_reason(name: str) -> None:
        lead_reasons[name] = lead_reasons.get(name, 0) + 1

    for event in closes:
        item = str(event.get("id") or "")
        register = registers.get(item)
        if register is None:
            _lead_reason("no-register")
            continue
        if register.get("actor") == MIGRATION_ACTOR:
            _lead_reason("register-migration")
            continue
        register_day = _event_day(register)
        if register_day is None:
            _lead_reason("undated-register")
            continue
        close_day, reason = _close_day(event.get("payload") or {})
        if reason:
            _lead_reason(reason)
            continue
        delta = (date.fromisoformat(close_day) - date.fromisoformat(register_day)).days
        if delta < 0:
            _lead_reason("negative-lead-time")
            continue
        pairs.append(delta)

    if bad_lines:
        reasons.extend(f"bad-event-line:{item}" for item in bad_lines)
    if undated:
        reasons.append(f"undated-events:{undated}")
    if not days:
        reasons.append(f"empty-window:{start}..{end}")
    if replay_findings:
        reasons.append(f"replay-findings:{replay_findings}")

    status = "ok"
    if bad_lines or not days or replay_findings or any("negative-stock-guard" in r for r in reasons):
        status = "partial"

    window.update({"series_start": start, "series_end": end})
    return {
        "status": status,
        "window": window,
        "daily": daily,
        "totals": totals,
        "lead_time": {
            "pairs_usable": len(pairs),
            "closes_total": len(closes),
            "unavailable": len(closes) - len(pairs),
            "reasons": dict(sorted(lead_reasons.items())),
            "median_days": _median(pairs),
            "p90_days": _percentile(pairs, 0.9),
            "max_days": max(pairs) if pairs else None,
            "min_days": min(pairs) if pairs else None,
        },
        "grade": {
            "grade_events": sum(1 for event in events if event.get("type") == "grade"),
            "register_with_score": sum(
                1
                for event in events
                if event.get("type") == "register"
                and str((event.get("payload") or {}).get("评分") or "").strip()
            ),
        },
        "migration_batch": {
            "actor": MIGRATION_ACTOR,
            "events": len(migration),
            "register": migration_types.get("register", 0),
            "close": migration_types.get("close", 0),
            "reject": migration_types.get("reject", 0),
            "other": sum(
                count for etype, count in migration_types.items()
                if etype not in ("register", "close", "reject")
            ),
            "dates": migration_dates,
            "excluded_from_daily": True,
        },
        "backlog": {
            "basis": "replay 当前开放数扣窗口后净变，再按日反推（retype 按册）",
            "open_current": open_current,
            "open_total_current": sum(open_current.values()),
            "open_end": stock_end,
            "open_total_end": sum(stock_end.values()),
            "per_day": [
                {"date": day, "open_end": dict(by_ledger_per_day[day])} for day in days
            ],
        },
        "coverage": {
            "event_files": len(event_files),
            "events_total": len(events),
            "bad_event_lines": len(bad_lines),
            "events_in_series": events_in_series,
            "migration_events_excluded": len(migration),
            "series_days": len(days),
            "closes_total": len(closes),
            "lead_time_pairs": len(pairs),
            "replay_findings": replay_findings,
        },
        "reasons": list(dict.fromkeys(reasons)),
    }


def accept(root: Path, candidate: dict) -> dict:
    """受理判定（D-15，assess 非 gate）：四问 -> 受理 / 合并 / 拒绝 / 暂缓 finding。

    四问机械面（design D3）：
      Q1 范围归属——证据指针落在 norms/ 或 docs/ 下 -> 疑入规范 / 文档审计面（暂缓复议）；
      Q2 理念冲突——锚 charter §二，机械不可判 -> 显式「人判字段」透传；
      Q3 证据强度——证据缺或非 `<file>` / `<file>:<lines>` 形态 -> 拒绝（无可指认）；
      Q4 在途同源——事件流同证据开放行 -> 合并（附被合并编号）；关闭行同证据 -> 复发受理（lineage）。

    返回 `{disposition, rationale, checks, lineage, human_fields}`；
    判定是评估不是门禁：调用方（register 预检）消费后自行决定写入。
    """
    evidence = str(candidate.get("evidence") or "").strip()
    title = str(candidate.get("title") or candidate.get("problem") or "").strip()
    checks: dict[str, str] = {}
    lineage: dict | None = None
    if not title:
        return {
            "disposition": "拒绝", "rationale": "缺问题描述",
            "checks": {"q1": "未判", "q2": "人判", "q3": "未判", "q4": "未判"},
            "lineage": None, "human_fields": [],
        }
    if not evidence:
        checks["q3"] = "证据缺失（无可指认）"
        return {
            "disposition": "拒绝",
            "rationale": "Q3 证据强度：无可指认证据 [禁止] 登记",
            "checks": checks, "lineage": None, "human_fields": [],
        }
    m = re.match(r"^([^:：]+?)(?::\d+)?(?:[:：]\d+)?$", evidence)
    pointer_target = (m.group(1) if m else evidence).replace("\\", "/").lower()
    if "/norms/" in pointer_target or "/docs/" in pointer_target or pointer_target.startswith(("norms/", "docs/")):
        checks["q1"] = f"证据指向 {pointer_target.split('/')[0]}/ 面——疑入规范 / 文档审计而非台账"
        return {
            "disposition": "暂缓",
            "rationale": "Q1 范围归属：证据在规范 / 文档面，走 aind-project-audit / aind-project-audit 复议（复议触发点 = 归属裁决）",
            "checks": checks, "lineage": None, "human_fields": ["范围归属裁决"],
        }
    checks["q1"] = "通过（证据在台账受理面）"
    checks["q2"] = "人判字段：理念冲突锚 charter §二（AI 判定透传，机械不裁）"
    checks["q3"] = "通过（指针形态可指认）"
    # Q4 在途同源：重放全册既有 payload 的证据列比对
    open_hit: str | None = None
    closed_hit: dict | None = None
    for key in LEDGER_KEYS:
        replayed = replay_ledger(root, key)
        for row in replayed["open_rows"]:
            if evidence and evidence in str(row.get("证据（短指针）") or ""):
                open_hit = str(row.get("id") or "")
                break
        if open_hit:
            break
        for row in replayed["closed_rows"]:
            if evidence and evidence in " ".join(str(c) for c in row.get("cells", [])):
                closed_hit = {"id": row["id"], "ledger": key}
                break
        if closed_hit:
            break
    if open_hit:
        checks["q4"] = f"在途同源命中（{open_hit}）"
        return {
            "disposition": "合并",
            "rationale": f"Q4 在途同源：证据已在开放行 {open_hit}，合并不新增行",
            "checks": checks, "lineage": None, "human_fields": [],
            "merge_into": open_hit,
        }
    if closed_hit:
        checks["q4"] = f"关闭行同源命中（{closed_hit['id']}）"
        lineage = {"first": closed_hit["id"], "count": 2, "ledger": closed_hit["ledger"]}
        return {
            "disposition": "受理",
            "rationale": f"Q4 复发：同证据已在关闭行 {closed_hit['id']}，复发受理（编号换新、lineage 承接首次编号）",
            "checks": checks, "lineage": lineage, "human_fields": [],
        }
    checks["q4"] = "通过（无同源行）"
    return {
        "disposition": "受理",
        "rationale": "四问机械面通过（Q2 理念冲突留人判字段）",
        "checks": checks, "lineage": None, "human_fields": ["理念冲突人判"],
    }


def _carrier_segment(disposition: str) -> str:
    """取「去向」列里 `承接:` 之后的首段（承接后可能跟散文，按 ；/;/( 截断）。"""
    raw = disposition or ""
    index = raw.find(CARRIER_MARK)
    if index < 0:
        return ""
    raw = raw[index + len(CARRIER_MARK):].strip()
    for separator in ("；", ";", "（", " ("):
        if separator in raw:
            raw = raw.split(separator, 1)[0]
    return raw.strip()


def parse_carrier(disposition: str) -> dict:
    """解析承接记录 -> `{iteration, worktree, branch, legacy, problems}`。

    - `承接: 历史…` 是存量豁免：记 `legacy=True`，不产 problems；
    - 其余 [必须] 三段非空，迭代段不得为占位值（`待建迭代` / `待定` / `-`）。
    """
    info = {"iteration": "", "worktree": "", "branch": "", "legacy": False, "problems": []}
    raw = _carrier_segment(disposition)
    if not raw:
        info["problems"].append("缺承接记录")
        return info
    if raw.startswith(LEGACY_CARRIER_PREFIX):
        info["legacy"] = True
        return info
    parts = raw.split("/", 2)
    if len(parts) != 3:
        info["problems"].append(f"承接非三段（{raw}）")
        return info
    iteration, worktree, branch = (part.strip() for part in parts)
    info.update(iteration=iteration, worktree=worktree, branch=branch)
    if iteration in CARRIER_PLACEHOLDERS:
        info["problems"].append(f"迭代段为占位值（{iteration or '空'}）")
    if not worktree:
        info["problems"].append("worktree 段为空")
    if not branch or not branch.startswith("feature/"):
        info["problems"].append(f"branch 段非法（{branch or '空'}）")
    return info


def _feature_branches(master: Path) -> list[str]:
    """一次采集 `feature/*` 分支全集（[禁止] 逐条承接行各开一次 git 子进程）。"""
    out = _git(master, ["for-each-ref", "--format=%(refname:short)", "refs/heads/feature/"])
    if not out:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def _classify_carrier(master: Path, info: dict, *, branches: list[str] | None = None) -> dict:
    """承接载体四态判定：legacy -> live -> dangling -> stale（change fix-inflight-carrier-closure D1）。

    `live` = 承接 worktree 目录在；`dangling` = 树不在但 `feature/<…>` 分支在（工作未丢，
    [禁止] 双派）；`stale` = 树与分支都不在（载体已回收，可重派）。结构问题（缺 worktree
    段）按 `stale` 处理，由 `parse_carrier` 的 problems 另行报告。
    """
    if info.get("legacy"):
        return {"state": "legacy", "worktree_exists": False, "branch_exists": False}
    worktree = str(info.get("worktree") or "")
    branch = str(info.get("branch") or "") or (f"feature/{worktree}" if worktree else "")
    if not worktree:
        return {"state": "stale", "worktree_exists": False, "branch_exists": False}
    tree = master / ".agents" / "worktrees" / worktree
    tree_exists = tree.is_dir()
    names = branches if branches is not None else _feature_branches(master)
    branch_exists = branch in names
    if tree_exists:
        state = "live"
    elif branch_exists:
        state = "dangling"
    else:
        state = "stale"
    return {"state": state, "worktree_exists": tree_exists, "branch_exists": branch_exists}


def derive_in_flight(ledger_texts: list[str] | None, *, root: Path | None = None) -> dict:
    """从台账派生在途集：扫 `已派发` / `已立项` 行的承接记录。

    返回 `{ids, carriers, anomalies}`。`ids` = **有效在途**（载体四态里的 `live` / `dangling`）；
    `stale` 行不进 `ids`（出口建议见 `stale_in_flight_report`），`legacy` 单列。`root` 给定时
    校验承接载体（worktree 目录 + `feature/*` 分支全集）；[禁止] 静默当在途——`dangling`
    （树缺失、分支在）与 `stale`（载体已回收）都记 anomaly。
    worktree 目录按**主工作树**判定（`.git` common dir 的父目录）——从 feature
    worktree 内运行时，`.agents/` 只在主工作树里。
    """
    ids: set[str] = set()
    carriers: list[dict] = []
    anomalies: list[str] = []
    master = _master_root(Path(root)) if root is not None else None
    events_dir = root / LEDGER_EVENTS_DIR if root is not None else None
    if events_dir is not None and events_dir.is_dir() and any(events_dir.glob("events-*.jsonl")):
        # 事件流在位（迁移后）：在途从事件流重放派生，md 状态列降级为投影显示
        derived = derive_in_flight_from_events(root)
        return derived
    branches = _feature_branches(master) if master is not None else []
    for text in ledger_texts or []:
        for row in parse_open_rows(text):
            if not row["status"].startswith(CARRIER_IN_FLIGHT_PREFIX):
                continue
            info = parse_carrier(row["disposition"])
            for problem in info["problems"]:
                anomalies.append(f"{row['id']}: {problem}")
            if master is None:
                ids.add(row["id"])
                carriers.append(
                    {"id": row["id"], "去向": row["disposition"], **info, "assignment_state": "unknown"}
                )
                continue
            state = _classify_carrier(master, info, branches=branches)
            carriers.append(
                {
                    "id": row["id"],
                    "change": _change_from_status(row["status"]),
                    "status": row["status"],
                    "去向": row["disposition"],
                    **info,
                    "assignment_state": state["state"],
                }
            )
            if state["state"] in ("live", "dangling"):
                ids.add(row["id"])
            if state["state"] == "dangling":
                anomalies.append(f"{row['id']}: 承接的 worktree 缺失、分支仍在（{info['worktree']}）")
            elif state["state"] == "stale":
                anomalies.append(
                    f"{row['id']}: 承接载体已回收（worktree 与分支均不在：{info['worktree'] or '空'}）"
                )
    return {"ids": ids, "carriers": carriers, "anomalies": anomalies}


def derive_in_flight_from_events(root: Path) -> dict:
    """事件源在途派生（D-11 / change ledger-query-dispatch §二）：重放 dispatch / close / 状态变更。

    在途 = 有 dispatch 且未被 close/reject 关闭、且最后已知状态仍属已派发 / 已立项。
    返回与 `derive_in_flight` 同构的 `{ids, carriers, anomalies}`（承接信息从
    dispatch payload 的去向列解析；`ids` 只收载体 `live` / `dangling`，`stale` / `legacy`
    进 `carriers` 交出口分流，[禁止] 静默当在途）。
    """
    master = _master_root(root)
    branches = _feature_branches(master)
    state: dict[str, dict] = {}
    order: list[str] = []
    for path, lineno, event in _iter_event_lines(root):
        if event is None:
            continue
        item = str(event.get("id") or "")
        etype = event.get("type")
        payload = event.get("payload") or {}
        if etype == "register":
            if item not in state:
                order.append(item)
            state[item] = {
                "change": str(payload.get("change") or ""),
                "carrier": str(payload.get("去向") or ""),
                "closed": False,
                "status": str(payload.get("状态") or ""),
            }
        elif item not in state:
            continue
        elif etype == "dispatch":
            state[item]["change"] = str(payload.get("change") or "")
            state[item]["carrier"] = str(payload.get("去向") or state[item]["carrier"])
            state[item]["status"] = str(payload.get("状态") or state[item]["status"])
        elif etype == "retype":
            to_id = str(payload.get("to_id") or "")
            if to_id:
                state[to_id] = dict(state[item])
                order[order.index(item)] = to_id
                del state[item]
            continue
        elif etype in ("close", "reject"):
            state[item]["closed"] = True
            state[item]["status"] = str(payload.get("状态") or state[item]["status"])
        else:
            if "状态" in payload:
                state[item]["status"] = str(payload["状态"])
            if "去向" in payload and payload["去向"]:
                state[item]["carrier"] = str(payload["去向"])
    ids: set[str] = set()
    carriers: list[dict] = []
    anomalies: list[str] = []
    for item in order:
        info = state[item]
        if info["closed"]:
            continue
        # 在途两形态：迁移 register（状态列即已派发/已立项）与 dispatch 事件等价
        if not info["status"].startswith(CARRIER_IN_FLIGHT_PREFIX):
            continue
        carrier_raw = info["carrier"]
        if not carrier_raw:
            # 从状态列的括号名兜底（如 已派发(c1) -> c1），承接仍按缺承接记录
            m = re.match(r"^(?:已派发|已立项)\(([^)]+)\)$", info["status"])
            carrier_raw = f"change={m.group(1)}" if m else ""
        parsed = parse_carrier(carrier_raw) if carrier_raw else {"iteration": "", "worktree": "", "branch": "", "legacy": False, "problems": ["缺承接记录"]}
        classified = _classify_carrier(master, parsed, branches=branches)
        carriers.append(
            {
                "id": item,
                "change": str(info["change"] or "") or _change_from_status(info["status"]),
                "status": info["status"],
                "去向": carrier_raw,
                **parsed,
                "assignment_state": classified["state"],
            }
        )
        anomalies.extend(f"{item}: {p}" for p in parsed["problems"])
        if classified["state"] in ("live", "dangling"):
            ids.add(item)
        if classified["state"] == "dangling":
            anomalies.append(f"{item}: 承接的 worktree 缺失、分支仍在（{parsed['worktree']}）")
        elif classified["state"] == "stale":
            anomalies.append(
                f"{item}: 承接载体已回收（worktree 与分支均不在：{parsed['worktree'] or '空'}）"
            )
    return {"ids": ids, "carriers": carriers, "anomalies": anomalies}


def plan_dispatch(
    rows: list[dict],
    *,
    in_flight: set[str] | None = None,
    stale: dict[str, dict] | None = None,
    priority: dict | None = None,
    pick_n: int | None = None,
) -> dict:
    """派发取数：开放集排序 + 逐条弃选理由（机械，判据归调用方确认）。

    rows: parse_open_rows 输出；in_flight: **有效在途**编号集（载体 `live` / `dangling`）；
    stale: `stale` 在途行的编号 -> 承接记录（承接载体已回收，可重派）。
    priority: {"p0_min", "p1_min"}；pick_n: 推荐批次数（**仅提示，不做截断**）。

    候选 = 可派发状态（`待修` / `待立项`）∪ `stale` 在途行，按总分降序（全量出表，批次条数
    由人挑）；`stale` 候选必带 `assignment_state: "stale"` 与理由、保留原状态，[禁止] 静默混入
    普通候选。rejected 只收两类：暂缓未触发复议点 / 有效在途。`legacy` 行两者都不进（只出现在
    `stale_in_flight_report` 的 legacy 段）。
    """
    priority = priority or BANDS
    pick_n = pick_n or PICK_N
    in_flight = in_flight or set()
    stale = stale or {}
    rejected: list[dict] = []
    candidates: list[dict] = []
    for row in rows:
        if row["id"] in in_flight:
            continue
        if row["status"].startswith(DISPATCHABLE_PREFIX):
            candidates.append({**row, "reason": ""})
        elif row["id"] in stale:
            candidates.append(
                {**row, "assignment_state": "stale", "reason": STALE_CANDIDATE_REASON}
            )
    candidates.sort(key=lambda r: r["total"], reverse=True)
    for row in rows:
        if row["id"] in in_flight:
            rejected.append({**row, "reason": "在途（已被迭代承接，台账待更新）"})
        elif row["status"] == "暂缓":
            rejected.append({**row, "reason": "暂缓未触发复议点"})
    return {"candidates": candidates, "rejected": rejected, "recommended_batch": pick_n}


def _evidence_tokens(text: str) -> list[str]:
    """证据列反引号 token（去 URL / 标点）；形态判据见 ledger-standards §三。"""
    tokens: list[str] = []
    for token in EVIDENCE_TOKEN_RE.findall(text or ""):
        token = token.strip().strip("，。；、")
        if not token or token.startswith(EVIDENCE_URL_PREFIX) or token in ("-", "—"):
            continue
        tokens.append(token)
    return tokens


def _pointer_path(token: str) -> tuple[str | None, int | None, int | None]:
    """token -> (路径, 起始行, 结束行)；非仓根路径锚（命令 / 相对上级 / 项目私有）返回 None。

    证据列路径 [必须] 以仓库根为基址（`ledger-standards.md` §三）；`../X`、`.local/`、
    含空白的命令行都不算路径锚。
    """
    if any(ch.isspace() for ch in token):
        return None, None, None
    if token.startswith(("./", "../", ".local/")):
        return None, None, None
    if re.match(r"^[A-Za-z]:[\\/]", token):
        return token, None, None
    if "/" not in token and "\\" not in token:
        return None, None, None
    match = re.match(r"^(.+?):(\d+)(?:-(\d+))?$", token)
    if match and not match.group(1).startswith(EVIDENCE_URL_PREFIX):
        return match.group(1), int(match.group(2)), int(match.group(3)) if match.group(3) else None
    return token, None, None


def _resolve_pointer(root: Path, token: str) -> bool | None:
    """路径指针可达性；非路径锚返回 None。行号 / 行区间给出时一并校验不越界。"""
    rel, start, end = _pointer_path(token)
    if rel is None:
        return None
    target = Path(rel) if re.match(r"^[A-Za-z]:[\\/]", rel) else Path(root) / rel.replace("\\", "/")
    if not target.exists():
        return False
    if start is not None and target.is_file():
        try:
            text = target.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return False
        line_count = len(text.splitlines())
        if start < 1 or start > line_count:
            return False
        if end is not None and (end < start or end > line_count):
            return False
    return True


def evidence_pointer_ok(text: str) -> bool:
    """证据列是否含至少一个可定位锚（路径或 7-40 位 commit）（D-51）。"""
    for token in _evidence_tokens(text):
        if _pointer_path(token)[0] is not None or EVIDENCE_SHA_RE.match(token):
            return True
    return False


def evidence_anchor_status(text: str, root: Path) -> dict:
    """证据新鲜度四态（D-51）：fresh / partial / broken / unverifiable + 建议。"""
    tokens = _evidence_tokens(text)
    paths = [t for t in tokens if _pointer_path(t)[0] is not None]
    resolved = [t for t in paths if _resolve_pointer(root, t) is True]
    broken = [t for t in paths if _resolve_pointer(root, t) is False]
    has_sha = any(EVIDENCE_SHA_RE.match(t) for t in tokens if _pointer_path(t)[0] is None)
    if paths and not broken:
        state, suggestion = "fresh", "dispatch"
    elif paths and resolved:
        state, suggestion = "partial", "redispatch_after_fix"
    elif paths:
        state, suggestion = "broken", "close_review"
    else:
        state, suggestion = "unverifiable", "manual_review"
    return {
        "state": state,
        "suggestion": suggestion,
        "pointers": len(paths),
        "resolved": len(resolved),
        "broken": broken,
        "has_sha_anchor": has_sha,
    }


def evidence_enforcement_ids(root: Path, ledger_key: str) -> set[str]:
    """注册日 >= EVIDENCE_ENFORCED_SINCE 的行编号集（checker 只对这些行断言形态）。"""
    ids: set[str] = set()
    for _path, _lineno, event in _iter_event_lines(root):
        if not event or event.get("type") != "register":
            continue
        if str(event.get("ledger") or "") != ledger_key:
            continue
        if str(event.get("ts") or "")[:10] >= EVIDENCE_ENFORCED_SINCE:
            ids.add(str(event.get("id") or ""))
    return ids


def evidence_audit(root: Path) -> dict:
    """开放集证据列审计（D-51 盘活面）：逐册统计四态，不写台账。"""
    report: dict[str, dict] = {}
    for key, spec in LEDGER_SPECS.items():
        path = Path(root) / spec["file"]
        if not path.is_file():
            continue
        template = LEDGER_TEMPLATES[key]
        text = path.read_text(encoding="utf-8")
        section = text.split(template["open_title"], 1)[-1]
        section = section.split(template["closed_title"], 1)[0]
        rows = parse_open_rows(section)
        ev_index = EVIDENCE_INDEX_BY_LEDGER[key]
        states = {"fresh": 0, "partial": 0, "broken": 0, "unverifiable": 0}
        detail: list[dict] = []
        for row in rows:
            cells = row["cells"]
            evidence = cells[ev_index] if len(cells) > ev_index else ""
            status = evidence_anchor_status(evidence, Path(root))
            states[status["state"]] += 1
            detail.append({"id": row["id"], **status})
        report[key] = {"rows": len(rows), "states": states, "detail": detail}
    return {"schema": "ledger-evidence-audit/v1", "root": str(root), "ledgers": report}


def _closed_cell(template: dict, payload: dict, cell: str, etype: str) -> str:
    """close / reject payload 键名归一（F-189）：各册 closed_header 与标准通用键双向兼容。"""
    value = str(payload.get(cell) or "").strip()
    if value:
        return value
    if cell.startswith("关闭依据"):
        return str(payload.get("关闭依据") or payload.get("依据") or "").strip()
    if cell.startswith("依据（"):
        return str(payload.get("依据") or payload.get("关闭依据") or "").strip()
    if cell == "日期":
        return str(payload.get("日期") or payload.get("关闭日") or "").strip()
    if cell == "结果":
        return str(payload.get("结果") or ("已拒绝" if etype == "reject" else "")).strip()
    return ""


def _closed_evidence_index(template: dict) -> int | None:
    """closed_header 中依据列（「关闭依据」/「依据（」前缀）的位置；无 -> None。"""
    for index, cell in enumerate(template["closed_header"]):
        if cell.startswith("关闭依据") or cell.startswith("依据（"):
            return index
    return None


def _rewrite_reference_ids(value: str, aliases: dict[str, str]) -> str:
    """结构化引用列（M 子项 / T 关联）的 retype 改写（F-190）：只换编号 token。"""

    def repl(match: re.Match) -> str:
        return aliases.get(match.group(1), match.group(1))

    return re.sub(r"(?<![A-Za-z0-9-])([FMDT]-\d{2,})(?![A-Za-z0-9-])", repl, value)


def _change_from_status(status: str) -> str:
    """从状态列括号名取 change（迁移事件 payload 无 `change` 键时的回退）。"""
    match = re.match(r"^(?:已派发|已立项)\(([^)]+)\)$", status or "")
    return match.group(1) if match else ""


def _change_from_disposition(disposition: str) -> str:
    """从 legacy 承接的「原去向」文本取 change（存量迁移形态的回退）。"""
    match = re.search(r"原去向[：:]\s*`?([A-Za-z0-9][A-Za-z0-9._-]*)`?", disposition or "")
    return match.group(1) if match else ""


def _archived_change_path(root: Path, change: str) -> str:
    """归档区按目录名后缀 `-<change>` 匹配（[禁止] 只按日期前缀判）。"""
    if not change:
        return ""
    archive = Path(root) / "openspec" / "changes" / "archive"
    if not archive.is_dir():
        return ""
    for entry in sorted(archive.iterdir()):
        if entry.is_dir() and entry.name.endswith("-" + change):
            return str(entry)
    return ""


def stale_in_flight_report(root: Path, carriers: list[dict]) -> dict:
    """`stale` / `legacy` 在途行的出口分流（只出 `recommendation`，[禁止] 写台账）。

    承接 change 已归档 -> `close`（依据 = 归档目录 + merge）；未归档 -> `redispatch`
    （`dispatch` 事件本身覆盖状态与去向，无需中间重置态）。`legacy` 行按同一证据分流，
    并回带原去向文本供人复核。
    """
    stale: list[dict] = []
    legacy: list[dict] = []
    for carrier in carriers:
        item = str(carrier.get("id") or "")
        change = str(carrier.get("change") or "")
        state = str(carrier.get("assignment_state") or "")
        if state not in ("stale", "legacy"):
            continue
        if not change:
            # 迁移前存量：change 只在状态括号或「原去向」文本里（[禁止] 编造）
            change = _change_from_status(str(carrier.get("status") or "")) or _change_from_disposition(
                str(carrier.get("去向") or "")
            )
        archive_path = _archived_change_path(root, change)
        row = {
            "id": item,
            "change": change,
            "archived": bool(archive_path),
            "recommendation": "close" if archive_path else "redispatch",
            "archive_path": archive_path,
        }
        if state == "legacy":
            row["去向"] = str(carrier.get("去向") or "")
            legacy.append(row)
        else:
            stale.append(row)
    return {"stale": stale, "legacy": legacy}


# ---------------------------------------------------------------------------
# 并行判据（change add-dispatch-parallel-criteria，design D1-D6）：声明式触碰路径集
# + 冲突提示 + 留痕。排除面 = dev-notes/（台账单写者 master 侧提交）与
# openspec/changes/（工作台自身）；dev-notes/feature/（迭代产物随分支）保留。
# ---------------------------------------------------------------------------

PATH_INLINE_RE = re.compile(r"`([^`\n]+)`")
PATH_SHAPE_RE = re.compile(r"^[A-Za-z0-9_./\\-]+$")
PATH_EXT_RE = re.compile(r"\.(py|md|sh|yaml|yml|json|mjs|ps1|test\.[a-z]+)$")
PATH_EXCLUDE_PREFIXES = ("dev-notes/", "openspec/changes/")
PATH_EXCLUDE_ALLOW = ("dev-notes/feature/",)


def path_excluded(path: str) -> bool:
    """路径是否落在并行判定排除面（台账 / 工作台自身；迭代目录保留）。"""
    norm = str(path).strip().replace("\\", "/").lstrip("./")
    if any(norm.startswith(prefix) for prefix in PATH_EXCLUDE_ALLOW):
        return False
    return any(norm.startswith(prefix) for prefix in PATH_EXCLUDE_PREFIXES)


def extract_paths(text: str, *, file_like_only: bool = False) -> list[str]:
    """从台账行文本抽取反引号路径（截断 :行号、去重、去排除面）。

    `file_like_only=True` 时只保留文件形态（含扩展名）或显式目录（尾 `/`）——
    用于「派生」面：台账证据列里的裸目录（如 `norms/`）与任何文件都必然前缀相同，
    计入冲突只会制造噪音。
    """
    out: list[str] = []
    for token in PATH_INLINE_RE.findall(text or ""):
        cand = token.strip()
        if not cand or cand.startswith(("http://", "https://")):
            continue
        cand = re.sub(r"[:\uff1a]\d+(-\d+)?$", "", cand).strip()
        if not PATH_SHAPE_RE.match(cand):
            continue
        if "/" not in cand:
            continue
        if file_like_only and not PATH_EXT_RE.search(cand):
            continue
        cand = cand.replace("\\", "/").lstrip("./")
        if cand.endswith("/"):
            cand = cand.rstrip("/")
        if path_excluded(cand):
            continue
        if cand not in out:
            out.append(cand)
    return out


def touch_paths(change_dir: Path) -> list[str] | None:
    """解析 change `proposal.md` 的「触碰路径」小节 fenced 块；缺小节返回 None。"""
    proposal = Path(change_dir) / "proposal.md"
    if not proposal.is_file():
        return None
    text = proposal.read_text(encoding="utf-8")
    match = re.search(r"^#{2,}\s*触碰路径\s*$", text, flags=re.M)
    if not match:
        return None
    index = match.end()
    tail = text[index:]
    fence = re.search(r"```[^\n]*\n(.*?)```", tail, flags=re.S)
    body = fence.group(1) if fence else tail.split("\n\n", 1)[0]
    paths: list[str] = []
    for line in body.splitlines():
        cand = line.strip().lstrip("-").strip()
        if not cand or cand.startswith(("#", "//")):
            continue
        cand = cand.replace("\\", "/").lstrip("./")
        if cand and cand not in paths:
            paths.append(cand)
    return paths


def _path_conflict(left: str, right: str) -> bool:
    """相等或一方为另一方前缀（目录前缀视为冲突）。"""
    a, b = left.rstrip("/"), right.rstrip("/")
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def parallel_snapshot(
    root: Path, rows: list[dict], carriers: list[dict], lookup_rows: list[dict] | None = None
) -> dict:
    """并行判据快照：在途批次路径集 × 候选路径集 -> conflicts / suggestion（design D4）。

    `lookup_rows` 给在途批次的台账行（缺省同 `rows`）——候选集只收可派发行，
    批次路径仍需从已派发行的证据列派生。
    """
    change_of: dict[str, str] = {}
    payload_paths: dict[str, list[str]] = {}
    for _, _, event in _iter_event_lines(root):
        if event is None or event.get("type") != "dispatch":
            continue
        payload = event.get("payload") or {}
        item = str(event.get("id") or "")
        if payload.get("change"):
            change_of[item] = str(payload["change"])
        raw = str(payload.get("触碰路径集") or "")
        if raw:
            payload_paths[item] = [p.strip() for p in raw.split(",") if p.strip()]

    batches: dict[str, dict] = {}
    master = _master_root(root)
    for carrier in carriers:
        item = str(carrier.get("id") or "")
        feat_dir = str(carrier.get("worktree") or carrier.get("iteration") or "?")
        state = str(carrier.get("assignment_state") or "")
        if carrier.get("legacy") or state == "legacy":
            continue  # 存量「承接: 历史…」不是活批次
        if state == "stale":
            continue  # 载体已回收——无工作可冲突（出口建议见 stale_in_flight_report）
        if feat_dir in ("", "?", "-"):
            continue
        tree = master / ".agents" / "worktrees" / feat_dir
        tree_missing = not tree.is_dir()
        if tree_missing and state != "dangling":
            continue  # 旧口径兜底：态未知且树不在 -> 不参与并行判定
        batch = batches.setdefault(
            feat_dir,
            {
                "feat_dir": feat_dir,
                "ids": [],
                "changes": [],
                "paths": [],
                "source": "none",
                "tree_missing": tree_missing,
            },
        )
        if item and item not in batch["ids"]:
            batch["ids"].append(item)

    row_by_id = {str(row.get("id")): row for row in (lookup_rows if lookup_rows is not None else rows)}
    for batch in batches.values():
        for item in batch["ids"]:
            change = change_of.get(item, "")
            if change and change not in batch["changes"]:
                batch["changes"].append(change)
        declared: list[str] = []
        for change in batch["changes"]:
            found = touch_paths(root / "openspec" / "changes" / change)
            if found:
                declared.extend(path for path in found if path not in declared)
        if declared:
            batch["paths"], batch["source"] = declared, "declared"
            continue
        from_payload: list[str] = []
        for item in batch["ids"]:
            for path in payload_paths.get(item, []):
                if path not in from_payload:
                    from_payload.append(path)
        if from_payload:
            batch["paths"], batch["source"] = from_payload, "payload"
            continue
        derived: list[str] = []
        for item in batch["ids"]:
            row = row_by_id.get(item)
            if not row:
                continue
            for path in extract_paths(str(row.get("text") or ""), file_like_only=True):
                if path not in derived:
                    derived.append(path)
        if derived:
            batch["paths"], batch["source"] = derived, "derived"

    candidates: list[dict] = []
    conflicts: list[dict] = []
    for row in rows:
        paths = extract_paths(str(row.get("text") or ""), file_like_only=True)
        candidates.append({"id": row.get("id"), "paths": paths, "source": "derived" if paths else "none"})
        for batch in batches.values():
            shared = [
                [mine, theirs]
                for mine in paths
                for theirs in batch["paths"]
                if _path_conflict(mine, theirs)
            ]
            if shared:
                conflicts.append({
                    "candidate": row.get("id"),
                    "batch": batch["feat_dir"],
                    "shared_paths": sorted({pair[0] for pair in shared}),
                })

    any_empty = any(not batch["paths"] for batch in batches.values()) or any(
        not cand["paths"] for cand in candidates
    )
    batch_conflicts: list[dict] = []
    batch_list = list(batches.values())
    for i, left in enumerate(batch_list):
        for right in batch_list[i + 1:]:
            shared = [
                [a, b]
                for a in left["paths"]
                for b in right["paths"]
                if _path_conflict(a, b)
            ]
            if shared:
                batch_conflicts.append({
                    "left": left["feat_dir"],
                    "right": right["feat_dir"],
                    "shared_paths": sorted({pair[0] for pair in shared}),
                })
    if conflicts or batch_conflicts:
        suggestion = "conflict_hint"
    elif any_empty:
        suggestion = "undeclared"
    else:
        suggestion = "parallel_ok"
    return {
        "in_flight": [{**batch, "ids": list(batch["ids"])} for batch in batches.values()],
        "candidates": candidates,
        "conflicts": conflicts,
        "batch_conflicts": batch_conflicts,
        "suggestion": suggestion,
    }


def _git(root: Path, args: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8"
        )
    except OSError:
        return None
    return proc.stdout if proc.returncode == 0 else None


def _master_root(root: Path) -> Path:
    """把任意 worktree 的根解析到主工作树（`.git` common dir 的父目录）。"""
    common = _git(root, ["rev-parse", "--git-common-dir"])
    if not common or not common.strip():
        return Path(root)
    path = Path(common.strip())
    if not path.is_absolute():
        path = (Path(root) / path).resolve()
    return path.parent if path.name == ".git" else path


def verify_dispatch_targets(
    root: Path,
    feat_dir: str,
    *,
    items: list[str] | None = None,
    require_worktree: bool = False,
    ledger_texts: list[str] | None = None,
) -> dict:
    """dispatch 机械校验（批次口径）：**双入口** + 三名一致 + 条目命中 + 树态。

    位置判定（change ledger-write-chain D4）：master 侧（当前分支 = master）或目标树内
    （当前分支 = `feature/<feat_dir>` 且当前根 = 主树下 `.agents/worktrees/<feat_dir>`）；
    其余位置 -> 红并给出两侧允许位置。
    三名一致 = worktree 目录名 = `feat_dir`、分支 = `feature/<feat_dir>`（幂等键，
    判据 AGENTS-workbench.md §六）。`items` 给定时逐条断言编号形态且能在给定台账文本中命中。
    返回 `{"ok", "findings", "worktree", "branch", "items", "entry"}`。
    """
    findings: list[str] = []
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", feat_dir or ""):
        findings.append(f"feat_dir 非法（须 kebab-case）：{feat_dir}")
    branch = f"feature/{feat_dir}" if not findings else ""
    master = _master_root(Path(root))
    worktree = master / ".agents" / "worktrees" / feat_dir
    current = _git(root, ["branch", "--show-current"])
    toplevel = _git(root, ["rev-parse", "--show-toplevel"])
    current_branch = (current or "").strip()
    root_toplevel = Path(toplevel.strip()).resolve() if toplevel and toplevel.strip() else None
    on_master = current_branch == "master"
    in_tree = bool(branch) and current_branch == branch and root_toplevel == worktree.resolve()
    if current is None:
        findings.append("git 不可用或不在仓库内")
        entry = None
    elif not (on_master or in_tree):
        entry = None
        findings.append(
            f"复核位置非法：只允许 master worktree 或目标树 {worktree}"
            f"（当前分支 {current_branch or 'detached'}，当前目录 {root_toplevel}）"
        )
    else:
        entry = "master" if on_master else "worktree"
    checked_items = list(items or [])
    if checked_items and not ledger_texts:
        findings.append("给了 items 但未给台账文本，无法断言条目命中")
    for item in checked_items:
        if not re.match(r"^[FD]-\d{2,}$", item):
            findings.append(f"条目编号非法：{item}")
            continue
        if ledger_texts and not any(item in text for text in ledger_texts):
            findings.append(f"条目在台账中无命中：{item}")
    if require_worktree:
        if not worktree.is_dir():
            findings.append(f"worktree 不存在：{worktree}")
        listed = (_git(root, ["worktree", "list", "--porcelain"]) or "").replace("\\", "/")
        if worktree.as_posix() not in listed:
            findings.append(f"worktree 未注册：{worktree}")
        # git 原生输出形如 `branch refs/heads/feature/<x>`，必须按全 ref 匹配
        if branch and f"branch refs/heads/{branch}" not in listed:
            findings.append(f"分支未绑定该 worktree：{branch}")
    return {
        "ok": not findings,
        "findings": findings,
        "worktree": str(worktree),
        "branch": branch,
        "items": checked_items,
        "entry": entry,
    }


def precommit(root: Path) -> dict:
    """落库前置校验：封装两个 checker，返回 ok / findings（红树 [禁止] 入库）。

    checker 以仓库根相对路径调用（checkers 自带缺省寻址 dev-notes/<台账>）。
    """
    tests = root / "skills" / "_shared" / "tests"
    findings: list[str] = []
    for key in LEDGER_KEYS:
        name = LEDGER_SPECS[key].get("checker")
        if not name:
            continue
        proc = subprocess.run(
            [sys.executable, str(tests / name), str(root)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(root),
        )
        lines = [l for l in (proc.stdout or "").splitlines() if l.startswith("[")]
        if proc.returncode != 0:
            findings.extend([f"[{key}] {l}" for l in (lines or [f"{name} rc={proc.returncode}"])])
    return {"ok": not findings, "findings": findings}


# ---------------------------------------------------------------------------
# 事件面（ledger-event-store）：台账唯一写入口。
#
# 事实 = append-only JSONL 事件流（dev-notes/ledger/events/events-YYYY-MM.jsonl，
# 按事件 ts 的年月分片）；两本 md 投影由 render 产出（见 render_ledgers）。
# 写入三防（design D2-D4）：schema 闭集校验、幂等键 (ts,id,type) 查重、
# check-aind-set 互斥（mtime + 字节哈希，冲突即停交人，[禁止] 自动重试 /
# [禁止] truncate 回滚他人数据——F-68 教训）。
# ---------------------------------------------------------------------------

EVENT_TYPES = {"register", "update", "grade", "close", "dispatch", "reject", "retype"}
EVENT_STAGES = {"pre-dispatch", "dispatch", "in-iteration", "post-merge", "governance"}

# 台账开放行键（与 checker OPEN_HEADER 一致；register 事件 payload 必含，change ledger-write-chain D2）
ISSUE_OPEN_KEYS = ("编号", "领域", "问题", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向")
DEMAND_OPEN_KEYS = ("编号", "需求", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向")
MILESTONE_OPEN_KEYS = ("编号", "里程碑项", "阶段", "子项", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向")
TASK_OPEN_KEYS = ("编号", "任务", "关联", "证据（短指针）", "状态", "去向")
EVENT_CHANGE_KEYS = ("状态", "去向", "评分", "优先级", "关联", "子项", "证据（短指针）")
# 结构化引用列（retype 重放跨册改写面，F-190）：只改这两列，不改自由文本
STRUCTURED_REF_COLUMNS = {"M": ("子项",), "T": ("关联",)}
# 证据列形态约束（D-51）：注册日 >= 该日期的行由 checker 断言；存量行只进审计面
EVIDENCE_ENFORCED_SINCE = "2026-12-10"
EVIDENCE_INDEX_BY_LEDGER = {"F": 3, "D": 2, "M": 4, "T": 3}
EVIDENCE_TOKEN_RE = re.compile(r"`([^`]+)`")
EVIDENCE_SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
EVIDENCE_URL_PREFIX = ("http://", "https://")
EVENT_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
LEDGER_EVENTS_DIR = Path("dev-notes") / "ledger" / "events"

# 册注册表（单一权威，对象模型批 D1）：册键 -> 投影文件 / 编号前缀 /
# 开放行键 / checker。新增册只改此表 + `LEDGER_TEMPLATES` 条目 + 该册 checker，
# 其余消费面（render / replay / query / stats / dispatch-plan / precommit / append 提交）
# 一律按 `LEDGER_KEYS` 遍历，[禁止] 再写散落元组。
LEDGER_SPECS: dict[str, dict] = {
    "F": {
        "file": Path("dev-notes") / "issues.md",
        "prefix": "F",
        "open_keys": ISSUE_OPEN_KEYS,
        "checker": "check_issue_ledger.py",
    },
    "D": {
        "file": Path("dev-notes") / "backlog.md",
        "prefix": "D",
        "open_keys": DEMAND_OPEN_KEYS,
        "checker": "check_demand_backlog.py",
    },
    "M": {
        "file": Path("dev-notes") / "milestones.md",
        "prefix": "M",
        "open_keys": MILESTONE_OPEN_KEYS,
        "checker": "check_milestone_ledger.py",
    },
    "T": {
        "file": Path("dev-notes") / "tasks.md",
        "prefix": "T",
        "open_keys": TASK_OPEN_KEYS,
        "checker": "check_task_ledger.py",
    },
}
LEDGER_KEYS: tuple[str, ...] = tuple(LEDGER_SPECS)
EVENT_LEDGERS = set(LEDGER_SPECS)
EVENT_ID_RE = re.compile("^(%s)-\\d{2,}$" % "|".join(LEDGER_KEYS))
LEDGER_FILES = {key: spec["file"] for key, spec in LEDGER_SPECS.items()}


def _ledger_key_for_path(path_text: str) -> str | None:
    """路径 -> 册键（按投影文件名匹配；未知返回 None）。"""
    name = Path(str(path_text)).name
    for key, spec in LEDGER_SPECS.items():
        if spec["file"].name == name:
            return key
    return None


def _event_file_for(root: Path, ts: str) -> Path:
    """事件落盘文件：按事件 ts 的年月分片（缺省字段用当前 UTC 月）。"""
    match = EVENT_TS_RE.match(ts or "")
    month = match.group(0)[:7] if match else datetime.now(timezone.utc).strftime("%Y-%m")
    return root / LEDGER_EVENTS_DIR / f"events-{month}.jsonl"


def event_state(path: Path) -> dict:
    """事件文件 CAS 状态 `{size, mtime_ns, sha256}`；不存在 -> `{size: 0, ...}`。"""
    if not path.is_file():
        return {"size": 0, "mtime_ns": 0, "sha256": ""}
    data = path.read_bytes()
    return {
        "size": len(data),
        "mtime_ns": path.stat().st_mtime_ns,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def _iter_event_lines(root: Path):
    """按文件名序产出 (path, 行号, 事件 dict)。坏行产出 (path, 行号, None) 由调用方记因。"""
    events_dir = root / LEDGER_EVENTS_DIR
    if not events_dir.is_dir():
        return
    for path in sorted(events_dir.glob("events-*.jsonl")):
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            try:
                yield path, lineno, json.loads(raw)
            except json.JSONDecodeError:
                yield path, lineno, None


def find_event(root: Path, *, ts: str, item: str, type_: str) -> dict | None:
    """按幂等键 (ts, id, type) 全分片扫描；命中返回 {file, lineno, event}。"""
    for path, lineno, event in _iter_event_lines(root):
        if event is None:
            continue
        if event.get("ts") == ts and event.get("id") == item and event.get("type") == type_:
            return {"file": str(path), "lineno": lineno, "event": event}
    return None


def validate_event(event: dict) -> list[str]:
    """事件 schema 校验（D2 闭集与必填字段）。"""
    findings: list[str] = []
    if not isinstance(event, dict):
        return ["事件必须是 JSON 对象"]
    for key in ("ts", "actor", "type", "ledger", "id"):
        if not str(event.get(key) or "").strip():
            findings.append(f"缺必填字段：{key}")
    if findings:
        return findings
    if not EVENT_TS_RE.match(str(event["ts"])):
        findings.append(f"ts 非 ISO 形态：{event['ts']}")
    if event["type"] not in EVENT_TYPES:
        findings.append(f"type 不在闭集：{event['type']}")
    if event["ledger"] not in EVENT_LEDGERS:
        findings.append(f"ledger 不在闭集：{event['ledger']}")
    if not EVENT_ID_RE.match(str(event["id"])):
        findings.append(f"id 形态非法：{event['id']}")
    if event.get("stage") is not None and event["stage"] not in EVENT_STAGES:
        findings.append(f"stage 不在闭集：{event['stage']}")
    payload = event.get("payload")
    if payload is not None and not isinstance(payload, dict):
        findings.append("payload 必须是对象")
    elif isinstance(payload, dict):
        if "编号" not in payload:
            findings.append("payload 缺必填键：编号")
        if event["type"] == "register" and event["ledger"] in LEDGER_SPECS:
            required = LEDGER_SPECS[event["ledger"]]["open_keys"]
            for key in required:
                if key not in payload:
                    findings.append(f"payload 缺必填键：{key}")
        elif event["type"] in ("close", "reject"):
            # 决策反转可追溯（F-206）：close / reject payload 依据 [必须] 在场（经 _closed_cell 归一），
            # 只在 append 层校验（replay 不调用本函数，存量事件流不受影响）；
            # 「关联台账」键为可选显式关联（design D1-b 2026-12-13 裁决修正：显式键承载），
            # 带键时逐项校验编号形态，键缺席不校验。
            if event["ledger"] in LEDGER_SPECS:
                template = LEDGER_TEMPLATES[event["ledger"]]
                if not any(
                    _closed_cell(template, payload, cell, event["type"])
                    for cell in template["closed_header"]
                    if cell.startswith("关闭依据") or cell.startswith("依据（")
                ):
                    findings.append("close / reject payload 缺依据")
            for token in (t.strip() for t in re.split(r"[,，]", str(payload.get("关联台账") or ""))):
                if token and not EVENT_ID_RE.match(token):
                    findings.append(f"关联台账编号形态非法：{token}")
        elif event["type"] in ("update", "grade", "dispatch"):
            change_keys = (
                EVENT_CHANGE_KEYS + ("依据", "关闭依据")
                if event["type"] == "update"
                else EVENT_CHANGE_KEYS
            )
            if not any(key in payload for key in change_keys):
                findings.append("payload 无变更列（状态 / 去向 / 评分 / 优先级）")
            if event["type"] == "dispatch":
                destination = str(payload.get("去向") or "")
                if _carrier_segment(destination).startswith(LEGACY_CARRIER_PREFIX):
                    findings.append(
                        "dispatch payload 去向 [禁止] 写 `承接: 历史…`"
                        "（legacy 仅对迁移前存量成立，新增会让死链再次静默）"
                    )
        elif event["type"] == "retype":
            # 重定类型（design D4）：编号保留、前缀改；`row` 承载目标册开放行内容
            for key in ("to_id", "to_ledger", "row", "理由"):
                if payload.get(key) in (None, "", {}):
                    findings.append(f"retype payload 缺必填键：{key}")
            to_ledger = str(payload.get("to_ledger") or "")
            if to_ledger and to_ledger not in EVENT_LEDGERS:
                findings.append(f"retype to_ledger 不在闭集：{to_ledger}")
            to_id = str(payload.get("to_id") or "")
            if to_id:
                if not EVENT_ID_RE.match(to_id):
                    findings.append(f"retype to_id 形态非法：{to_id}")
                elif to_ledger and to_id.split("-")[0] != LEDGER_SPECS[to_ledger]["prefix"]:
                    findings.append(f"retype to_id 前缀与 to_ledger 不符：{to_id} / {to_ledger}")
            if event.get("stage") != "pre-dispatch":
                findings.append("retype stage [必须] 为 pre-dispatch")
    lineage = event.get("lineage")
    if lineage is not None:
        if not isinstance(lineage, dict):
            findings.append("lineage 必须是对象")
        elif lineage.get("first") and not EVENT_ID_RE.match(str(lineage["first"])):
            findings.append(f"lineage.first 形态非法：{lineage['first']}")
    return findings


def append_event(root: Path, event: dict, *, expect: dict | None = None) -> dict:
    """追加一条事件：schema 校验 -> 幂等查重 -> CAS 追加 -> 读回复核。

    `expect` 给定时先比对该文件已知状态（mtime+哈希），不符即冲突。
    返回 `{ok, status: appended|duplicate|conflict|invalid, findings, event_file, state}`。
    冲突时 [禁止] 自动回滚：报末行区状态交人核查（交错行可能是并发者数据）。
    """
    findings = validate_event(event)
    if findings:
        return {"ok": False, "status": "invalid", "findings": findings, "event_file": "", "state": None}
    if event.get("type") == "retype":
        payload = event.get("payload") or {}
        to_ledger = str(payload.get("to_ledger") or "")
        to_id = str(payload.get("to_id") or "")
        if to_ledger in LEDGER_KEYS:
            replayed = replay_ledger(root, to_ledger)
            existing = {str(r.get("id")) for r in replayed["open_rows"]} | {
                str(r.get("id")) for r in replayed["closed_rows"]
            }
            if to_id in existing:
                return {
                    "ok": False, "status": "invalid",
                    "findings": [
                        f"retype 目标册 {to_ledger} 已存在 {to_id}（[禁止] 重号；改内容请用 update 事件）"
                    ],
                    "event_file": "", "state": None,
                }
    if event.get("type") == "update":
        # 终态注记通道（F-206）：update 的合法性取决于目标行状态（replay 目标册一次）。
        payload = event.get("payload") or {}
        note_keys = [key for key in ("依据", "关闭依据") if key in payload]
        item = str(event["id"])
        replayed = replay_ledger(root, str(event["ledger"]))
        open_ids = {str(r.get("id")) for r in replayed["open_rows"]}
        closed_ids = {str(r.get("id")) for r in replayed["closed_rows"]}
        if item in open_ids and note_keys:
            return {
                "ok": False, "status": "invalid",
                "findings": [
                    f"update 注记键（依据 / 关闭依据）[禁止] 作用于开放行 {item}"
                    "（开放行改内容走状态 / 去向等变更列，注记键会被 replay 静默忽略）"
                ],
                "event_file": "", "state": None,
            }
        if item in closed_ids:
            extra = [key for key in payload if key not in ("编号", "依据", "关闭依据")]
            if extra:
                return {
                    "ok": False, "status": "invalid",
                    "findings": [
                        f"update 作用于已关闭行 {item}：变更键 [必须] ⊆ {{依据, 关闭依据}}，"
                        f"越键：{'、'.join(extra)}"
                    ],
                    "event_file": "", "state": None,
                }
        # 行不存在（不在开放也不在已关闭）-> 维持现行为（replay 记「未登记即 update」）
    duplicate = find_event(root, ts=str(event["ts"]), item=str(event["id"]), type_=str(event["type"]))
    if duplicate is not None:
        return {
            "ok": True, "status": "duplicate",
            "findings": [f"幂等命中：{duplicate['file']}:{duplicate['lineno']} 已含同键事件"],
            "event_file": duplicate["file"], "state": None,
        }
    path = _event_file_for(root, str(event["ts"]))
    old = event_state(path)
    if expect is not None and old != expect:
        return {
            "ok": False, "status": "conflict",
            "findings": [f"check-aind-set 失配：文件已被并发修改（expect size={expect.get('size')}，现 size={old['size']}）"],
            "event_file": str(path), "state": old,
        }
    line = (json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "ab") as handle:
        handle.write(line)
        handle.flush()
        os.fsync(handle.fileno())
    new = event_state(path)
    tail = path.read_bytes()[new["size"] - len(line):] if new["size"] >= len(line) else b""
    if new["size"] != old["size"] + len(line) or tail != line:
        return {
            "ok": False, "status": "conflict",
            "findings": [
                f"追加后复核失配：size {old['size']}->{new['size']}（期望 +{len(line)}），"
                "末行区非本次事件——并发交错，[禁止] 自动处理，人工核查事件文件末行",
            ],
            "event_file": str(path), "state": new,
        }
    return {"ok": True, "status": "appended", "findings": [], "event_file": str(path), "state": new}


def _remove_event_line(path: Path, line: bytes) -> str | None:
    """从事件文件移除本次追加的行（提交失败回退，design D4）。

    精确字节定位删除，不动他人行；返回 None 表示成功，否则返回人工核查原因。
    """
    data = path.read_bytes()
    index = data.rfind(line)
    if index < 0:
        return "本次事件行不在文件中（可能被并发交错），未回退，人工核查事件文件"
    cleaned = data[:index] + data[index + len(line):]
    tmp = path.with_suffix(".jsonl.rollback")
    tmp.write_bytes(cleaned)
    os.replace(tmp, path)
    return None


def _upstream_ref(root: Path) -> str:
    """当前分支的 upstream（缺省空串）。"""
    return (
        _git(root, ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"]) or ""
    ).strip()


def _push_reason(proc: subprocess.CompletedProcess) -> str:
    """取 git 失败输出的最后一条非空行（供报告写明 deferred 原因）。"""
    lines = [line.strip() for line in (proc.stderr or proc.stdout or "").splitlines() if line.strip()]
    return (lines[-1] if lines else "")[:300]


def _push_ledger(root: Path, *, disabled: bool = False) -> dict:
    """写动作的推送面（change wire-ledger-push-after-append D1-D5）。

    返回 `{attempted, ok, status, reason, ahead_before, pushed_commits}`；`status` 闭集 =
    `pushed` / `deferred` / `skipped_nothing_to_push` / `skipped_no_upstream` / `skipped_by_request`。
    失败 [禁止] `--force`：非 fast-forward 记 `deferred`（可见性降级），不阻断写动作、不回退事件行
    —— 提交与投影一致即台账事实成立，回退反而丢有效写动作。每次写动作都尝试一次 push，早先
    `deferred` 的提交被同一条命令顺带推出（无需补推队列）。
    """
    result = {
        "attempted": False,
        "ok": False,
        "status": "skipped",
        "reason": "",
        "ahead_before": 0,
        "pushed_commits": 0,
    }
    if disabled:
        result.update(status="skipped_by_request", reason="--no-push / AINDOPS_LEDGER_NO_PUSH")
        return result
    upstream = _upstream_ref(root)
    if not upstream:
        result.update(status="skipped_no_upstream", reason="当前分支无 upstream")
        return result
    ahead_text = (_git(root, ["rev-list", "--count", f"{upstream}..HEAD"]) or "").strip()
    try:
        ahead = int(ahead_text or 0)
    except ValueError:
        ahead = 0
    result["ahead_before"] = ahead
    if ahead <= 0:
        result.update(status="skipped_nothing_to_push")
        return result
    proc = subprocess.run(
        ["git", "-C", str(root), "push"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    result["attempted"] = True
    if proc.returncode == 0:
        result.update(ok=True, status="pushed", pushed_commits=ahead)
        return result
    result.update(status="deferred", reason=_push_reason(proc) or f"git push rc={proc.returncode}")
    return result


def commit_event(
    root: Path, event: dict, append_result: dict, *, disable_push: bool = False
) -> dict:
    """追加成功后的单提交（design D4）：**先重渲染投影**，再把事件文件 + 各册投影一次 add + commit，最后尝试推送。

    committer = ledger CLI（消息 `docs(ledger): <type> <id>[ -> <change>]`）；
    渲染失败或提交失败 -> 移除本次事件行回退并报错（事件面、投影面与 git 面
    不产生半提交态，change ledger-write-chain D1）。推送失败属可见性降级：不回退，
    结果带 `push` 段（`deferred` / `skipped_*`），见 `_push_ledger`。
    """
    findings: list[str] = []
    event_file = Path(append_result["event_file"])
    rendered = render_to_files(root)
    if not rendered["ok"]:
        findings.extend(f"投影渲染失败：{item}" for item in rendered["findings"])
        rollback = _remove_event_line(event_file, _event_line_bytes(event))
        if rollback:
            findings.append(f"回退未完成：{rollback}")
        return {"ok": False, "findings": findings, "commit": None, "rolled_back": rollback is None}
    targets = [event_file] + [root / LEDGER_FILES[key] for key in LEDGER_KEYS]
    add_specs = [str(target.relative_to(root)) for target in targets if target.is_file()]
    add = subprocess.run(
        ["git", "-C", str(root), "add", *add_specs],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if add.returncode != 0:
        rollback = _remove_event_line(event_file, _event_line_bytes(event))
        findings.append(f"git add 失败（rc={add.returncode}）：{(add.stderr or '').strip()}")
        if rollback:
            findings.append(f"回退未完成：{rollback}")
        return {"ok": False, "findings": findings, "commit": None, "rolled_back": rollback is None}
    change = (event.get("payload") or {}).get("change")
    message = f"docs(ledger): {event['type']} {event['id']}" + (f" -> {change}" if change else "")
    commit = subprocess.run(
        ["git", "-C", str(root), "commit", "-m", message],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if commit.returncode != 0:
        rollback = _remove_event_line(event_file, _event_line_bytes(event))
        findings.append(f"git commit 失败（rc={commit.returncode}）：{(commit.stderr or '').strip()}")
        if rollback:
            findings.append(f"回退完成：事件行已移除，工作区回到追加前")
        else:
            findings.append(f"回退未完成：{rollback}")
        return {"ok": False, "findings": findings, "commit": None, "rolled_back": rollback is None}
    push = _push_ledger(root, disabled=disable_push)
    if push["status"] == "deferred":
        findings = [f"远端待补推（{push['reason']}）：本地提交已落库，下一写动作顺带补推"]
        return {"ok": True, "findings": findings, "commit": message, "rolled_back": False, "push": push}
    return {"ok": True, "findings": [], "commit": message, "rolled_back": False, "push": push}


def _event_line_bytes(event: dict) -> bytes:
    return (json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


# ---------------------------------------------------------------------------
# render（D5/D6）：事件流全量重放 -> 两本 md 只读投影。单一实现，checker 内嵌复用。
# 投影固定 UTF-8 无 BOM、LF；单元格内竖线转义为 `\|`。
# ---------------------------------------------------------------------------

LEDGER_TEMPLATES = {
    "F": {
        "open_header": ["编号", "领域", "问题", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向"],
        "closed_header": ["编号", "一句话", "关闭依据（change / commit）", "关闭日"],
        "closed_result_field": None,
        "doc_title": "# 问题台账",
        "open_title": "## 开放问题",
        "closed_title": "## 已关闭（索引）",
        # 文档头契约导语（定版于存量迁移 2026-11-20；变更走 change 改本常量）
        # `doc_header` [禁止] 写 skill 名：改名会让四册投影必须随代码同笔重渲染，
        # 经 feature 分支承载即被判「台账写产物经 feature 分支承载」冲突
        # （change deembed-ledger-doc-header-names；改角色泛称即可，如「收口 skill」）。
        "doc_header": """- 定位：对内、常驻、活的缺陷 / 债务台账；**不参与准出 / 准入门禁**；`docs/charter.md` 只留立项定位与指针。
- **单写者**：feature 侧（收口 skill）在验证报告写「实施发现 + 去向 / 待登记清单」，不改本文件；master 侧（准入 / 看护 / 废弃 skill）统一登记、派发、关闭。
- 状态闭集：`待修` / `已派发(<change>)` / `暂缓` / `已拒绝(<change 或 理由>)` / `已关闭(<change 或 commit>)`；`暂缓` 必须写可判定的复议触发点；`已拒绝` 行入「已关闭（索引）」段（result 列语义见索引表头）。
- 领域闭集：`入口` / `skill` / `规范` / `环境` / `回收`；优先级闭集：`P0` / `P1` / `P2`。
- 定级：按 `norms/flow/AGENTS-priority.md`（v0.2）的五维打分（总分 + 标签记入「评分」列，判据 §七）；档位只是分带，排批次按总分降序取前 N。依据锚点：既有开放行转录 declare-priority-rules §D9 校准锚；F-33..F-36 首评逐维依据见 `openspec/changes/wire-priority-contract-consumers/design.md` 校准补遗。
- 编号 `F-xx` 稳定、不复用、不重排；登记前先受理预检查重（`ledger.py accept`，判据 ledger-standards §2.1）；复发行去向列带「复发<count>（首次 <first>）」前缀（D2 取数锚 = lineage.count）。
- 关闭：移入「已关闭（索引）」一行，完整证据与决策留在关闭它的 change / 报告。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。""",
    },
    "D": {
        "open_header": ["编号", "需求", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向"],
        "closed_header": ["编号", "结果", "一句话", "依据（change / 理由）", "日期"],
        "closed_result_field": "结果",
        "doc_title": "# 需求台账",
        "open_title": "## 开放需求",
        "closed_title": "## 已交付 / 已拒绝（索引）",
        "doc_header": """- 定位：对内、常驻、活的**需求池 + 全生命周期履历**台账；**不参与准出 / 准入门禁**；立项材料 `docs/charter.md` 只留项目定位与双指针（需求 / 问题均不入 charter）。
- **登记判据**：本册收「既有增改」——既有承载形态上的增量扩展（加方向 / 加功能 / 加守卫），一批 change 立项时可一次全部定义；四册判型问序（T→F→M→D）与硬判据、边界先例见 `ledger-standards.md` §二（单源）。是否需要修改立项材料是需求与任务的分界。
- **单写者**：[禁止] 在 feature worktree 修改本文件；feature / 会话侧先记「实施发现 + 待登记清单」，master 侧（人驱动或收口 skill 顺手）统一登记、派发、关闭。
- 状态闭集：`待立项` / `已立项(<change>)` / `暂缓`；`暂缓` [必须] 写可判定的复议触发点。终态移入「已交付 / 已拒绝（索引）」段：`已交付(<change>)` / `已拒绝`（[必须] 含理由）。
- 编号 `D-xx` 稳定、不复用、不重排；登记前先查重（同方向合并）。与 `R-x`（迭代内细化，每迭代重起）、`F-xx`（问题台账）三套编号各管一层。
- 定级：按 `norms/flow/AGENTS-priority.md` §七 台账需求行记法——开放表「评分」列写原子记法 `总分 [D1,D2,D3,D4,D5]`（checker 断言），「证据（短指针）」列只放证据指针与一句话理由；档位语义：台账需求 P0 = 下次立项优先。校准锚 = `openspec/changes/archive/2026-11-12-declare-priority-rules/design.md` §D9 需求样例。
- 首批 `D-01..D-05` 取数自立项材料 §六「半建 / 未建」清单（2026-11-12 迁出登记）。
- 关闭：移入「已交付 / 已拒绝（索引）」一行，完整证据与决策留在关闭它的 change / 报告。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。""",
    },
    "M": {
        "open_header": ["编号", "里程碑项", "阶段", "子项", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向"],
        "closed_header": ["编号", "结果", "一句话", "依据（change / 理由）", "日期"],
        "closed_result_field": "结果",
        "doc_title": "# 里程碑台账",
        "open_title": "## 开放里程碑项",
        "closed_title": "## 已交付 / 已拒绝（索引）",
        "doc_header": """- 定位：对内、常驻、活的**路线图层级**台账——承载跨迭代、分阶段、需多次派发的目标（里程碑）；**不参与准出 / 准入门禁**。
- **台账分工**：本册收「建新换形」——从无到有（charter 环级能力 / 全新子系统，现状无承载形态）或承载形态转换（交付后出现新的长生命周期运行对象）；四册判型问序（T→F→M→D）与硬判据、边界先例见 `ledger-standards.md` §二（单源）。
- **单写者**：仅 master 侧台账 skill（register / grade / close / dispatch）直接更新；[禁止] 在 feature worktree 修改本文件。
- 状态闭集：`待立项` / `已立项(<change>)` / `暂缓` / `已交付(<change>)`；`暂缓` [必须] 写可判定的复议触发点；终态移入「已交付 / 已拒绝（索引）」段。
- 编号 `M-xx` 稳定、不复用、不重排；重定类型走 `retype` 事件（编号保留、前缀改）。
- **父子**：「子项」列写逗号分隔的子编号（D / F / T），子册不设「父」列；子项 [必须] 可解析，未登记候选以 `待登记:` 前缀书写。
- **阶段**：「阶段」列写当前阶段名（如 `Phase 1`）；派发对象是**一个阶段**的 change，去向列仍写三段承接。
- 定级：沿用 `norms/flow/AGENTS-priority.md` §七 原子记法 `总分 [D1,D2,D3,D4,D5]`；档位语义 = 下次立项优先。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。""",
    },
    "T": {
        "open_header": ["编号", "任务", "关联", "证据（短指针）", "状态", "去向"],
        "closed_header": ["编号", "结果", "一句话", "依据（change / 理由）", "日期"],
        "closed_result_field": "结果",
        "doc_title": "# 任务台账",
        "open_title": "## 开放任务",
        "closed_title": "## 已完成 / 已转出（索引）",
        "doc_header": """- 定位：对内、常驻、活的**探讨 / 待办**台账——承载学习任务、探索产出、尚未到立项时机的构思；**不参与定级与派发**，不进准出 / 准入门禁。
- **判型**：本册收「还没到要交付」——学习 / 探索产出、方案未定 / 依赖未成立的构思；四册判型问序（T→F→M→D）与硬判据、边界先例见 `ledger-standards.md` §二（单源）。
- **单写者**：仅 master 侧台账 skill（register / close）直接更新；[禁止] 在 feature worktree 修改本文件。
- 状态闭集：开放表只 `待办` / `进行中`；终态移入「已完成 / 已转出（索引）」段——`已转(<change 或 M/D/F 编号>)` / `已完成(<依据>)` / `已拒绝(<理由>)`，依据非空。
- 编号 `T-xx` 稳定、不复用、不重排；重定类型走 `retype` 事件（编号保留、前缀改）。
- **关联**列可空；非空时写 M / D / F / T 编号（逗号分隔），[必须] 可解析；未登记候选以 `待登记:` 前缀书写。
- 本册**无评分列**：T 不参与定级（定级能力不适用），也不进 `dispatch-plan` 候选；排序 [推荐] 按登记时间倒序。
- 本文件为只读投影：由 `ledger.py render` 从 `dev-notes/ledger/events/` 事件流生成，事实修改走 `ledger.py append`（[禁止] 直接编辑本文件——checker 以投影对拍守卫）。""",
    },
}


def _header_lines(ledger_key: str) -> str:
    """文档头：标题 + 契约导语常量（render 不生成内容行之外的散文）。"""
    template = LEDGER_TEMPLATES[ledger_key]
    return template["doc_title"] + "\n\n" + template["doc_header"] + "\n"


def _footer_lines(root: Path) -> str:
    """文件尾元数据：日期取事件流最大 ts，版本 = 事件总数（e<N>，投影修订语义）。"""
    all_events = [
        (path, lineno, event)
        for path, lineno, event in _iter_event_lines(root)
        if event is not None
    ]
    total = len(all_events)
    last_date = ""
    for _, _, event in all_events:
        date = str(event.get("ts") or "")[:10]
        if date > last_date:
            last_date = date
    return f"\n**最后更新**：{last_date or '未知'}\n**版本**：e{total}\n"


def _cell(text) -> str:
    """单元格安全化：竖线转义、None 归空。"""
    return str(text if text is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def replay_ledger(root: Path, ledger_key: str) -> dict:
    """事件流重放 -> `{open_rows, closed_rows, findings}`。

    open_rows 按首次 register 顺序；closed_rows 按关闭事件顺序。
    坏行（不可解析 JSON）只记 finding，不中断重放（fail-open 于读取面、
    fail-closed 于 checker 对拍——坏行本身使对拍必然失配而红）。
    """
    template = LEDGER_TEMPLATES[ledger_key]
    open_rows: list[dict] = []
    closed_rows: list[dict] = []
    findings: list[str] = []
    seen: dict[str, dict] = {}
    closed_by_id: dict[str, dict] = {}
    retype_aliases: dict[str, str] = {}
    for path, lineno, event in _iter_event_lines(root):
        if event is None:
            findings.append(f"{path.name}:{lineno}: 事件行不可解析（非 JSON）")
            continue
        item = str(event.get("id") or "")
        etype = event.get("type")
        payload = event.get("payload") or {}
        if etype == "retype":
            # 重定类型（design D4）：源册移除、目标册以新编号落行；两册均需处理本事件
            source_ledger = str(event.get("ledger") or "")
            target_ledger = str(payload.get("to_ledger") or "")
            to_id = str(payload.get("to_id") or "")
            if item and to_id and EVENT_ID_RE.match(to_id):
                retype_aliases[item] = to_id
            if ledger_key == source_ledger:
                row = seen.pop(item, None)
                if row is None:
                    findings.append(f"{path.name}:{lineno}: {item} retype 源行不存在（已关闭或未登记）")
                elif row in open_rows:
                    open_rows.remove(row)
            elif ledger_key == target_ledger:
                if not to_id or not EVENT_ID_RE.match(to_id):
                    findings.append(f"{path.name}:{lineno}: retype 目标编号非法（{to_id}）")
                    continue
                if to_id in seen:
                    findings.append(f"{path.name}:{lineno}: {to_id} 目标册已存在同编号，重定被忽略")
                    continue
                row_cells = payload.get("row") or {}
                row = {key: row_cells.get(key, "") for key in template["open_header"]}
                row["编号"] = to_id
                row["id"] = to_id
                seen[to_id] = row
                open_rows.append(row)
            continue
        if event.get("ledger") != ledger_key:
            continue
        if etype == "register":
            if item in seen:
                findings.append(f"{path.name}:{lineno}: {item} 重复 register（幂等键未拦住？）")
                continue
            row = {key: payload.get(key, "") for key in template["open_header"]}
            row["id"] = item
            lineage = payload.get("lineage") or None
            if lineage and isinstance(lineage, dict) and lineage.get("count", 1) > 1:
                # 复发形态（D4 实现注记）：编号列保持纯 ID（checker ID_RE 约束），
                # 复发注记前缀进去向列——首次编号与次数在此可机械读取
                row["去向"] = f"复发{lineage.get('count')}（首次 {lineage.get('first')}）；{row.get('去向', '')}".strip("；")
            seen[item] = row
            open_rows.append(row)
        elif etype in ("close", "reject"):
            row = seen.pop(item, None)
            if row is not None:
                open_rows.remove(row)
            cells = [_closed_cell(template, payload, cell, etype) for cell in template["closed_header"]]
            cells[0] = item
            # 决策反转可追溯（F-206，design D1-b 2026-12-13 裁决修正）：payload 带「关联台账」键
            # （写侧 validate_event 已逐项校验 EVENT_ID_RE）-> 依据列追加显式关联段；无键不动作。
            linked = [t.strip() for t in re.split(r"[,，]", str(payload.get("关联台账") or "")) if t.strip()]
            evidence_index = _closed_evidence_index(template)
            if linked and evidence_index is not None:
                segment = "；关联台账：" + "、".join(linked)
                cells[evidence_index] = (
                    cells[evidence_index] + segment if cells[evidence_index] else segment.lstrip("；")
                )
            # 存量索引行（从未开放即已关闭）合法：不在 seen 也产出 closed 行
            closed_rows.append({"id": item, "cells": cells})
            closed_by_id[item] = closed_rows[-1]
        elif item not in seen:
            if etype == "update" and item in closed_by_id:
                # 终态注记通道（F-206）：update 作用于已关闭行（含存量索引行），
                # 注记键经 _closed_cell 归一覆写依据列；越键在 append 层已拒。
                evidence_index = _closed_evidence_index(template)
                if evidence_index is not None:
                    for key in ("依据", "关闭依据"):
                        if key in payload:
                            value = _closed_cell(
                                template, {key: payload[key]},
                                template["closed_header"][evidence_index], etype,
                            )
                            if value:
                                closed_by_id[item]["cells"][evidence_index] = value
                continue
            findings.append(f"{path.name}:{lineno}: {item} 未登记即 {etype}，事件被忽略")
            continue
        elif etype in ("update", "grade", "dispatch"):
            for key in template["open_header"]:
                if key in payload:
                    seen[item][key] = payload[key]
    ref_cols = STRUCTURED_REF_COLUMNS.get(ledger_key, ())
    if retype_aliases and ref_cols:
        for row in open_rows:
            for col in ref_cols:
                if row.get(col):
                    row[col] = _rewrite_reference_ids(str(row[col]), retype_aliases)
    return {"open_rows": open_rows, "closed_rows": closed_rows, "findings": findings}


def _render_table(header: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(header) + " |",
        "|" + "|".join("---" for _ in header) + "|",
    ]
    lines.extend("| " + " | ".join(_cell(c) for c in row) + " |" for row in rows)
    return "\n".join(lines)


def render_ledger(root: Path, ledger_key: str) -> str:
    """单册投影全文（无 BOM、LF、文件尾单换行）：头 + 开放表 + 索引表 + 元数据尾。"""
    template = LEDGER_TEMPLATES[ledger_key]
    replayed = replay_ledger(root, ledger_key)
    open_rows = [
        [row.get(key, "") for key in template["open_header"]] for row in replayed["open_rows"]
    ]
    closed_rows = [row["cells"] for row in replayed["closed_rows"]]
    parts = [
        _header_lines(ledger_key).rstrip("\n"),
        template["open_title"],
        _render_table(template["open_header"], open_rows),
        "",
        template["closed_title"],
        _render_table(template["closed_header"], closed_rows),
    ]
    body = "\n\n".join(parts)
    footer = _footer_lines(root).rstrip("\n")
    return body + "\n\n" + footer + "\n"


def render_ledgers(root: Path) -> dict:
    """各册投影 + 重放 findings：`{"<册>": text, ..., "findings": [...]}`。

    findings 跨册去重（坏行与 ledger 无关，各册重放各报一次，只保留首报）。
    """
    rendered = {key: render_ledger(root, key) for key in LEDGER_KEYS}
    findings: list[str] = []
    for key in LEDGER_KEYS:
        findings.extend(replay_ledger(root, key)["findings"])
    result: dict = dict(rendered)
    result["findings"] = list(dict.fromkeys(findings))
    return result


def render_to_files(root: Path) -> dict:
    """render 产出写盘（只读投影的唯一生成点），返回各册 findings。"""
    rendered = render_ledgers(root)
    for key in LEDGER_KEYS:
        target = root / LEDGER_FILES[key]
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".md.render")
        tmp.write_bytes(rendered[key].encode("utf-8"))
        os.replace(tmp, target)
    return {"ok": not rendered["findings"], "findings": rendered["findings"]}


# ---------------------------------------------------------------------------
# 存量迁移（md -> 初始事件流，design D7）：一次性；守恒四项对拍不过即整体不落地。
# ---------------------------------------------------------------------------

MIGRATION_TS = "2026-11-20T23:59:00+08:00"


def _parse_score_cell(cell: str) -> dict | None:
    match = re.match(r"^(\d{1,3}) \[(\d),(\d),(\d),(\d),(\d)\]$", cell.strip())
    if not match:
        return None
    return {"total": int(match.group(1)), "labels": [int(x) for x in match.groups()[1:]]}


def migrate_from_files(root: Path, *, actor: str = "ledger-migrate") -> dict:
    """解析两本 md 现状 -> 初始事件列表（register / dispatch-grade 分离前的一体登记）。

    开放行 -> `register` 事件（payload = 全行字段）；已关闭/已交付索引行 -> `close` /
    `reject` 事件（payload = 索引列）。[禁止] 覆盖既有事件流（二次迁移即拒）。
    """
    events_dir = root / LEDGER_EVENTS_DIR
    if events_dir.is_dir() and any(events_dir.glob("events-*.jsonl")):
        return {"ok": False, "findings": ["事件流已存在，[禁止] 二次迁移（清场后重跑）"], "events": []}
    events: list[dict] = []
    findings: list[str] = []
    issue_path = root / LEDGER_FILES["F"]
    if issue_path.is_file():
        for index, cells in enumerate(_parse_issue_rows(issue_path), 1):
            events.extend(_issue_row_to_events(cells, actor=actor, seq=index, findings=findings))
    backlog_path = root / LEDGER_FILES["D"]
    if backlog_path.is_file():
        for index, cells in enumerate(_parse_backlog_rows(backlog_path), 1):
            events.extend(_backlog_row_to_events(cells, actor=actor, seq=index, findings=findings))
    return {"ok": not findings, "findings": findings, "events": events}


def _table_rows(path: Path, open_title: str, closed_title: str) -> tuple[list, list]:
    text = path.read_text(encoding="utf-8")
    open_sec = text.split(open_title, 1)[1].split(closed_title, 1)[0]
    closed_sec = text.split(closed_title, 1)[1]

    def rows(section: str) -> list[list[str]]:
        out: list[list[str]] = []
        for line in section.splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").replace("\\|", "\x00").split("|")]
            cells = [c.replace("\x00", "|") for c in cells]
            if cells and cells[0] == "":
                cells = cells[1:]
            if not cells or cells[0] == "编号" or set(cells[0]) <= {"-", " "}:
                continue
            out.append(cells)
        return out

    return rows(open_sec), rows(closed_sec)


def _issue_row_to_events(cells: list[str], *, actor: str, seq: int, findings: list[str]) -> list[dict]:
    """F 册一行 -> register（开放）或 close（索引）事件。"""
    if len(cells) == 9:
        item, domain, problem, evidence, impact, score, priority, status, disposition = cells
        if _parse_score_cell(score) is None:
            findings.append(f"{item} 评分记法非法：{score}")
        payload = {
            "编号": item, "领域": domain, "问题": problem, "证据（短指针）": evidence,
            "影响": impact, "评分": score, "优先级": priority, "状态": status, "去向": disposition,
        }
        return [{
            "ts": MIGRATION_TS, "actor": actor, "type": "register", "ledger": "F", "id": item,
            "stage": "pre-dispatch", "payload": payload,
        }]
    if len(cells) == 4:
        item, title, basis, date = cells
        return [{
            "ts": MIGRATION_TS, "actor": actor, "type": "close", "ledger": "F", "id": item,
            "stage": "post-merge",
            "payload": {"一句话": title, "关闭依据（change / commit）": basis, "关闭日": date},
        }]
    findings.append(f"F 册行列数 {len(cells)} 非开放(9)/索引(4)：{cells[:1]}")
    return []


def _backlog_row_to_events(cells: list[str], *, actor: str, seq: int, findings: list[str]) -> list[dict]:
    """D 册一行 -> register（开放）或 close/reject（索引，按结果列）事件。"""
    if len(cells) == 8:
        item, demand, evidence, impact, score, priority, status, disposition = cells
        if _parse_score_cell(score) is None:
            findings.append(f"{item} 评分记法非法：{score}")
        payload = {
            "编号": item, "需求": demand, "证据（短指针）": evidence, "影响": impact,
            "评分": score, "优先级": priority, "状态": status, "去向": disposition,
        }
        return [{
            "ts": MIGRATION_TS, "actor": actor, "type": "register", "ledger": "D", "id": item,
            "stage": "pre-dispatch", "payload": payload,
        }]
    if len(cells) == 5:
        item, result, title, basis, date = cells
        etype = "reject" if result == "已拒绝" else "close"
        return [{
            "ts": MIGRATION_TS, "actor": actor, "type": etype, "ledger": "D", "id": item,
            "stage": "post-merge",
            "payload": {"结果": result, "一句话": title, "依据（change / 理由）": basis, "日期": date},
        }]
    findings.append(f"D 册行列数 {len(cells)} 非开放(8)/索引(5)：{cells[:1]}")
    return []


def _parse_issue_rows(path: Path) -> list[list[str]]:
    opened, closed = _table_rows(path, "## 开放问题", "## 已关闭（索引）")
    return opened + closed


def _parse_backlog_rows(path: Path) -> list[list[str]]:
    opened, closed = _table_rows(path, "## 开放需求", "## 已交付 / 已拒绝（索引）")
    return opened + closed


def migration_invariants(root: Path, events: list[dict]) -> dict:
    """守恒四项对拍（design D7）：编号全集 / 开放行数 / 状态分布 / 评分记法。

    对拍在临时沙箱重放（源 md 不动），索引段编号集一并核对。
    """
    return {"ok": True, "findings": _migration_replay_check(root, events)}


def _migration_replay_check(root: Path, events: list[dict]) -> list[str]:
    """把迁移事件写进临时沙箱重放，与源 md 四项对拍。"""
    import shutil
    import tempfile

    findings: list[str] = []
    sandbox = Path(tempfile.mkdtemp(prefix="ledger-migrate-"))
    try:
        (sandbox / LEDGER_EVENTS_DIR).mkdir(parents=True)
        month_file = sandbox / LEDGER_EVENTS_DIR / "events-2026-11.jsonl"
        month_file.write_text(
            "".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in events),
            encoding="utf-8",
        )
        for key, rel in LEDGER_FILES.items():
            if not (root / rel).is_file():
                continue
            template = LEDGER_TEMPLATES[key]
            prefix = LEDGER_SPECS[key]["prefix"]
            source = (root / rel).read_text(encoding="utf-8")
            source_open = source.split(template["open_title"], 1)[-1]
            source_open = source_open.split(template["closed_title"], 1)[0]
            source_rows = parse_open_rows(source_open)
            rendered = render_ledger(sandbox, key)
            rendered_open = rendered.split(template["open_title"], 1)[-1]
            rendered_open = rendered_open.split(template["closed_title"], 1)[0]
            replayed_rows = parse_open_rows(rendered_open)
            # 守恒四项：开放编号集 / 开放行数 / 状态分布 / 评分记法（design D7）
            source_ids = {r["id"] for r in source_rows}
            replayed_ids = {r["id"] for r in replayed_rows}
            if source_ids != replayed_ids:
                missing = sorted(source_ids - replayed_ids)[:5]
                extra = sorted(replayed_ids - source_ids)[:5]
                findings.append(f"{key} 开放编号集不等：源缺回 {missing} / 多出 {extra}")
            if len(source_rows) != len(replayed_rows):
                findings.append(f"{key} 开放行数不等：{len(source_rows)} ≠ {len(replayed_rows)}")
            source_status = sorted(r["status"] for r in source_rows)
            replay_status = sorted(r["status"] for r in replayed_rows)
            if source_status != replay_status:
                findings.append(f"{key} 状态分布不等（源 {source_status[:3]}… vs 重放 {replay_status[:3]}…）")
            for row in replayed_rows:
                if row["total"] < 0:
                    findings.append(f"{key} {row['id']} 重放后评分记法非法")
            # 索引段编号集（源索引行 vs render 索引行）
            id_pattern = rf"^\| ({prefix}-\d{{2,}}) \|"
            source_index_ids = set(re.findall(id_pattern, source, flags=re.M))
            if source_index_ids:
                closed_ids = set(
                    re.findall(id_pattern, rendered.split(template["closed_title"])[-1], flags=re.M)
                )
                expected_closed = set(
                    re.findall(id_pattern, source.split(template["closed_title"])[-1], flags=re.M)
                )
                if closed_ids != expected_closed:
                    findings.append(f"{key} 索引段编号集不等：{sorted(expected_closed ^ closed_ids)[:5]}")
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="台账评分 / 登记计划")
    sub = parser.add_subparsers(dest="command", required=True)

    p_score = sub.add_parser("score", help="按五维标签算总分与档位")
    for key in WEIGHTS:
        p_score.add_argument(f"--{key}", type=int, required=True)

    p_plan = sub.add_parser("plan", help="按证据查重生成登记计划")
    p_plan.add_argument("pending", help="待登记 JSON（数组）")
    p_plan.add_argument("ledger", help="目标台账")

    p_dp = sub.add_parser("dispatch-plan", help="派发取数：开放集排序 + 弃选理由")
    p_dp.add_argument("ledger", nargs="?", default=None, help="目标台账（单本，向后兼容）")
    p_dp.add_argument(
        "--ledger",
        dest="ledger_extra",
        action="append",
        default=None,
        help="目标台账（可重复；两本台账同跑时用）",
    )
    p_dp.add_argument("--in-flight", default="", help="在途编号清单（逗号分隔或 JSON 数组文件路径；缺省从台账派生）")
    p_dp.add_argument("--root", default=".", help="仓库根（校验承接的 worktree 是否存在）")
    p_dp.add_argument("--pick-n", type=int, default=PICK_N)
    p_dp.add_argument("--p0-min", type=int, default=BANDS["p0_min"])
    p_dp.add_argument("--p1-min", type=int, default=BANDS["p1_min"])

    p_dv = sub.add_parser("dispatch-verify", help="dispatch 机械校验（master / 三名一致 / 条目 / 树）")
    p_dv.add_argument("--feat-dir", dest="feat_dir", default=None, help="批次主题名（worktree / 分支由它派生）")
    p_dv.add_argument("--change", default=None, help="旧名（等价 --feat-dir，向后兼容一轮）")
    p_dv.add_argument("--item", dest="items", action="append", default=None, help="批次内台账编号（可重复）")
    p_dv.add_argument("--ledger", dest="ledger_extra", action="append", default=None, help="台账路径（可重复，用于条目命中断言）")
    p_dv.add_argument("--root", default=".", help="仓库根（master worktree）")
    p_dv.add_argument("--require-worktree", action="store_true", help="终态校验：树已建且已注册")

    p_pc = sub.add_parser("precommit", help="落库前置校验：封装两个台账 checker（红树禁止入库）")
    p_pc.add_argument("--root", default=".", help="仓库根")

    p_rd = sub.add_parser("render", help="投影重渲染：事件流 -> 两本 md 只读投影（写链自愈与排障用）")
    p_rd.add_argument("--root", default=".", help="仓库根")

    p_ap = sub.add_parser("append", help="台账事件追加（唯一写入口）：schema 校验 + 幂等查重 + CAS")
    p_ap.add_argument("--root", default=".", help="仓库根")
    p_ap.add_argument("--event", required=True, help="事件 JSON（文件路径；`-` 读 stdin）")
    p_ap.add_argument("--no-commit", dest="commit", action="store_false", help="只追加不自动提交（默认追加即提交）")
    p_ap.add_argument(
        "--no-push",
        dest="no_push",
        action="store_true",
        help="不推送远端（离线 / 无凭据场景；等同 AINDOPS_LEDGER_NO_PUSH，旧名 ANDOPS_LEDGER_NO_PUSH 兼容读）",
    )

    p_mg = sub.add_parser("migrate", help="存量迁移：两本 md -> 初始事件流（守恒对拍后落盘）")
    p_mg.add_argument("--root", default=".", help="仓库根")
    p_mg.add_argument("--dry-run", action="store_true", help="只演练（守恒对拍），不落盘")
    p_mg.add_argument("--actor", default="ledger-migrate", help="迁移事件 actor 标识")

    p_q = sub.add_parser("query", help="台账查询（D-11）：事件流重放 + 五维过滤，JSON 输出")
    p_q.add_argument("--root", default=".", help="仓库根")
    p_q.add_argument("--ledger", choices=list(LEDGER_KEYS), default=None, help="台账册（缺省全册）")
    p_q.add_argument("--status", default=None, help="状态前缀过滤（如 `已派发` / `待修`）")
    p_q.add_argument("--domain", default=None, help="领域过滤（F 册闭集：入口/skill/规范/环境/回收）")
    p_q.add_argument("--priority", choices=["P0", "P1", "P2"], default=None, help="优先级过滤")
    p_q.add_argument("--min-total", dest="min_total", type=int, default=None, help="评分下限过滤")
    p_q.add_argument("--id", dest="ids", action="append", default=None, help="编号过滤（可重复）")
    p_q.add_argument("--full", action="store_true", help="输出全量 rows（默认摘要）")
    p_q.add_argument("--out", default=None, help="全量 rows 落盘；stdout 输出摘要 + detail_path")
    p_q.add_argument("--top", type=int, default=10, help="摘要 top-N（缺省 10；0 = 省略 top）")

    p_st = sub.add_parser("stats", help="台账吞吐锚（D-11）：开放数 / 状态分布 / 月净增 / 在途 / 派发链")
    p_st.add_argument("--root", default=".", help="仓库根")
    p_st.add_argument("--daily", action="store_true", help="追加 timeseries 日序列（默认输出键不变）")
    p_st.add_argument("--since", default=None, help="日序列窗口起（含，YYYY-MM-DD；仅 --daily）")
    p_st.add_argument("--until", default=None, help="日序列窗口止（含，YYYY-MM-DD；仅 --daily）")

    p_ev = sub.add_parser("evidence-audit", help="证据列形态与新鲜度审计（D-51）：四态 + 建议，不写台账")
    p_ev.add_argument("--root", default=".", help="仓库根")

    p_ac = sub.add_parser("accept", help="受理判定（D-15，assess 非 gate）：四问 -> 四态 finding")
    p_ac.add_argument("--root", default=".", help="仓库根")
    p_ac.add_argument("--candidate", required=True, help="候选 JSON（文件路径；`-` 读 stdin）：{title, evidence, ...}")

    args = parser.parse_args(argv)

    if args.command == "score":
        labels = {key: getattr(args, key) for key in WEIGHTS}
        if any(value < 0 or value > 5 for value in labels.values()):
            print("[ledger] 标签必须在 0-5", file=sys.stderr)
            return 2
        print(json.dumps(score(labels), ensure_ascii=False))
        return 0

    if args.command == "plan":
        try:
            pending = json.loads(Path(args.pending).read_text(encoding="utf-8"))
            ledger_text = Path(args.ledger).read_text(encoding="utf-8")
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 读取失败：{error}", file=sys.stderr)
            return 2
        if not isinstance(pending, list):
            print("[ledger] pending 必须是数组", file=sys.stderr)
            return 2
        print(json.dumps(plan_registration(pending, ledger_text), ensure_ascii=False, indent=2))
        return 0

    if args.command == "dispatch-plan":
        paths = []
        if args.ledger:
            paths.append(args.ledger)
        paths.extend(args.ledger_extra or [])
        if not paths:
            print("[ledger] 未给台账（位置参数或 --ledger）", file=sys.stderr)
            return 2
        texts = []
        for path in paths:
            key = _ledger_key_for_path(path)
            if key == "T":
                continue  # T 册不参与派发取数（无评分 / 不承诺节奏，design D2）
            try:
                texts.append((key, Path(path).read_text(encoding="utf-8")))
            except OSError as error:
                print(f"[ledger] 读取失败：{path}：{error}", file=sys.stderr)
                return 2
        anomalies: list[str] = []
        carriers: list[dict] = []
        try:
            if args.in_flight and Path(args.in_flight).is_file():
                in_flight = set(json.loads(Path(args.in_flight).read_text(encoding="utf-8")))
                in_flight_source = "param"
            elif args.in_flight:
                in_flight = {x.strip() for x in args.in_flight.split(",") if x.strip()}
                in_flight_source = "param"
            else:
                derived = derive_in_flight([text for _key, text in texts], root=Path(args.root))
                in_flight = derived["ids"]
                anomalies = derived["anomalies"]
                carriers = derived.get("carriers") or []
                in_flight_source = "ledger"
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 读取失败：{error}", file=sys.stderr)
            return 2
        rows: list[dict] = []
        for key, text in texts:
            for row in parse_open_rows(text):
                row["ledger"] = key
                rows.append(row)
        stale_carriers = {
            str(carrier.get("id")): carrier
            for carrier in carriers
            if str(carrier.get("assignment_state") or "") == "stale"
        }
        result = plan_dispatch(
            rows,
            in_flight=in_flight,
            stale=stale_carriers,
            priority={"p0_min": args.p0_min, "p1_min": args.p1_min},
            pick_n=args.pick_n,
        )
        for candidate in result["candidates"]:
            key = str(candidate.get("ledger") or "")
            idx = EVIDENCE_INDEX_BY_LEDGER.get(key)
            cells = candidate.get("cells") or []
            evidence = cells[idx] if idx is not None and len(cells) > idx else ""
            candidate["freshness"] = evidence_anchor_status(evidence, Path(args.root))
        carrier_report = stale_in_flight_report(Path(args.root), carriers)
        result.update(
            in_flight=sorted(in_flight),
            in_flight_source=in_flight_source,
            stale_in_flight=carrier_report["stale"],
            legacy_in_flight=carrier_report["legacy"],
            anomalies=anomalies,
            parallel=parallel_snapshot(Path(args.root), result["candidates"], carriers, lookup_rows=rows),
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "evidence-audit":
        print(json.dumps(evidence_audit(Path(args.root).resolve()), ensure_ascii=False, indent=2))
        return 0

    if args.command == "dispatch-verify":
        target = args.feat_dir or args.change
        if not target:
            print("[ledger] 须给 --feat-dir（或旧名 --change）", file=sys.stderr)
            return 2
        ledger_texts = []
        for path in args.ledger_extra or []:
            try:
                ledger_texts.append(Path(path).read_text(encoding="utf-8"))
            except OSError as error:
                print(f"[ledger] 读取失败：{path}：{error}", file=sys.stderr)
                return 2
        result = verify_dispatch_targets(
            Path(args.root),
            target,
            items=args.items,
            require_worktree=args.require_worktree,
            ledger_texts=ledger_texts or None,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if args.command == "precommit":
        result = precommit(Path(args.root))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if args.command == "append":
        root = Path(args.root)
        try:
            raw = sys.stdin.read() if args.event == "-" else Path(args.event).read_text(encoding="utf-8")
            event = json.loads(raw)
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 事件读取失败：{error}", file=sys.stderr)
            return 2
        result = append_event(root, event)
        if result["status"] in ("invalid", "conflict"):
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1
        if args.commit and result["status"] == "appended":
            disabled = bool(getattr(args, "no_push", False)) or bool(
                os.environ.get("AINDOPS_LEDGER_NO_PUSH") or os.environ.get("ANDOPS_LEDGER_NO_PUSH")
            )
            result["commit"] = commit_event(root, event, result, disable_push=disabled)
            if not result["commit"]["ok"]:
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return 1
            result["push"] = result["commit"]["push"]
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "render":
        result = render_to_files(Path(args.root))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if args.command == "migrate":
        root = Path(args.root)
        migration = migrate_from_files(root, actor=args.actor)
        if not migration["ok"]:
            print(json.dumps(migration, ensure_ascii=False, indent=2))
            return 1
        invariants = migration_invariants(root, migration["events"])
        result = {
            "events": len(migration["events"]),
            "invariants_ok": invariants["ok"],
            "findings": migration["findings"] + invariants["findings"],
            "dry_run": args.dry_run,
        }
        if not invariants["ok"]:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1
        if not args.dry_run:
            (root / LEDGER_EVENTS_DIR).mkdir(parents=True, exist_ok=True)
            month_file = root / LEDGER_EVENTS_DIR / "events-2026-11.jsonl"
            month_file.write_text(
                "".join(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n" for e in migration["events"]),
                encoding="utf-8",
            )
            rendered = render_to_files(root)
            result["render_ok"] = rendered["ok"]
            result["findings"].extend(rendered["findings"])
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["invariants_ok"] else 1

    if args.command == "query":
        if args.top < 0:
            print("ledger：--top 必须 >= 0", file=sys.stderr)
            return 2
        rows = query_ledger(
            Path(args.root),
            ledger_key=args.ledger,
            status=args.status,
            domain=args.domain,
            priority=args.priority,
            min_total=args.min_total,
            ids=args.ids,
        )
        filters = {
            "ledger": args.ledger, "status": args.status, "domain": args.domain,
            "priority": args.priority, "min_total": args.min_total, "ids": args.ids,
        }
        if args.out:
            _atomic_write_json(args.out, {"rows": rows, "count": len(rows)})
            summary = build_query_summary(rows, filters, args.root, top_n=args.top)
            summary["detail_path"] = str(Path(args.out))
            print(json.dumps(summary, ensure_ascii=False, indent=2))
            return 0
        if args.full:
            print(json.dumps({"rows": rows, "count": len(rows)}, ensure_ascii=False, indent=2))
            return 0
        print(json.dumps(build_query_summary(rows, filters, args.root, top_n=args.top),
                         ensure_ascii=False, indent=2))
        return 0

    if args.command == "stats":
        result = ledger_stats(Path(args.root))
        if args.daily:
            try:
                result["timeseries"] = ledger_timeseries(Path(args.root), args.since, args.until)
            except ValueError as error:
                print(f"[ledger] {error}", file=sys.stderr)
                return 2
        elif args.since or args.until:
            print("[ledger] --since / --until 仅与 --daily 同用，本次已忽略", file=sys.stderr)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "accept":
        root = Path(args.root)
        try:
            raw = sys.stdin.read() if args.candidate == "-" else Path(args.candidate).read_text(encoding="utf-8")
            candidate = json.loads(raw)
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 候选读取失败：{error}", file=sys.stderr)
            return 2
        print(json.dumps(accept(root, candidate), ensure_ascii=False, indent=2))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
