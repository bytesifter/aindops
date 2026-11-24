#!/usr/bin/env python3
"""data_plane —— 盘点数据面三态与拒判原因码（共享常量，单一权威）

职责：把盘点各源的原始 source 字符串映射为三态（`ok` / `degraded:<reason>` /
`unobserved:<reason>`），并给出处置侧消费的判定与原因码。本模块**只做映射**，
不做任何 I/O；三态语义与依赖矩阵的唯一权威是 change
`fix-governance-dataplane-failopen/design.md` §D4 / §D5。

三态取值：
  - `ok`：源可得且可信；
  - `degraded:<reason>`：源可得但结果不可信（解析失败 / 失败回退 / 归属折叠）；
  - `unobserved:<reason>`：源按场景未观测（非宿主 / 项目未声明），不构成「空集是事实」。

铁律（design §D4）：结论依赖的源非 `ok` 时，处置侧 [禁止] 出清理结论，只能拒判。
"""

STATUS_OK = "ok"
STATUS_DEGRADED = "degraded"
STATUS_UNOBSERVED = "unobserved"
LEGACY_INPUT = "degraded:legacy-input"

# 每个源的「可信用」取值（其余一律降级 / 未观测，见 `source_status`）
_OK_SOURCES = {
    "changes": ("cli",),
    "sessions": ("dsh", "db", "api", "cli"),
    "target_branches": ("observed",),
    "stashes": ("git", "observed"),
    "worktrees": ("git", "db"),
}

# 处置判定依赖的源（其余源只入报告，不参与处置拒判）
_DECISION_KEYS = ("changes", "sessions", "attribution")


def source_status(key, source):
    """把既有 source 字符串映射为数据面三态。"""
    if not source:
        return "degraded:missing"
    source = str(source)
    if source == STATUS_OK:
        return STATUS_OK
    if source.startswith("degraded:") or source.startswith("unobserved:"):
        return source
    if source.startswith("skipped:") or source.startswith("unobserved"):
        return "unobserved:" + source.split(":", 1)[-1]
    if source in _OK_SOURCES.get(key, ()):
        return STATUS_OK
    # 解析失败 / 失败回退（unresolved / cli-failed / api+cli-failed / dsh-failed ...）
    return "degraded:" + source


def _worst_status(values):
    """多子源聚合：`unobserved` > `degraded` > `ok`（部分可见即降级，fail-closed）。"""
    rank = {"unobserved": 2, "degraded": 1, "ok": 0}
    worst = "ok"
    for value in values:
        base = str(value).split(":", 1)[0]
        if rank.get(base, 1) > rank.get(worst.split(":", 1)[0], 0):
            worst = value
    return worst


def build(changes_source=None, sessions_source=None, attribution=None,
          target_branches_source=None, stashes_source=None, worktrees_source=None):
    """组装盘点 `data_plane` 字段（逐源三态 + 原文 reason）。

    `stashes_source` 可为对象 `{local, target}`（F-158 双源）；此时面状态取子源最差态，
    reason 记两源原值。
    """
    raw = {
        "changes": changes_source,
        "sessions": sessions_source,
        "attribution": attribution,
        "target_branches": target_branches_source,
        "stashes": stashes_source,
        "worktrees": worktrees_source,
    }
    out = {}
    for key, value in raw.items():
        if value is None:
            continue
        if key == "stashes" and isinstance(value, dict):
            subs = {k: source_status("stashes", v) for k, v in value.items()}
            out[key] = {
                "status": _worst_status(subs.values()),
                "reason": "; ".join(f"{k}={v}" for k, v in sorted(value.items())),
            }
            continue
        status = source_status(key, value) if key != "attribution" else _attribution_status(value)
        out[key] = {"status": status, "reason": str(value)}
    return out


def _attribution_status(value):
    """会话归属三态：`ok` / `partial:<n>` / `degraded:<reason>`（partial 视同降级）。"""
    if not value:
        return "degraded:missing"
    value = str(value)
    if value == STATUS_OK:
        return STATUS_OK
    if value.startswith("partial:") or value.startswith("degraded:") or value.startswith("unobserved:"):
        return value
    return "degraded:" + value


def statuses(inventory):
    """从盘点 JSON 读三态；缺 `data_plane` 一律按 `degraded:legacy-input`（默认拒判）。"""
    dp = inventory.get("data_plane") if isinstance(inventory, dict) else None
    if not isinstance(dp, dict) or not dp:
        return {key: LEGACY_INPUT for key in _DECISION_KEYS}
    out = {}
    for key in _DECISION_KEYS:
        entry = dp.get(key)
        if isinstance(entry, dict):
            out[key] = entry.get("status") or "degraded:missing"
        else:
            out[key] = "degraded:missing"
    return out


def allow(inventory):
    """处置侧判据：返回 (changes_ok, sessions_ok, reasons)。

    `sessions_ok` 同时要求 `sessions` 与 `attribution` 可信（design §D3：partial 视同降级）。
    `reasons` 形如 `changes=degraded:...`，供对象 reason 与门禁原因码共用。
    """
    st = statuses(inventory)
    reasons = []
    changes_ok = st["changes"] == STATUS_OK
    if not changes_ok:
        reasons.append("changes=" + st["changes"])
    if st["sessions"] != STATUS_OK:
        reasons.append("sessions=" + st["sessions"])
    if st["attribution"] != STATUS_OK:
        reasons.append("attribution=" + st["attribution"])
    sessions_ok = st["sessions"] == STATUS_OK and st["attribution"] == STATUS_OK
    return changes_ok, sessions_ok, reasons


def changes_code(status):
    """change 门控的原因码（classify 与门禁共用，避免两处措辞漂移）。"""
    return "changes_undecidable:" + str(status)


def describe(inventory):
    """报告用单行描述：`changes=<三态> · sessions=<三态> · attribution=<三态>`。"""
    st = statuses(inventory)
    return " · ".join(f"{key}={st[key]}" for key in _DECISION_KEYS)
