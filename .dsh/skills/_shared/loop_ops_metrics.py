#!/usr/bin/env python3
"""loop_ops_metrics —— 运营环观测面 V0：四类指标只读派生（change derive-loop-ops-metrics）

单一只读入口，派生四段固定键：
  - `skill_hits`：DSH 会话日志里的 skill 命中（只计顶层会话、按最后一条
    `session/end-seed` 去重；全部解码经 `dsh_session_log`，[禁止] 本脚本内直接导入
    zstd 后端或实现第二套解码）；
  - `carriers`：迭代载体——dispatch 最早时点锚的新开序列 + 当前在途快照
    （复用 `worktree_inventory.py --json` 全量，不消费摘要层）；
  - `changes`：openspec change 的 `created` 新开、归档目录名归档日、created→archived 周期；
  - `ledger`：台账日序列 / lead time / grade / 迁移批次（复用
    `ledger.ledger_timeseries`，不复制 JSONL 解析）。

只读边界：不写仓库、不调用宿主 CLI、不把会话正文或 token 字段写入输出。缺失依赖
逐段降级记因（`status=skipped` + `reasons`，计数置 `null`），[禁止] 把缺失读成 0。
`meta` 记 repo / home / 项目主工作树 / 窗口 / as_of / 来源 / 原因 / 运行时版本。

用法:
    python loop_ops_metrics.py [--repo <路径>] [--home <DSH 根>]
        [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--json]
退出码：0 = 成功（含部分降级）；2 = 致命仓库错误 / 参数错误。
"""

import argparse
import json
import math
import platform
import re
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

SHARED_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SHARED_DIR))
sys.path.insert(0, str(SHARED_DIR / "scripts" / "ledger"))

import ledger as ledger_engine  # noqa: E402
import iteration_metrics  # noqa: E402

try:  # D-44 只读读取面（实施前置）
    import dsh_session_log as session_log  # noqa: E402
    import dsh_source  # noqa: E402

    _READER_IMPORT_ERROR = None
except ImportError as _exc:  # pragma: no cover - 仅在 D-44 读取器缺失时命中
    session_log = None
    dsh_source = None
    _READER_IMPORT_ERROR = str(_exc)

try:  # 归档态口径（workspace.json 的 archivedSessionIds）
    import dsh_sessions  # noqa: E402
except ImportError:  # pragma: no cover
    dsh_sessions = None

SCHEMA = "loop-ops-metrics/v1"
CALIBER_VERSION = "v0.1"
DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})$")
CREATED_RE = re.compile(r"^created:\s*['\"]?(\d{4}-\d{2}-\d{2})['\"]?", re.M)
INVENTORY_TIMEOUT = 120
FEATURE_PREFIX = "feature/"
TIMESERIES_TYPES = ("register", "grade", "dispatch", "close", "reject", "retype")


class FatalRepoError(RuntimeError):
    """致命仓库错误（CLI 退出码 2）。"""


try:
    from zoneinfo import ZoneInfo

    _TZ = ZoneInfo("Asia/Shanghai")
    _TZ_NAME = "Asia/Shanghai"
except Exception:  # pragma: no cover - 无 tzdata 的宿主
    _TZ = timezone(timedelta(hours=8))
    _TZ_NAME = "UTC+08:00"


# ---------------------------------------------------------------------------
# 通用小工具（日期 / 百分位 / 路径）
# ---------------------------------------------------------------------------


def _parse_day(text, name: str):
    if text is None or str(text).strip() == "":
        return None
    value = str(text).strip()
    if not DATE_RE.match(value):
        raise ValueError(f"{name} 须为 YYYY-MM-DD：{text}")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} 非法日期：{text}（{exc}）")
    return value


def _day_add(day: str, amount: int) -> str:
    return (date.fromisoformat(day) + timedelta(days=amount)).isoformat()


def _in_window(day, since, until) -> bool:
    if not day:
        return False
    return (since is None or day >= since) and (until is None or day <= until)


def _ms_day(ms):
    if not isinstance(ms, (int, float)) or isinstance(ms, bool):
        return None
    try:
        return datetime.fromtimestamp(ms / 1000.0, tz=_TZ).date().isoformat()
    except (OverflowError, OSError, ValueError):
        return None


def _ms_iso(ms):
    if not isinstance(ms, (int, float)) or isinstance(ms, bool):
        return None
    try:
        return datetime.fromtimestamp(ms / 1000.0, tz=_TZ).isoformat(timespec="seconds")
    except (OverflowError, OSError, ValueError):
        return None


def _ts_day(ts):
    text = str(ts or "")
    if len(text) >= 10 and DATE_RE.match(text[:10]):
        return text[:10]
    return None


def _percentile(values, ratio):
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(ratio * len(ordered)))
    return ordered[min(rank - 1, len(ordered) - 1)]


def _median(values):
    if not values:
        return None
    import statistics

    result = statistics.median(values)
    return int(result) if float(result).is_integer() else result


def _norm_session_ref(value):
    """会话 id 归一：剥 `session-` 前缀（与 `dsh_source.UUID_RE` 同口径）。"""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if text.startswith("session-") and len(text) > len("session-"):
        return text[len("session-"):]
    return text


def _norm(path) -> str:
    return str(path).replace("\\", "/")


def _sort_counter(counter: Counter) -> dict:
    return {key: counter[key] for key in sorted(counter)}


def resolve_project_root(repo) -> Path:
    """任意 worktree 根 -> 主工作树根（`git rev-parse --git-common-dir` 的父目录）。

    DSH 会话目录与 `worktree_inventory` 都以主工作树为项目锚；从 feature worktree
    运行时须先解析，否则会话面会误报 `no-session-root`、载体面会把 master 误判为在途。
    非 git / 解析失败时回退入参路径（不臆断）。
    """
    repo = Path(repo)
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--git-common-dir"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return repo
    text = (proc.stdout or "").strip()
    if proc.returncode != 0 or not text:
        return repo
    common = Path(text)
    if not common.is_absolute():
        common = (repo / common).resolve()
    return common.parent if common.name == ".git" else common


# ---------------------------------------------------------------------------
# change 面（D3）：created 新开 + 归档目录名归档日 + created→archived 周期
# ---------------------------------------------------------------------------


def _read_created(change_dir: Path):
    """读 `.openspec.yaml` 的 created；返回 (YYYY-MM-DD, 原因)。"""
    config = Path(change_dir) / ".openspec.yaml"
    if not config.is_file():
        return None, "missing-openspec-yaml"
    try:
        text = config.read_text(encoding="utf-8")
    except OSError as exc:
        return None, f"unreadable-openspec-yaml:{exc}"
    match = CREATED_RE.search(text)
    if not match:
        return None, "missing-created"
    value = match.group(1)
    try:
        date.fromisoformat(value)
    except ValueError:
        return None, f"invalid-created:{value}"
    return value, None


def collect_changes(repo, since_day=None, until_day=None):
    """change 面：返回 (section, created_by_name)。目录不可读时 section 为 unavailable。"""
    changes_dir = Path(repo) / "openspec" / "changes"
    reasons: list[str] = []
    if not changes_dir.is_dir():
        return (
            {
                "status": "unavailable",
                "active_total": None,
                "archived_total": None,
                "created_parsed": None,
                "created_missing": None,
                "archive_date_parsed": None,
                "archive_date_missing": None,
                "new_per_day": None,
                "new_total_in_window": None,
                "archived_per_day": None,
                "archived_in_window": None,
                "cycle_days": None,
                "reasons": ["no-openspec-changes"],
            },
            {},
        )
    active_dirs = [
        child for child in sorted(changes_dir.iterdir())
        if child.is_dir() and child.name != "archive"
    ]
    archive_dir = changes_dir / "archive"
    archive_dirs = [
        child for child in sorted(archive_dir.iterdir()) if child.is_dir()
    ] if archive_dir.is_dir() else []
    if not archive_dir.is_dir():
        reasons.append("archive-missing")
    # 复用 iteration_metrics 的归档日期口径（唯一实现），不在本脚本重复解析目录名
    archive_dates = {
        name: day for day, name in iteration_metrics.archive_entries(repo)
    }

    entries = []
    for child in active_dirs:
        created, reason = _read_created(child)
        if reason:
            reasons.append(f"active:{child.name}:{reason}")
        entries.append({"name": child.name, "kind": "active", "created": created, "archived": None})
    for child in archive_dirs:
        archived = archive_dates.get(child.name)
        if not archived:
            reasons.append(f"archive-date-unparsed:{child.name}")
        name = child.name[11:] if archived and len(child.name) > 11 else child.name
        created, reason = _read_created(child)
        if reason:
            reasons.append(f"archive:{child.name}:{reason}")
        entries.append({"name": name, "kind": "archive", "created": created, "archived": archived})

    created_by_name = {
        entry["name"]: entry["created"] for entry in entries if entry["created"]
    }
    new_counter = Counter(
        entry["created"] for entry in entries
        if _in_window(entry["created"], since_day, until_day)
    )
    archived_counter = Counter(
        entry["archived"] for entry in entries
        if entry["kind"] == "archive" and _in_window(entry["archived"], since_day, until_day)
    )
    deltas: list[int] = []
    for entry in entries:
        if entry["kind"] != "archive" or not entry["created"] or not entry["archived"]:
            continue
        delta = (date.fromisoformat(entry["archived"]) - date.fromisoformat(entry["created"])).days
        if delta < 0:
            reasons.append(f"negative-cycle:{entry['name']}:{delta}")
            continue
        deltas.append(delta)

    section = {
        "status": "ok" if not reasons else "partial",
        "active_total": len(active_dirs),
        "archived_total": len(archive_dirs),
        "created_parsed": sum(1 for entry in entries if entry["created"]),
        "created_missing": sum(1 for entry in entries if not entry["created"]),
        "archive_date_parsed": sum(
            1 for entry in entries if entry["kind"] == "archive" and entry["archived"]
        ),
        "archive_date_missing": sum(
            1 for entry in entries if entry["kind"] == "archive" and not entry["archived"]
        ),
        "new_per_day": [
            {"date": day, "count": count} for day, count in sorted(new_counter.items())
        ],
        "new_total_in_window": sum(new_counter.values()),
        "archived_per_day": [
            {"date": day, "count": count} for day, count in sorted(archived_counter.items())
        ],
        "archived_in_window": sum(archived_counter.values()),
        "cycle_days": {
            "pairs": len(deltas),
            "median": _median(deltas),
            "p90": _percentile(deltas, 0.9),
            "max": max(deltas) if deltas else None,
            "min": min(deltas) if deltas else None,
            "same_day": sum(1 for delta in deltas if delta == 0),
        },
        "reasons": sorted(dict.fromkeys(reasons)),
    }
    return section, created_by_name


# ---------------------------------------------------------------------------
# 载体面（D2）：dispatch 最早时点为锚 + 当前在途快照（snapshot_only）
# ---------------------------------------------------------------------------


def collect_dispatch_anchors(repo):
    """台账事件流中同一 change 的最早 dispatch 时点 -> {change: YYYY-MM-DD}。

    复用 `ledger._iter_event_lines`（唯一 JSONL 解析实现），迁移批次事件不计。
    返回 (anchors, undated_count, max_ts)。
    """
    earliest: dict[str, str] = {}
    undated = 0
    max_ts = None
    for _path, _lineno, event in ledger_engine._iter_event_lines(Path(repo)):
        if event is None:
            continue
        ts = str(event.get("ts") or "")
        if max_ts is None or ts > max_ts:
            max_ts = ts
        if event.get("type") != "dispatch":
            continue
        if event.get("actor") == ledger_engine.MIGRATION_ACTOR:
            continue
        change = str((event.get("payload") or {}).get("change") or "").strip()
        if not change:
            continue
        day = _ts_day(ts)
        if day is None:
            undated += 1
            continue
        if change not in earliest or day < earliest[change]:
            earliest[change] = day
    return earliest, undated, max_ts


def build_anchor_table(dispatch_anchors: dict, created_by_name: dict, since_day, until_day):
    """锚表（dispatch 优先、created 回退、都无记 unobserved）与新开日序列。"""
    universe = sorted(set(dispatch_anchors) | set(created_by_name))
    rows = {}
    by_kind = Counter()
    per_day = Counter()
    for change in universe:
        if change in dispatch_anchors:
            kind, day = "dispatch", dispatch_anchors[change]
        elif change in created_by_name:
            kind, day = "change-created", created_by_name[change]
        else:  # pragma: no cover - 并集定义下不可达
            kind, day = "unobserved", None
        by_kind[kind] += 1
        rows[change] = {"kind": kind, "date": day}
        if _in_window(day, since_day, until_day):
            per_day[day] += 1
    return rows, {
        "changes_total": len(universe),
        "dispatch": by_kind["dispatch"],
        "change-created": by_kind["change-created"],
        "unobserved": by_kind["unobserved"],
        "coverage": {
            "anchored": by_kind["dispatch"] + by_kind["change-created"],
            "total": len(universe),
        },
        "new_per_day": [
            {"date": day, "count": count} for day, count in sorted(per_day.items())
        ],
        "new_total_in_window": sum(per_day.values()),
    }


def load_inventory(master_root):
    """调用 `worktree_inventory.py --json` 取全量盘点（不消费摘要层）。"""
    script = SHARED_DIR / "worktree_inventory.py"
    if not script.is_file():
        raise RuntimeError("inventory-script-missing")
    try:
        proc = subprocess.run(
            [
                sys.executable,
                str(script),
                "--project",
                "",
                "--master-dir",
                str(master_root),
                "--json",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=INVENTORY_TIMEOUT,
            cwd=str(master_root),
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"inventory-timeout:{INVENTORY_TIMEOUT}s")
    except OSError as exc:
        raise RuntimeError(f"inventory-spawn-error:{exc}")
    if proc.returncode != 0:
        tail = (proc.stderr or "").strip().splitlines()
        raise RuntimeError(f"inventory-rc:{proc.returncode}:{(tail[-1] if tail else '')[:200]}")
    text = (proc.stdout or "").strip()
    if not text:
        raise RuntimeError("inventory-empty-stdout")
    try:
        data = json.loads(text)
    except ValueError as exc:
        raise RuntimeError(f"inventory-invalid-json:{exc}")
    if not isinstance(data, dict):
        raise RuntimeError("inventory-not-object")
    return data


def _inventory_in_flight(inventory: dict) -> dict:
    """盘点 JSON -> 在途对象（非 master worktree ∪ merged_to_master=false 的 feature 分支）。

    按分支名去重：同一分支既有 worktree 记录又有分支记录只计一次（worktree 形态优先）。
    """
    items: dict[str, dict] = {}
    worktrees = inventory.get("git_worktrees")
    branches = inventory.get("feature_branches")
    if not isinstance(worktrees, list) or not isinstance(branches, list):
        raise RuntimeError("inventory-partial:git_worktrees/feature_branches")
    for row in worktrees:
        if not isinstance(row, dict) or row.get("is_master"):
            continue
        directory = row.get("directory")
        if not directory:
            continue
        branch = str(row.get("branch") or "").strip()
        key = branch or f"dir:{directory}"
        items[key] = {
            "id": branch or directory,
            "branch": branch or None,
            "directory": directory,
            "source": "worktree",
            "detached": bool(row.get("detached")),
            "merged_to_master": row.get("merged_to_master"),
        }
    for row in branches:
        if not isinstance(row, dict):
            continue
        name = str(row.get("name") or "").strip()
        if not name or row.get("merged_to_master") is not False or name in items:
            continue
        items[name] = {
            "id": name,
            "branch": name,
            "directory": None,
            "source": "branch",
            "detached": False,
            "merged_to_master": False,
        }
    return items


def _fallback_in_flight(master_root):
    """盘点不可用时的退化面：仅 `.agents/worktrees/*` 目录存在性（不把降级读成 0）。"""
    worktrees_root = Path(master_root) / ".agents" / "worktrees"
    if not worktrees_root.is_dir():
        return None
    items: dict[str, dict] = {}
    for child in sorted(worktrees_root.iterdir()):
        if not child.is_dir():
            continue
        directory = _norm(child)
        items[f"dir:{directory}"] = {
            "id": child.name,
            "branch": None,
            "directory": directory,
            "source": "fallback-dir",
            "detached": False,
            "merged_to_master": None,
        }
    return items


def _carrier_change_name(branch):
    if not branch:
        return None
    return branch[len(FEATURE_PREFIX):] if branch.startswith(FEATURE_PREFIX) else branch


def collect_carriers(
    master_root,
    anchor_rows,
    anchor_summary,
    since_day,
    until_day,
    today,
    inventory_loader=load_inventory,
    dispatch_undated=0,
):
    """载体面：每日新开（锚表）+ 当前在途快照与在途时长。"""
    reasons: list[str] = []
    if dispatch_undated:
        reasons.append(f"undated-dispatch:{dispatch_undated}")
    source = "worktree_inventory --json"
    items = None
    try:
        inventory = inventory_loader(master_root)
        items = _inventory_in_flight(inventory)
        if not items and not (Path(master_root) / ".git").exists():
            # 非 git 仓库时盘点引擎会静默返回空 worktree 列表——这是未观测，不是 0
            raise RuntimeError("inventory-not-git-repo")
    except Exception as exc:  # 盘点面任何失败都只降级，不吞成 0
        reasons.append(f"inventory-degraded:{exc}")
        items = _fallback_in_flight(master_root)
        source = "fallback-dir" if items is not None else "unavailable"

    snapshot_rows = []
    anchored = 0
    unanchored = 0
    merged_present = 0
    ages: list[int] = []
    if items is not None:
        for key in sorted(items):
            item = dict(items[key])
            change = _carrier_change_name(item.get("branch"))
            anchor = anchor_rows.get(change) if change else None
            if item.get("merged_to_master") is True:
                merged_present += 1
            if anchor and anchor.get("date"):
                anchor_kind = anchor["kind"]
                anchor_day = anchor["date"]
                age = (date.fromisoformat(today) - date.fromisoformat(anchor_day)).days
                anchored += 1
                ages.append(age)
            else:
                anchor_kind = "unobserved"
                anchor_day = None
                age = None
                unanchored += 1
                if not change:
                    reasons.append(f"unobserved-carrier:{item.get('id')}")
            snapshot_rows.append(
                {
                    "id": item.get("id"),
                    "branch": item.get("branch"),
                    "directory": item.get("directory"),
                    "source": item.get("source"),
                    "detached": item.get("detached"),
                    "merged_to_master": item.get("merged_to_master"),
                    "change": change,
                    "anchor": anchor_day,
                    "anchor_kind": anchor_kind,
                    "age_days": age,
                }
            )

    in_flight = {
        "total": len(items) if items is not None else None,
        "items": snapshot_rows,
        "anchored": anchored,
        "unanchored": unanchored,
        "merged_present": merged_present,
        "age_days": {
            "count": len(ages),
            "median": _median(ages),
            "p90": _percentile(ages, 0.9),
            "max": max(ages) if ages else None,
        },
    }
    anchor_summary = dict(anchor_summary)
    anchor_summary["in_flight_anchored"] = anchored
    anchor_summary["in_flight_unanchored"] = unanchored
    return {
        "snapshot_only": True,
        "snapshot_day": today,
        "new_per_day": anchor_summary.pop("new_per_day", []),
        "new_total_in_window": anchor_summary.pop("new_total_in_window", None),
        "anchors": anchor_summary,
        "in_flight": in_flight,
        "source": source,
        "reasons": sorted(dict.fromkeys(reasons)),
    }


# ---------------------------------------------------------------------------
# skill 命中面（D1）：只计顶层会话、按最后 session/end-seed 去重
# ---------------------------------------------------------------------------


def _session_home(home):
    if home is not None and str(home).strip():
        return Path(home)
    if dsh_source is not None:
        return dsh_source.dsh_home()
    return Path.home() / ".dsh"  # pragma: no cover


def _skill_catalog(repo):
    skills_dir = Path(repo) / "skills"
    if not skills_dir.is_dir():
        return None
    return sorted(
        child.name
        for child in skills_dir.iterdir()
        if child.is_dir() and child.name.startswith("aind-")
    )


def _skipped_skill_section(reason):
    return {
        "status": "skipped",
        "source": "dsh_session_log",
        "decoder": None,
        "session_dirs": 0,
        "sessions_total": None,
        "top_sessions": None,
        "subagent_sessions": None,
        "parented_sessions": None,
        "archived_excluded": None,
        "raw": None,
        "raw_top_level": None,
        "counted": None,
        "by_skill": None,
        "session_coverage": None,
        "zero_hit": None,
        "legacy_names": None,
        "forms": None,
        "excluded": None,
        "statuses": None,
        "hits": None,
        "chain": None,
        "max_event_time": None,
        "reasons": [reason],
    }


def collect_skill_hits(repo, master_root, home, since_day, until_day):
    """skill 命中面：全帧流式读取 + 顶层会话 + 最后 `session/end-seed` 边界去重。"""
    if session_log is None or dsh_source is None:
        return _skipped_skill_section(f"reader-unavailable:{_READER_IMPORT_ERROR}")
    try:
        decoder = session_log.decoder_info()
    except session_log.DecoderUnavailable:
        return _skipped_skill_section("zstd-unavailable")
    except Exception as exc:  # pragma: no cover - 后端初始化异常也照记因
        return _skipped_skill_section(f"zstd-unavailable:{exc}")

    home_path = _session_home(home)
    dirs, dir_reason = dsh_source.project_session_dirs(master_root, home=home_path)
    if not dirs:
        return _skipped_skill_section(dir_reason or "no-session-root")
    sources = session_log.discover_sources(dirs)
    if not sources:
        section = _skipped_skill_section("no-sessions")
        section.update(
            status="empty",
            session_dirs=len(dirs),
            sessions_total=0,
            top_sessions=0,
            subagent_sessions=0,
            parented_sessions=0,
            archived_excluded=0,
            raw=0,
            raw_top_level=0,
            counted=0,
            by_skill={},
            session_coverage={"denominator": 0, "numerator": 0, "ratio": None},
            zero_hit=_skill_catalog(repo) or [],
            legacy_names=[],
            forms={},
            excluded={},
            statuses={},
            hits=[],
        )
        return section

    archived_ids = None
    reasons: list[str] = []
    if dsh_sessions is not None:
        try:
            archived_ids = dsh_sessions.workspace_archive_ids(home_path)
        except Exception as exc:  # pragma: no cover - 归档态不可读只记因
            archived_ids = None
            reasons.append(f"archive-state-unreadable:{exc}")
    if archived_ids is None:
        reasons.append("archive-state-unavailable")

    cutoff_ms = None
    since_ms = None
    if until_day:
        until_dt = datetime.combine(
            date.fromisoformat(until_day) + timedelta(days=1), time.min, tzinfo=_TZ
        )
        cutoff_ms = int(until_dt.timestamp() * 1000) - 1
    if since_day:
        since_dt = datetime.combine(date.fromisoformat(since_day), time.min, tzinfo=_TZ)
        since_ms = int(since_dt.timestamp() * 1000)

    statuses = Counter()
    excluded = Counter()
    by_skill = Counter()
    forms = Counter()
    hits_out = []
    raw = 0
    raw_top_level = 0
    counted = 0
    denominator = 0
    numerator = 0
    top_sessions = 0
    subagent_sessions = 0
    parented_sessions = 0
    archived_excluded = 0
    max_event_ms = None
    parent_ids: dict[str, str | None] = {}
    identity_duplicates = 0

    def _in_window_ms(ms):
        if since_day is None and until_day is None:
            return True
        return _in_window(_ms_day(ms), since_day, until_day)

    for source in sources:
        path = source["path"]
        try:
            stream = session_log.iter_rows(path, cutoff_ms=cutoff_ms)
        except Exception as exc:  # pragma: no cover - 打开失败按源记因
            statuses["decode-error"] += 1
            excluded["read-errors"] += 1
            reasons.append(f"source-read-error:{source['sessionId']}:{exc}")
            continue
        is_subagent = bool(source.get("subagent"))
        hits = []
        seen_hit_ids: set[str] = set()
        has_user = False
        user_in_window = False
        last_seed = -1
        index = -1
        stream_max = None
        try:
            for row in stream:
                index += 1
                etype = row.get("type")
                row_time = row.get("time")
                if isinstance(row_time, (int, float)) and not isinstance(row_time, bool):
                    if stream_max is None or row_time > stream_max:
                        stream_max = row_time
                if etype == "session/end-seed":
                    last_seed = index
                    continue
                if etype != "user/message":
                    continue
                data = row.get("data")
                if isinstance(data, dict) and data:
                    has_user = True
                    if _in_window_ms(row_time):
                        user_in_window = True
                src = (data or {}).get("source") if isinstance(data, dict) else None
                if isinstance(src, dict) and src.get("kind") == "skill-invocation":
                    identity = session_log.row_identity(row) or {}
                    hit_id = identity.get("key")
                    if hit_id:
                        if hit_id in seen_hit_ids:
                            identity_duplicates += 1
                            continue
                        seen_hit_ids.add(hit_id)
                    hits.append(
                        {
                            "index": index,
                            "name": str(src.get("name") or ""),
                            "form": str(src.get("form") or ""),
                            "time": row_time,
                        }
                    )
        finally:
            stream.close()
        statuses[stream.status] += 1
        if stream_max is not None:
            max_event_ms = stream_max if max_event_ms is None else max(max_event_ms, stream_max)
        if stream.status in ("decode-error", "format-unknown"):
            excluded["read-errors"] += 1
        first_frame = stream.first_frame or {}
        parent = first_frame.get("parentSession")
        frame_id = _norm_session_ref(first_frame.get("id"))
        if frame_id:
            parent_ids[frame_id] = _norm_session_ref(parent)

        if is_subagent:
            subagent_sessions += 1
        elif parent:
            parented_sessions += 1
        if archived_ids is not None:
            # 子代理随父归档；本面只对顶层会话判归档态（dsh_sessions 口径）
            archived = (
                source["sessionId"] in archived_ids
                if not is_subagent
                else _norm_session_ref(parent) in archived_ids
            )
        else:
            archived = False
        if archived:
            archived_excluded += 1

        window_hits = [hit for hit in hits if _in_window_ms(hit["time"])]
        out_of_window = len(hits) - len(window_hits)
        if out_of_window:
            excluded["out-of-window-hits"] += out_of_window
        missing_time = sum(1 for hit in window_hits if _ms_day(hit["time"]) is None)
        if missing_time:
            excluded["time-missing-hits"] += missing_time
            window_hits = [hit for hit in window_hits if _ms_day(hit["time"]) is not None]
        raw += len(window_hits)
        if is_subagent:
            continue
        if parent:
            continue
        if archived:
            continue
        top_sessions += 1
        raw_top_level += len(window_hits)
        if not has_user:
            excluded["empty-session"] += 1
            continue
        if user_in_window:
            denominator += 1
        if last_seed < 0:
            excluded["no-seed-boundary"] += 1
            continue
        counted_hits = [hit for hit in window_hits if hit["index"] > last_seed]
        counted += len(counted_hits)
        if counted_hits:
            numerator += 1
        for hit in counted_hits:
            by_skill[hit["name"]] += 1
            forms[hit["form"]] += 1
            hits_out.append(
                {
                    "sessionId": source["sessionId"],
                    "skill": hit["name"],
                    "form": hit["form"],
                    "time": hit["time"],
                    "date": _ms_day(hit["time"]),
                }
            )

    hits_out.sort(
        key=lambda row: (
            row["time"] if isinstance(row["time"], (int, float)) else 0,
            row["sessionId"],
            row["skill"],
        )
    )
    if identity_duplicates:
        excluded["duplicate-hit-identity"] += identity_duplicates
    chain = session_log.session_chain(parent_ids)
    chain_status = Counter(entry["status"] for entry in chain["chains"].values())
    catalog = _skill_catalog(repo)
    zero_hit = None
    if catalog is not None:
        zero_hit = [name for name in catalog if name not in by_skill]
    legacy_names = sorted(name for name in by_skill if name.startswith("and-"))
    coverage_ratio = (numerator / denominator) if denominator else None
    reasons.sort()
    return {
        "status": "ok",
        "source": "dsh_session_log",
        "decoder": dict(decoder),
        "session_dirs": len(dirs),
        "sessions_total": len(sources),
        "top_sessions": top_sessions,
        "subagent_sessions": subagent_sessions,
        "parented_sessions": parented_sessions,
        "archived_excluded": archived_excluded,
        "raw": raw,
        "raw_top_level": raw_top_level,
        "counted": counted,
        "by_skill": _sort_counter(by_skill),
        "session_coverage": {
            "denominator": denominator,
            "numerator": numerator,
            "ratio": round(coverage_ratio, 4) if coverage_ratio is not None else None,
        },
        "zero_hit": zero_hit,
        "legacy_names": legacy_names,
        "forms": _sort_counter(forms),
        "excluded": _sort_counter(excluded),
        "statuses": _sort_counter(statuses),
        "hits": hits_out,
        "chain": {
            "sessions": len(parent_ids),
            "counts": chain["counts"],
            "status": _sort_counter(chain_status),
        },
        "max_event_time": _ms_iso(max_event_ms),
        "reasons": reasons,
    }


# ---------------------------------------------------------------------------
# 聚合（D5/D6）：meta + 四段固定键
# ---------------------------------------------------------------------------


def _as_of(ledger_max_ts, skill_max_iso):
    candidates = []
    if ledger_max_ts:
        try:
            candidates.append(datetime.fromisoformat(ledger_max_ts))
        except ValueError:
            pass
    if skill_max_iso:
        try:
            candidates.append(datetime.fromisoformat(skill_max_iso))
        except ValueError:
            pass
    if not candidates:
        return None
    latest = max(candidates)
    return latest.astimezone(_TZ).isoformat(timespec="seconds")


def build_metrics(repo, home=None, since=None, until=None, today=None,
                  inventory_loader=load_inventory):
    """派生四段指标（只读）。`repo` / `home` / `today` / loader 可注入供测试。"""
    repo_path = Path(repo)
    if not repo_path.exists() or not repo_path.is_dir():
        raise FatalRepoError(f"仓库目录不存在：{repo}")
    since_day = _parse_day(since, "since")
    until_day = _parse_day(until, "until")
    if since_day and until_day and since_day > until_day:
        raise ValueError(f"since 晚于 until：{since_day} .. {until_day}")
    repo_norm = _norm(repo_path.resolve())
    master_root = resolve_project_root(repo_path)
    master_norm = _norm(master_root.resolve())
    home_path = _session_home(home)
    home_norm = _norm(home_path.resolve()) if home_path.exists() else _norm(home_path)
    today_day = today or datetime.now(_TZ).date().isoformat()

    changes_section, created_by_name = collect_changes(repo_path, since_day, until_day)
    dispatch_anchors, dispatch_undated, ledger_max_ts = collect_dispatch_anchors(repo_path)
    anchor_rows, anchor_summary = build_anchor_table(
        dispatch_anchors, created_by_name, since_day, until_day
    )
    ledger_section = ledger_engine.ledger_timeseries(repo_path, since_day, until_day)
    carriers = collect_carriers(
        master_root,
        anchor_rows,
        anchor_summary,
        since_day,
        until_day,
        today_day,
        inventory_loader=inventory_loader,
        dispatch_undated=dispatch_undated,
    )
    skill_hits = collect_skill_hits(repo_path, master_root, home_path, since_day, until_day)

    reasons: list[str] = []
    reasons.extend(f"changes:{reason}" for reason in changes_section.get("reasons") or [])
    reasons.extend(f"carriers:{reason}" for reason in carriers.get("reasons") or [])
    reasons.extend(f"ledger:{reason}" for reason in ledger_section.get("reasons") or [])
    reasons.extend(f"skill_hits:{reason}" for reason in skill_hits.get("reasons") or [])
    decoder = skill_hits.get("decoder")
    meta = {
        "schema": SCHEMA,
        "engine": "loop_ops_metrics",
        "caliber_version": CALIBER_VERSION,
        "argv": list(sys.argv),
        "repo": repo_norm,
        "project_root": master_norm,
        "home": home_norm,
        "timezone": _TZ_NAME,
        "window": {"since": since_day, "until": until_day},
        "as_of": _as_of(ledger_max_ts, skill_hits.get("max_event_time")),
        "runtime": {
            "python": platform.python_version(),
            "zstandard": (decoder or {}).get("version") if decoder else None,
            "decoder": decoder,
        },
        "sources": {
            "changes": "openspec/changes (.openspec.yaml created + archive dir date)",
            "carriers": carriers.get("source"),
            "ledger": "dev-notes/ledger/events (ledger.ledger_timeseries)",
            "skill_hits": f"{skill_hits.get('status')}:dsh_session_log",
        },
        "counts": {
            "ledger_events": (ledger_section.get("coverage") or {}).get("events_total"),
            "session_files": skill_hits.get("sessions_total"),
            "change_dirs": (
                (changes_section.get("active_total") or 0)
                + (changes_section.get("archived_total") or 0)
                if changes_section.get("active_total") is not None else None
            ),
        },
        "reasons": sorted(dict.fromkeys(reasons)),
    }
    return {
        "meta": meta,
        "skill_hits": skill_hits,
        "carriers": carriers,
        "changes": changes_section,
        "ledger": ledger_section,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _summary(result) -> str:
    meta = result["meta"]
    skill = result["skill_hits"]
    carriers = result["carriers"]
    changes = result["changes"]
    ledger = result["ledger"]
    lines = [
        "运营指标（窗口 %s .. %s；as_of %s）"
        % (meta["window"]["since"] or "不限", meta["window"]["until"] or "不限", meta["as_of"] or "未知"),
        "skill_hits：%s（raw=%s / counted=%s / 覆盖 %s）"
        % (
            skill["status"],
            skill["raw"],
            skill["counted"],
            (
                "%s/%s" % (skill["session_coverage"]["numerator"], skill["session_coverage"]["denominator"])
                if skill["session_coverage"] else "不可用"
            ),
        ),
        "carriers：在途 %s（anchored=%s / unanchored=%s，snapshot=%s）"
        % (
            carriers["in_flight"]["total"],
            carriers["in_flight"]["anchored"],
            carriers["in_flight"]["unanchored"],
            carriers["snapshot_day"],
        ),
        "changes：活动 %s / 归档 %s；窗口内新开 %s / 归档 %s"
        % (
            changes["active_total"],
            changes["archived_total"],
            changes["new_total_in_window"],
            changes["archived_in_window"],
        ),
        "ledger：%s；lead time 可用 %s/%s"
        % (
            ledger["status"],
            (ledger.get("lead_time") or {}).get("pairs_usable"),
            (ledger.get("lead_time") or {}).get("closes_total"),
        ),
    ]
    if meta["reasons"]:
        lines.append("降级 / 记因：")
        lines.extend("  - %s" % reason for reason in meta["reasons"])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="运营环观测面 V0：四类指标只读派生")
    parser.add_argument("--repo", default=".", help="仓库根（默认当前目录；feature worktree 自动解析主工作树锚）")
    parser.add_argument("--home", default=None, help="DSH 根（默认 DSH_HOME 或 ~/.dsh）")
    parser.add_argument("--since", default=None, help="窗口起（含，YYYY-MM-DD）")
    parser.add_argument("--until", default=None, help="窗口止（含，YYYY-MM-DD）")
    parser.add_argument("--json", action="store_true", help="输出 JSON（默认人读摘要）")
    args = parser.parse_args(argv)
    try:
        result = build_metrics(args.repo, home=args.home, since=args.since, until=args.until)
    except (FatalRepoError, ValueError) as error:
        print(f"[loop_ops_metrics] {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(_summary(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
