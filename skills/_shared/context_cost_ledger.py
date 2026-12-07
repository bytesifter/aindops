#!/usr/bin/env python3
"""context_cost_ledger —— DSH 会话上下文成本账派生 CLI（只读，D-44 口径）

用途：从当前项目会话目录派生可复算的成本账快照，回答「每轮 / 每动作（step）/
每会话的 token 三列、调用数、上下文 / 次、miss 占比、新注入字节」是多少。

口径（design D1–D5，change derive-context-cost-ledger）：
  - 三列固定 `output` / `input` / `cacheRead`（`input` = 全价 miss，
    `cacheRead` = 缓存读），`totalTokens` 只作不变量校验，[禁止] 当计费 token。
    `cacheWriteTokens` 出现则记 `aux` 并参与 totalTokens 校验，不进三列。
  - 去重按事件身份键（assistant message id / user message id / tool call id /
    tool result toolCallId），复制事件只计一次并归给 `createdAt` 最早的会话
    （并列按 session id 字典序）；其余会话记 inherited，不进总量。
  - 子会话按 `parentSession` 成链；根会话另给 `rollup`（根 native + 递归后代
    native）。父链缺失记 `parent-unknown`，成环记 `cycle` 并停止上溯。
  - 新注入字节：`user/message.data` 的 UTF-8 JSON 字节（按 `source.kind` 分桶）
    + `tool/result` content 文本字节，均按身份键去重；`system/message` 不计入
    V0 口径（只记 `aux.systemMessages` / `aux.systemMessageBytes`）。
  - 账是**带时点截断的快照**：`--until` 取事件时间上界（epoch ms，默认运行
    时刻，可传 ISO 8601），落盘同时记 `untilMs` 与带时区 ISO。
  - canonical digest 覆盖 schema + scope（去掉绝对 home）+ cutoffMs + sources
    身份集合（sessionId/version/rowsIncluded）+ totals + dedupe +
    perSession/perTurn/perStep；`generatedAt`、路径、耗时、源 size/hash/mtime
    不进摘要，因此同 cutoff 复算摘要稳定、append-only 增长只报 `driftSources`。
  - `--verify` 只读 ledger 的 scope/cutoff 重放（不采用本次 CLI 参数），三态：
    verified 0 / mismatch 1 / unavailable 5。
  - `--out` 必填才写盘；父目录自动创建，临时文件 + 原子 rename，已存在拒绝，
    `--force` 才覆盖。无 `--out` 时只向 stdout 打印 canonical JSON。

退出码（写死在此，报告与复算节引用）：
  0 成功 / 校验一致
  1 校验不一致（ledger 自身摘要不符，或同 cutoff 重放摘要不符）
  2 参数用法（argparse 默认；含 `--out` 已存在未加 `--force`）
  3 严格模式有跳过源或无源
  4 zstd 解码依赖不可用
  5 校验不可重放（ledger 缺失 / 损坏 / scope 内源缺失）

用法:
  python context_cost_ledger.py [--repo .] [--home <dsh 根>] [--sessions-dir <目录>]...
      [--session <id>]... [--until <ISO8601|epoch-ms>] [--out <ledger.json>]
      [--force] [--strict]
  python context_cost_ledger.py --verify <ledger.json>
"""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import dsh_session_log as log
import dsh_source

SCHEMA = "context-cost-ledger/v0"
SCRIPT_VERSION = "1.0"
EXIT_OK = 0
EXIT_MISMATCH = 1
EXIT_USAGE = 2
EXIT_STRICT = 3
EXIT_DECODER = 4
EXIT_UNAVAILABLE = 5

WARNING_KEYS = (
    "usage-shape-drift",
    "usage-missing",
    "usage-field-absent",
    "identity-missing",
    "turn-unknown",
    "step-unknown",
    "time-missing",
    "kind-unknown",
    "id-mismatch",
    "created-at-missing",
    "non-monotonic-time",
)


# ---------------------------------------------------------------------------
# 通用小工具
# ---------------------------------------------------------------------------

def _ratio(numerator, denominator):
    """派生指标：分母为 0 输出 None（[禁止] 伪造 0）。"""
    if not denominator:
        return None
    return round(float(numerator) / float(denominator), 6)


def _norm_id(value):
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    m = dsh_source.UUID_RE.match(text)
    return m.group(1) if m else text


def _is_nonneg_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _display_path(path, home):
    """路径对 home 相对显示（`~/...`），不落绝对 home；home 外保留绝对路径。"""
    p, h = Path(path).resolve(), Path(home).resolve()
    try:
        return "~/" + p.relative_to(h).as_posix()
    except ValueError:
        return p.as_posix()


def _resolve_display(display, home):
    text = str(display)
    if text.startswith("~/"):
        return Path(home) / text[2:]
    if text == "~":
        return Path(home)
    return Path(text)


def _text_bytes(row):
    """`tool/result` content 文本字节（UTF-8），不是字符数。"""
    content = ((row.get("data") or {}).get("message") or {}).get("content")
    text = ""
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                text += part["text"]
    elif isinstance(content, str):
        text = content
    return len(text.encode("utf-8"))


def _user_message_bytes(row):
    """`user/message.data` 的 UTF-8 JSON 字节（与既有分析口径一致）。"""
    return len(json.dumps(row.get("data") or {}, ensure_ascii=False).encode("utf-8"))


def _parse_usage(row):
    """解析 usage：返回 (usage, warnings)；不改写观测数值，形状破裂只告警。"""
    warnings = {}
    usage = (row.get("data") or {}).get("usage")
    if not isinstance(usage, dict):
        warnings["usage-missing"] = 1
        return {"valid": False, "input": None, "output": None, "cacheRead": None,
                "cacheWrite": None, "total": None}, warnings
    values = {}
    valid = True
    for key in ("inputTokens", "outputTokens", "cacheReadTokens"):
        if key not in usage:
            # 观测中 0 值的 cacheReadTokens 会被序列化省略；三列按 0 处理并留痕
            values[key] = 0
            warnings["usage-field-absent"] = warnings.get("usage-field-absent", 0) + 1
            if key != "cacheReadTokens":
                valid = False
                warnings["usage-shape-drift"] = warnings.get("usage-shape-drift", 0) + 1
            continue
        if _is_nonneg_int(usage[key]):
            values[key] = usage[key]
        else:
            valid = False
            warnings["usage-shape-drift"] = warnings.get("usage-shape-drift", 0) + 1
    cache_write = usage.get("cacheWriteTokens", 0)
    if "cacheWriteTokens" in usage and not _is_nonneg_int(cache_write):
        valid = False
        warnings["usage-shape-drift"] = warnings.get("usage-shape-drift", 0) + 1
        cache_write = None
    total = usage.get("totalTokens")
    if not _is_nonneg_int(total):
        valid = False
        warnings["usage-shape-drift"] = warnings.get("usage-shape-drift", 0) + 1
        total = None
    elif valid and total != values["inputTokens"] + values["outputTokens"] + values["cacheReadTokens"] + (cache_write or 0):
        warnings["usage-shape-drift"] = warnings.get("usage-shape-drift", 0) + 1
    return {
        "valid": valid,
        "input": values["inputTokens"] if valid else None,
        "output": values["outputTokens"] if valid else None,
        "cacheRead": values["cacheReadTokens"] if valid else None,
        "cacheWrite": cache_write if valid else None,
        "total": total if valid else None,
    }, warnings


def _add_columns(bucket, usage):
    if usage["valid"]:
        bucket["input"] += usage["input"]
        bucket["output"] += usage["output"]
        bucket["cacheRead"] += usage["cacheRead"]
        if usage["cacheWrite"]:
            bucket["cacheWrite"] = bucket.get("cacheWrite", 0) + usage["cacheWrite"]


def _empty_columns():
    return {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0}


def _parse_until(value, now=None):
    """`--until`：ISO 8601 或 epoch ms；默认运行时刻。返回 (ms, 带时区 ISO)。"""
    now = now or datetime.now().astimezone()
    if value is None:
        return int(now.timestamp() * 1000), now.isoformat(timespec="milliseconds")
    text = str(value).strip()
    if re.fullmatch(r"\d{10,}", text):
        dt = datetime.fromtimestamp(int(text) / 1000, tz=now.tzinfo)
        return int(text), dt.isoformat(timespec="milliseconds")
    raw = text[:-1] + "+00:00" if text.endswith("Z") else text
    dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=now.tzinfo)
    return int(dt.timestamp() * 1000), dt.isoformat(timespec="milliseconds")


# ---------------------------------------------------------------------------
# 发现与采集
# ---------------------------------------------------------------------------

def _entries_for_dir(pdir):
    """目录 -> 会话条目；兼容直接把会话目录（含 session.v*.zstd）作为入参。"""
    entries = dsh_source.session_dirs(pdir)
    if entries:
        return entries
    f, version = dsh_source.session_file(pdir)
    sid = dsh_source.session_id(Path(pdir).name)
    if f and sid:
        return [{
            "id": sid,
            "path": Path(pdir),
            "session_file": f,
            "version": version,
            "mtime": f.stat().st_mtime,
            "subagent": not Path(pdir).name.startswith("session-"),
        }]
    return []


def _discover_specs(repo, home, sessions_dirs, session_filter):
    """返回 (source specs, scope dirs, discovery)。"""
    specs, scope_dirs, discovery = [], [], "project_session_dirs"
    if sessions_dirs:
        discovery = "explicit-sessions-dir"
        dirs = [Path(d) for d in sessions_dirs]
        for d in dirs:
            scope_dirs.append(d)
            for entry in _entries_for_dir(d):
                if not log.session_matches(entry["id"], session_filter):
                    continue
                specs.append({
                    "sessionId": entry["id"],
                    "path": Path(entry["session_file"]),
                    "version": entry["version"],
                    "sessionsDir": d,
                    "worktree": None,
                })
    else:
        pairs, _reason = dsh_source.project_session_dirs(repo, home)
        for pdir in sorted(pairs, key=lambda p: str(p)):
            scope_dirs.append(pdir)
            worktree = pairs[pdir]
            for entry in dsh_source.session_dirs(pdir):
                if not log.session_matches(entry["id"], session_filter):
                    continue
                specs.append({
                    "sessionId": entry["id"],
                    "path": Path(entry["session_file"]),
                    "version": entry["version"],
                    "sessionsDir": pdir,
                    "worktree": worktree,
                })
    specs.sort(key=lambda item: (item["sessionId"], str(item["path"])))
    return specs, scope_dirs, discovery


def _specs_from_recorded(ledger_sources, home):
    """verify：按 ledger 记录的源路径重放（不使用 CLI 参数、不重新发现）。"""
    specs, missing = [], []
    for source in ledger_sources:
        path = _resolve_display(source.get("path", ""), home)
        if not path.is_file():
            missing.append({"sessionId": source.get("sessionId"), "path": source.get("path")})
            continue
        specs.append({"path": path, "version": source.get("version")})
    return specs, missing


def _collect_source(spec, until_ms, home):
    """读一个源，返回 (source 记录, rows, warnings)；解析错误已由读取器分类。"""
    result = log.read_source(spec["path"], cutoff_ms=until_ms)
    frame = result["first_frame"] or {}
    warnings = {}
    for name in result["warnings"]:
        warnings[name] = warnings.get(name, 0) + 1
    created = frame.get("createdAt")
    if not isinstance(created, (int, float)) or isinstance(created, bool):
        created = int(result["identity"]["mtimeNs"] // 1_000_000)
        warnings["created-at-missing"] = warnings.get("created-at-missing", 0) + 1
    frame_id = _norm_id(frame.get("id"))
    if frame_id and frame_id != spec["sessionId"]:
        warnings["id-mismatch"] = warnings.get("id-mismatch", 0) + 1
    record = {
        "sessionId": spec["sessionId"],
        "parentSession": _norm_id(frame.get("parentSession")) if frame else None,
        "origin": frame.get("origin"),
        "isSeeded": bool(frame.get("isSeeded")),
        "createdAt": int(created),
        "version": result["version"] if result["version"] != "unknown" else spec["version"],
        "sizeBytes": result["identity"]["sizeBytes"],
        "mtimeNs": result["identity"]["mtimeNs"],
        "sha256": result["identity"]["sha256"],
        "rowsIncluded": result["rows_included"],
        "rowsSeen": result["rows_seen"],
        "status": result["status"],
        "reason": result["reason"],
        "path": _display_path(spec["path"], home),
        "sessionsDir": Path(spec["sessionsDir"]).name,
        "warnings": warnings,
    }
    return record, result["rows"], warnings


def _session_stats(specs_records):
    """逐会话 native 聚合桶（只存计数与整数字节）。"""
    stats = {}
    for record in specs_records:
        sid = record["sessionId"]
        if sid in stats:
            # 极端：同一 id 在两个目录出现。合并桶，但仍只按一份身份计。
            stats[sid]["sources"].append(record["path"])
            continue
        stats[sid] = {
            "sources": [record["path"]],
            "turns": 0,
            "turnNumbers": set(),
            "calls": 0,
            "input": 0,
            "output": 0,
            "cacheRead": 0,
            "cacheWrite": 0,
            "toolCalls": 0,
            "newInjectionBytes": 0,
            "injectionByKind": {},
            "inheritedEvents": 0,
            "copiedCalls": 0,
            "copiedBytes": 0,
            "copiedInput": 0,
            "copiedOutput": 0,
            "copiedCacheRead": 0,
        }
    return stats


def _group(events):
    groups, anon = {}, 0
    for event in events:
        if event["key"] is None:
            anon += 1
        else:
            groups.setdefault(event["key"], []).append(event)
    return groups, anon


def _resolve_kind(events, created_at):
    """按事件身份解析归属：返回 (owners, counts, extras)。"""
    groups, anon = _group(events)
    owners = {}
    extras = {"origin-missing": 0, "ambiguous": 0, "same-session-duplicates": 0}
    for key, entries in groups.items():
        sids = sorted({e["sid"] for e in entries})
        ordered = sorted(sids, key=lambda sid: (created_at.get(sid, 0), sid))
        owner = ordered[0]
        owners[key] = owner
        if len(sids) > 1:
            min_created = created_at.get(owner, 0)
            if sum(1 for sid in sids if created_at.get(sid, 0) == min_created) > 1:
                extras["ambiguous"] += 1
        extras["same-session-duplicates"] += len(entries) - len(sids)
        times = [e["time"] for e in entries if isinstance(e["time"], (int, float))]
        if times and min(times) < created_at.get(owner, 0):
            extras["origin-missing"] += 1
    unique = len(groups) + anon
    counts = {"unique": unique, "occurrences": len(events), "copied": len(events) - unique}
    return owners, counts, extras


def _sort_key_turn(row):
    turn = row.get("turn")
    return (
        row["sessionId"],
        turn is None,
        turn if isinstance(turn, int) else 0,
    )


def _sort_key_step(row):
    turn, step = row.get("turn"), row.get("step")
    return (
        row["sessionId"],
        turn is None,
        turn if isinstance(turn, int) else 0,
        step is None,
        step if isinstance(step, int) else 0,
    )


def _ensure_bucket(buckets, key):
    if key not in buckets:
        buckets[key] = {
            "calls": 0,
            "input": 0,
            "output": 0,
            "cacheRead": 0,
            "toolCalls": 0,
        }
    return buckets[key]


def _rollup(stats, children, root):
    """根会话 rollup：root native + 递归后代 native（成环安全）。"""
    total = _empty_columns()
    extra = {
        "turns": 0,
        "calls": 0,
        "toolCalls": 0,
        "newInjectionBytes": 0,
    }
    seen = set()
    stack = [root]
    while stack:
        sid = stack.pop()
        if sid in seen or sid not in stats:
            continue
        seen.add(sid)
        bucket = stats[sid]
        total["input"] += bucket["input"]
        total["output"] += bucket["output"]
        total["cacheRead"] += bucket["cacheRead"]
        total["cacheWrite"] += bucket["cacheWrite"]
        extra["turns"] += bucket["turns"]
        extra["calls"] += bucket["calls"]
        extra["toolCalls"] += bucket["toolCalls"]
        extra["newInjectionBytes"] += bucket["newInjectionBytes"]
        stack.extend(children.get(sid, []))
    context_read = total["input"] + total["cacheRead"]
    return {
        "turns": extra["turns"],
        "calls": extra["calls"],
        "input": total["input"],
        "output": total["output"],
        "cacheRead": total["cacheRead"],
        "cacheWrite": total["cacheWrite"],
        "contextRead": context_read,
        "contextPerCall": _ratio(context_read, extra["calls"]),
        "missRatio": _ratio(total["input"], context_read),
        "fullPriceEquivalent": total["input"] + total["output"],
        "toolCalls": extra["toolCalls"],
        "newInjectionBytes": extra["newInjectionBytes"],
    }


# ---------------------------------------------------------------------------
# 账本构建
# ---------------------------------------------------------------------------

def build_ledger(repo, home, until_ms, until_iso, sessions_dirs=None,
                 session_filter=None, source_specs=None, scope_dirs=None,
                 discovery=None):
    """构建 ledger dict（不写盘）。decoder 不可用时抛 log.DecoderUnavailable。"""
    started = time.time()
    log.decoder_info()
    home = Path(home)
    repo = Path(repo)
    if source_specs is not None:
        specs = [dict(item) for item in source_specs]
        for spec in specs:
            spec.setdefault("sessionId", dsh_source.session_id(Path(spec["path"]).parent.name) or "")
            spec.setdefault("version", log.file_version(spec["path"]))
            spec.setdefault("sessionsDir", Path(spec["path"]).parent.parent)
            spec.setdefault("worktree", None)
        discovery = discovery or "ledger-replay"
        scope_dirs = scope_dirs or [spec["sessionsDir"] for spec in specs]
    else:
        specs, discovered_dirs, discovery = _discover_specs(
            repo, home, sessions_dirs, session_filter
        )
        scope_dirs = scope_dirs or discovered_dirs

    records, all_rows = [], {}
    for spec in specs:
        record, rows, warnings = _collect_source(spec, until_ms, home)
        records.append(record)
        all_rows[record["sessionId"]] = rows

    stats = _session_stats(records)
    assistant_events, user_events, call_events, result_events = [], [], [], []
    aux = {"cacheWriteTokens": 0, "systemMessages": 0, "systemMessageBytes": 0}
    warnings = {key: 0 for key in WARNING_KEYS}

    for record in records:
        sid = record["sessionId"]
        bucket = stats[sid]
        per_source = record["warnings"]
        for name, count in per_source.items():
            warnings[name] = warnings.get(name, 0) + count
        if record["rowsIncluded"] == 0:
            continue
        for row in all_rows[sid]:
            kind = row.get("type")
            data = row.get("data") or {}
            t = row.get("time") if isinstance(row.get("time"), (int, float)) else None
            if t is None and kind in (
                "turn/start", "assistant/message", "user/message", "tool/call", "tool/result"
            ):
                per_source["time-missing"] = per_source.get("time-missing", 0) + 1
                warnings["time-missing"] += 1
            if kind == "turn/start":
                bucket["turns"] += 1
                turn = data.get("turn")
                if isinstance(turn, int):
                    bucket["turnNumbers"].add(turn)
                else:
                    per_source["turn-unknown"] = per_source.get("turn-unknown", 0) + 1
                    warnings["turn-unknown"] += 1
                continue
            identity = log.row_identity(row)
            if identity is None:
                if kind == "system/message":
                    aux["systemMessages"] += 1
                    aux["systemMessageBytes"] += _text_bytes(row)
                continue
            key = identity["key"]
            if key is None:
                per_source["identity-missing"] = per_source.get("identity-missing", 0) + 1
                warnings["identity-missing"] += 1
            turn = data.get("turn")
            step = data.get("step")
            if kind == "assistant/message":
                if not isinstance(turn, int):
                    per_source["turn-unknown"] = per_source.get("turn-unknown", 0) + 1
                    warnings["turn-unknown"] += 1
                    turn = turn if isinstance(turn, int) else None
                if not isinstance(step, int):
                    per_source["step-unknown"] = per_source.get("step-unknown", 0) + 1
                    warnings["step-unknown"] += 1
                    step = step if isinstance(step, int) else None
                usage, usage_warnings = _parse_usage(row)
                for name, count in usage_warnings.items():
                    per_source[name] = per_source.get(name, 0) + count
                    warnings[name] = warnings.get(name, 0) + count
                if usage["valid"] and usage["cacheWrite"]:
                    aux["cacheWriteTokens"] += usage["cacheWrite"]
                assistant_events.append({
                    "sid": sid, "key": key, "time": t, "turn": turn,
                    "step": step, "usage": usage,
                })
            elif kind == "user/message":
                src = data.get("source") or {}
                source_kind = src.get("kind") if isinstance(src, dict) else None
                if not isinstance(source_kind, str) or not source_kind:
                    source_kind = "unknown"
                    per_source["kind-unknown"] = per_source.get("kind-unknown", 0) + 1
                    warnings["kind-unknown"] += 1
                user_events.append({
                    "sid": sid, "key": key, "time": t,
                    "kind": source_kind, "bytes": _user_message_bytes(row),
                })
            elif kind == "tool/call":
                if not isinstance(turn, int):
                    turn = None
                if not isinstance(step, int):
                    step = None
                call_events.append({
                    "sid": sid, "key": key, "time": t,
                    "turn": turn, "step": step,
                })
            elif kind == "tool/result":
                result_events.append({
                    "sid": sid, "key": key, "time": t, "bytes": _text_bytes(row),
                })

    created_at = {record["sessionId"]: record["createdAt"] for record in records}
    parents = {record["sessionId"]: record["parentSession"] for record in records}
    chain = log.session_chain(parents)

    owners_asst, dedupe_asst, extra_asst = _resolve_kind(assistant_events, created_at)
    owners_user, dedupe_user, extra_user = _resolve_kind(user_events, created_at)
    owners_call, dedupe_call, extra_call = _resolve_kind(call_events, created_at)
    owners_result, dedupe_result, extra_result = _resolve_kind(result_events, created_at)

    inherited = {
        "calls": 0, **_empty_columns(),
        "userMessageBytes": 0, "toolResultBytes": 0,
    }
    turn_buckets, step_buckets = {}, {}

    def is_native(event, owners):
        return event["key"] is None or owners.get(event["key"]) == event["sid"]

    for event in assistant_events:
        sid = event["sid"]
        bucket = stats[sid]
        usage = event["usage"]
        native = is_native(event, owners_asst)
        if native:
            bucket["calls"] += 1
            _add_columns(bucket, usage)
            for target, key in ((step_buckets, (sid, event["turn"], event["step"])),
                                (turn_buckets, (sid, event["turn"]))):
                slot = _ensure_bucket(target, key)
                slot["calls"] += 1
                _add_columns(slot, usage)
        else:
            bucket["inheritedEvents"] += 1
            bucket["copiedCalls"] += 1
            inherited["calls"] += 1
            _add_columns(inherited, usage)
            if usage["valid"]:
                bucket["copiedInput"] += usage["input"]
                bucket["copiedOutput"] += usage["output"]
                bucket["copiedCacheRead"] += usage["cacheRead"]

    for event in user_events:
        bucket = stats[event["sid"]]
        if is_native(event, owners_user):
            bucket["newInjectionBytes"] += event["bytes"]
            bucket["injectionByKind"][event["kind"]] = (
                bucket["injectionByKind"].get(event["kind"], 0) + event["bytes"]
            )
        else:
            bucket["inheritedEvents"] += 1
            bucket["copiedBytes"] += event["bytes"]
            inherited["userMessageBytes"] += event["bytes"]

    for event in call_events:
        bucket = stats[event["sid"]]
        if is_native(event, owners_call):
            bucket["toolCalls"] += 1
            for target, key in ((step_buckets, (event["sid"], event["turn"], event["step"])),
                                (turn_buckets, (event["sid"], event["turn"]))):
                _ensure_bucket(target, key)["toolCalls"] += 1
        else:
            bucket["inheritedEvents"] += 1

    for event in result_events:
        bucket = stats[event["sid"]]
        if is_native(event, owners_result):
            bucket["newInjectionBytes"] += event["bytes"]
        else:
            bucket["inheritedEvents"] += 1
            bucket["copiedBytes"] += event["bytes"]
            inherited["toolResultBytes"] += event["bytes"]

    inherited["contextRead"] = inherited["input"] + inherited["cacheRead"]
    inherited["totalBytes"] = inherited["userMessageBytes"] + inherited["toolResultBytes"]
    inherited["contextPerCall"] = _ratio(inherited["contextRead"], inherited["calls"])
    inherited["missRatio"] = _ratio(inherited["input"], inherited["contextRead"])

    per_session = []
    children = {}
    for sid, parent in parents.items():
        if parent:
            children.setdefault(parent, []).append(sid)
    for record in records:
        sid = record["sessionId"]
        if record["rowsIncluded"] == 0:
            continue
        bucket = stats[sid]
        chain_row = chain["chains"].get(sid, {"root": sid, "depth": 0, "status": "ok"})
        context_read = bucket["input"] + bucket["cacheRead"]
        row = {
            "sessionId": sid,
            "parentSession": record["parentSession"],
            "rootSession": chain_row["root"],
            "chainStatus": chain_row["status"],
            "depth": chain_row["depth"],
            "origin": record["origin"],
            "isSeeded": record["isSeeded"],
            "createdAt": record["createdAt"],
            "sessionsDir": record["sessionsDir"],
            "turns": bucket["turns"],
            "calls": bucket["calls"],
            "input": bucket["input"],
            "output": bucket["output"],
            "cacheRead": bucket["cacheRead"],
            "cacheWrite": bucket["cacheWrite"],
            "totalTokens": bucket["input"] + bucket["output"] + bucket["cacheRead"] + bucket["cacheWrite"],
            "contextRead": context_read,
            "contextPerCall": _ratio(context_read, bucket["calls"]),
            "missRatio": _ratio(bucket["input"], context_read),
            "fullPriceEquivalent": bucket["input"] + bucket["output"],
            "toolCalls": bucket["toolCalls"],
            "newInjectionBytes": bucket["newInjectionBytes"],
            "injectionByKind": dict(sorted(bucket["injectionByKind"].items())),
            "inheritedEvents": bucket["inheritedEvents"],
            "copiedCalls": bucket["copiedCalls"],
            "copiedBytes": bucket["copiedBytes"],
            "copiedInput": bucket["copiedInput"],
            "copiedOutput": bucket["copiedOutput"],
            "copiedCacheRead": bucket["copiedCacheRead"],
            "isRoot": chain_row["root"] == sid,
        }
        if row["isRoot"]:
            row["rollup"] = _rollup(stats, children, sid)
        per_session.append(row)

    per_turn = []
    for (sid, turn), bucket in turn_buckets.items():
        per_turn.append({
            "sessionId": sid,
            "turn": turn,
            "calls": bucket["calls"],
            "input": bucket["input"],
            "output": bucket["output"],
            "cacheRead": bucket["cacheRead"],
            "toolCalls": bucket["toolCalls"],
        })
    per_turn.sort(key=_sort_key_turn)

    per_step = []
    for (sid, turn, step), bucket in step_buckets.items():
        per_step.append({
            "sessionId": sid,
            "turn": turn,
            "step": step,
            "calls": bucket["calls"],
            "input": bucket["input"],
            "output": bucket["output"],
            "cacheRead": bucket["cacheRead"],
            "toolCalls": bucket["toolCalls"],
        })
    per_step.sort(key=_sort_key_step)

    total_columns = _empty_columns()
    for bucket in stats.values():
        total_columns["input"] += bucket["input"]
        total_columns["output"] += bucket["output"]
        total_columns["cacheRead"] += bucket["cacheRead"]
        total_columns["cacheWrite"] += bucket["cacheWrite"]
    context_read = total_columns["input"] + total_columns["cacheRead"]
    calls = sum(bucket["calls"] for bucket in stats.values())
    injection_by_kind = {}
    for bucket in stats.values():
        for kind, nbytes in bucket["injectionByKind"].items():
            injection_by_kind[kind] = injection_by_kind.get(kind, 0) + nbytes
    totals = {
        "turns": sum(bucket["turns"] for bucket in stats.values()),
        "calls": calls,
        "input": total_columns["input"],
        "output": total_columns["output"],
        "cacheRead": total_columns["cacheRead"],
        "cacheWrite": total_columns["cacheWrite"],
        "totalTokens": total_columns["input"] + total_columns["output"] + total_columns["cacheRead"] + total_columns["cacheWrite"],
        "contextRead": context_read,
        "contextPerCall": _ratio(context_read, calls),
        "missRatio": _ratio(total_columns["input"], context_read),
        "fullPriceEquivalent": total_columns["input"] + total_columns["output"],
        "toolCalls": sum(bucket["toolCalls"] for bucket in stats.values()),
        "newInjectionBytes": sum(bucket["newInjectionBytes"] for bucket in stats.values()),
        "injectionByKind": dict(sorted(injection_by_kind.items())),
        "userMessageBytes": sum(injection_by_kind.values()),
        "toolResultBytes": (
            sum(bucket["newInjectionBytes"] for bucket in stats.values())
            - sum(injection_by_kind.values())
        ),
        "inherited": inherited,
        "aux": aux,
    }

    dedupe = {
        "assistant/message": dedupe_asst,
        "user/message": dedupe_user,
        "tool/call": dedupe_call,
        "tool/result": dedupe_result,
        "origin-missing": extra_asst["origin-missing"] + extra_user["origin-missing"] + extra_call["origin-missing"] + extra_result["origin-missing"],
        "ambiguous": extra_asst["ambiguous"] + extra_user["ambiguous"] + extra_call["ambiguous"] + extra_result["ambiguous"],
        "same-session-duplicates": extra_asst["same-session-duplicates"] + extra_user["same-session-duplicates"] + extra_call["same-session-duplicates"] + extra_result["same-session-duplicates"],
        "parent-unknown": chain["counts"]["parentUnknown"],
        "cycle": chain["counts"]["cycle"],
        "cycle-sessions": chain["counts"]["cycleSessions"],
    }

    skipped = [
        {
            "sessionId": record["sessionId"],
            "path": record["path"],
            "status": record["status"],
            "reason": record["reason"],
            "rowsSeen": record["rowsSeen"],
            "rowsIncluded": record["rowsIncluded"],
        }
        for record in records
        if record["status"] != "ok"
    ]

    scope_sessions_dirs = [
        _display_path(d, home) if Path(d).is_absolute() else str(d) for d in (scope_dirs or [])
    ]
    ledger = {
        "schema": SCHEMA,
        "scope": {
            "repo": dsh_source.normalize(str(repo.resolve())),
            "home": str(home.resolve()),
            "sessionsDirs": scope_sessions_dirs,
            "sessionFilter": list(session_filter) if session_filter else None,
            "caliberVersion": SCHEMA,
            "discovery": discovery,
        },
        "cutoff": {"untilMs": int(until_ms), "untilIso": until_iso},
        "parser": {
            "script": "context_cost_ledger.py",
            "version": SCRIPT_VERSION,
            "python": "%d.%d.%d" % sys.version_info[:3],
            "decoder": log.decoder_info(),
        },
        "generatedAt": datetime.now().astimezone().isoformat(timespec="milliseconds"),
        "elapsedMs": int((time.time() - started) * 1000),
        "sources": records,
        "skipped": skipped,
        "totals": totals,
        "dedupe": dedupe,
        "warnings": {key: warnings.get(key, 0) for key in WARNING_KEYS},
        "perSession": per_session,
        "perTurn": per_turn,
        "perStep": per_step,
    }
    ledger["digest"] = canonical_digest(ledger)
    return ledger


def digest_payload(ledger):
    """摘要覆盖面：schema + 去绝对 home 的 scope + cutoffMs + sources 身份集合 +
    totals + dedupe + perSession/perTurn/perStep。

    `generatedAt` / 路径 / 耗时 / 源 size/hash/mtime 刻意不进摘要：活动日志一追加
    这些就变，会把 append-only 增长误判成解析错误。sessionFilter 与会话目录名保留
    （它们是口径身份，不含绝对 home）。
    """
    scope = ledger.get("scope") or {}
    sources = [
        {
            "sessionId": source.get("sessionId"),
            "version": source.get("version"),
            "rowsIncluded": source.get("rowsIncluded"),
        }
        for source in ledger.get("sources") or []
        if source.get("rowsIncluded")
    ]
    sources.sort(key=lambda item: (str(item["sessionId"]), str(item["version"])))
    return {
        "schema": ledger.get("schema"),
        "scope": {
            "caliberVersion": scope.get("caliberVersion"),
            "sessionsDirs": sorted(Path(str(d)).name for d in (scope.get("sessionsDirs") or [])),
            "sessionFilter": sorted(str(x) for x in (scope.get("sessionFilter") or [])),
        },
        "cutoffMs": (ledger.get("cutoff") or {}).get("untilMs"),
        "sources": sources,
        "totals": ledger.get("totals"),
        "dedupe": ledger.get("dedupe"),
        "perSession": ledger.get("perSession"),
        "perTurn": ledger.get("perTurn"),
        "perStep": ledger.get("perStep"),
    }


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_digest(ledger):
    return hashlib.sha256(canonical_json(digest_payload(ledger)).encode("utf-8")).hexdigest()


def _write_ledger(path, ledger):
    """临时文件 + 原子 rename；父目录自动创建。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".context-cost-ledger-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(ledger, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


# ---------------------------------------------------------------------------
# verify
# ---------------------------------------------------------------------------

def verify_ledger(path):
    """只读 ledger 重放；返回 (exit_code, result dict)。"""
    ledger_path = Path(path)
    if not ledger_path.is_file():
        return EXIT_UNAVAILABLE, {
            "verify": "unavailable", "reason": "ledger-missing",
            "ledger": str(ledger_path),
        }
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return EXIT_UNAVAILABLE, {
            "verify": "unavailable", "reason": "ledger-unreadable: %s" % exc,
            "ledger": str(ledger_path),
        }
    required = ("schema", "scope", "cutoff", "sources", "digest")
    if not all(key in ledger for key in required):
        return EXIT_UNAVAILABLE, {
            "verify": "unavailable", "reason": "ledger-schema-missing",
            "ledger": str(ledger_path),
        }
    recorded = ledger.get("digest")
    local = canonical_digest(ledger)
    if local != recorded:
        return EXIT_MISMATCH, {
            "verify": "mismatch", "reason": "ledger-digest-mismatch",
            "ledger": str(ledger_path),
            "recordedDigest": recorded, "recomputedDigest": local,
            "driftSources": [],
        }
    home = ledger["scope"].get("home")
    if not home:
        return EXIT_UNAVAILABLE, {
            "verify": "unavailable", "reason": "ledger-home-missing",
            "ledger": str(ledger_path),
        }
    specs, missing = _specs_from_recorded(ledger.get("sources") or [], home)
    if missing or not specs:
        return EXIT_UNAVAILABLE, {
            "verify": "unavailable", "reason": "source-missing",
            "ledger": str(ledger_path), "missingSources": missing,
            "driftSources": [],
        }
    scope = ledger["scope"]
    try:
        replay = build_ledger(
            Path(scope.get("repo") or "."), Path(home),
            int(ledger["cutoff"]["untilMs"]), ledger["cutoff"].get("untilIso"),
            sessions_dirs=None,
            session_filter=scope.get("sessionFilter"),
            source_specs=specs,
            scope_dirs=scope.get("sessionsDirs"),
            discovery="ledger-replay",
        )
    except log.DecoderUnavailable as exc:
        return EXIT_DECODER, {
            "verify": "decoder-unavailable", "reason": str(exc),
            "ledger": str(ledger_path),
        }
    drift = []
    for source in ledger.get("sources") or []:
        p = _resolve_display(source.get("path", ""), home)
        if not p.is_file():
            continue
        now_identity = log.source_identity(p)
        changed = [key for key in ("sizeBytes", "sha256", "mtimeNs")
                   if now_identity.get(key) != source.get(key)]
        if changed:
            drift.append({
                "sessionId": source.get("sessionId"),
                "path": source.get("path"),
                "changed": changed,
                "sizeBefore": source.get("sizeBytes"),
                "sizeAfter": now_identity.get("sizeBytes"),
                "sha256Before": source.get("sha256"),
                "sha256After": now_identity.get("sha256"),
            })
    recomputed = replay["digest"]
    if recomputed != recorded:
        return EXIT_MISMATCH, {
            "verify": "mismatch", "reason": "replay-digest-mismatch",
            "ledger": str(ledger_path),
            "recordedDigest": recorded, "recomputedDigest": recomputed,
            "driftSources": drift,
        }
    return EXIT_OK, {
        "verify": "verified",
        "ledger": str(ledger_path),
        "recordedDigest": recorded, "recomputedDigest": recomputed,
        "sources": len(ledger.get("sources") or []),
        "driftSources": drift,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parser():
    parser = argparse.ArgumentParser(
        description="DSH 会话上下文成本账只读派生 / 复算校验（change derive-context-cost-ledger）",
    )
    parser.add_argument("--repo", default=".", help="项目根（默认当前目录）；用于会话目录发现")
    parser.add_argument("--home", default=None, help="DSH 根（默认 DSH_HOME 或 ~/.dsh）")
    parser.add_argument("--sessions-dir", action="append", default=None, metavar="DIR",
                        help="显式项目会话目录（可重复）；不给时用 project_session_dirs")
    parser.add_argument("--session", action="append", default=None, metavar="ID",
                        help="只读指定会话（可重复；完整 id 精确匹配，否则前缀匹配）")
    parser.add_argument("--until", default=None, metavar="ISO8601|MS",
                        help="事件时间上界：ISO 8601 或 epoch 毫秒；默认运行时刻")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", default=None, metavar="FILE",
                       help="写 ledger JSON（父目录自动创建；已存在须 --force）")
    group.add_argument("--verify", default=None, metavar="LEDGER",
                       help="只读 ledger 重放校验：verified 0 / mismatch 1 / unavailable 5")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的 --out 文件")
    parser.add_argument("--strict", action="store_true",
                        help="有跳过源或无源时退出 3（V0 基线必用）")
    return parser


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = _parser()
    args = parser.parse_args(argv)

    if args.verify:
        code, result = verify_ledger(args.verify)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return code

    try:
        until_ms, until_iso = _parse_until(args.until)
    except ValueError as exc:
        parser.error("--until 无法解析：%s" % exc)

    try:
        home = dsh_source.dsh_home(args.home)
        repo = Path(args.repo).resolve()
        ledger = build_ledger(
            repo, home, until_ms, until_iso,
            sessions_dirs=[str(Path(p).resolve()) for p in (args.sessions_dir or [])] or None,
            session_filter=args.session,
        )
    except log.DecoderUnavailable as exc:
        print(json.dumps({"error": "decoder-unavailable", "detail": str(exc)},
                         ensure_ascii=False, sort_keys=True))
        return EXIT_DECODER

    if args.strict and (not ledger["sources"] or ledger["skipped"]):
        print(json.dumps({
            "status": "strict-rejected",
            "reason": "no-sources" if not ledger["sources"] else "skipped-sources",
            "sources": len(ledger["sources"]),
            "skipped": ledger["skipped"],
        }, ensure_ascii=False, sort_keys=True, indent=2))
        return EXIT_STRICT

    if args.out:
        out = Path(args.out)
        if out.exists() and not args.force:
            print(json.dumps({"error": "out-exists", "out": str(out),
                              "hint": "use --force to overwrite"}, ensure_ascii=False))
            return EXIT_USAGE
        _write_ledger(out, ledger)
        print(json.dumps({
            "out": str(out),
            "digest": ledger["digest"],
            "sources": len(ledger["sources"]),
            "skipped": len(ledger["skipped"]),
            "totals": {
                "calls": ledger["totals"]["calls"],
                "contextRead": ledger["totals"]["contextRead"],
                "missRatio": ledger["totals"]["missRatio"],
                "newInjectionBytes": ledger["totals"]["newInjectionBytes"],
            },
        }, ensure_ascii=False, sort_keys=True, indent=2))
        return EXIT_OK

    print(json.dumps(ledger, ensure_ascii=False, sort_keys=True, indent=2))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
