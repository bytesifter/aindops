"""`loop_ops_metrics` 单元测试（change derive-loop-ops-metrics 批次 2/3）。

覆盖四段与降级：
  - change 面：created 新开 / 归档目录名归档日 / created→archived 周期 / 缺 created 记因；
  - 载体面：dispatch 最早时点锚、created 回退、unanchored、分支去重、无 inventory 退化；
  - 台账面：直接复用 `ledger_timeseries`（数值等值）、坏事件行记因；
  - skill 命中面：合成日志（有边界 / 无边界 / 空会话 / 子代理种子 / 父会话）；
  - 降级：无 zstd、无会话根、无 inventory、坏事件行；缺失不读成 0。
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared"))
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

import _session_fixtures as fx  # noqa: E402
import dsh_session_log as session_log  # noqa: E402
import ledger  # noqa: E402
import loop_ops_metrics as loop  # noqa: E402

TZ = timezone(timedelta(hours=8))


def _ms(iso_text):
    return int(datetime.fromisoformat(iso_text).timestamp() * 1000)


def _repo(tmp_path, name="repo"):
    repo = tmp_path / name
    (repo / "openspec" / "changes" / "archive").mkdir(parents=True)
    (repo / "dev-notes" / "ledger" / "events").mkdir(parents=True)
    return repo


def _change(repo, name, created, archived=None):
    if archived:
        directory = repo / "openspec" / "changes" / "archive" / f"{archived}-{name}"
    else:
        directory = repo / "openspec" / "changes" / name
    directory.mkdir(parents=True, exist_ok=True)
    (directory / ".openspec.yaml").write_text(
        f"schema: spec-driven\ncreated: {created}\n", encoding="utf-8"
    )
    return directory


def _write_events(repo, events, month="events-2026-11.jsonl"):
    path = repo / "dev-notes" / "ledger" / "events" / month
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n" for event in events),
        encoding="utf-8",
    )
    return path


def _dispatch(ts, change, item="F-01", actor="aind-workitem-dispatch"):
    return {
        "ts": ts,
        "actor": actor,
        "type": "dispatch",
        "ledger": "F",
        "id": item,
        "stage": "dispatch",
        "payload": {"编号": item, "change": change, "状态": "已派发", "去向": "承接: x/y/z"},
    }


def _inventory(worktrees, branches):
    return {"git_worktrees": worktrees, "feature_branches": branches}


def _loader(inventory):
    return lambda master_root: inventory


def _branch(name, merged=None):
    return {"name": name, "merged_to_master": merged}


def _worktree(directory, branch=None, is_master=False, merged=None, detached=False):
    return {
        "directory": directory,
        "branch": branch,
        "is_master": is_master,
        "merged_to_master": merged,
        "detached": detached,
    }


def _skill_row(uid, name, time, form="instructions"):
    return fx.user_row(
        uid,
        "skill-invocation",
        "skill content",
        time,
        extra={"source": {"kind": "skill-invocation", "name": name, "form": form}},
    )


def _seed_row(time):
    return {"type": "session/end-seed", "seq": 0, "time": time, "data": {}}


# ---------------------------------------------------------------------------
# change 面
# ---------------------------------------------------------------------------


def test_changes_new_archived_and_cycle(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "alpha", "2026-08-04")
    _change(repo, "beta", "2026-08-10", archived="2026-08-12")
    _change(repo, "gamma", "2026-07-20", archived="2026-08-01")
    section, created = loop.collect_changes(repo, "2026-08-01", "2026-12-05")
    assert section["status"] == "ok"
    assert section["active_total"] == 1
    assert section["archived_total"] == 2
    assert section["created_parsed"] == 3
    assert section["created_missing"] == 0
    assert section["archive_date_parsed"] == 2
    assert section["new_per_day"] == [
        {"date": "2026-08-04", "count": 1},
        {"date": "2026-08-10", "count": 1},
    ]
    # gamma 的 created 在窗口外，但归档日在窗口内
    assert section["archived_per_day"] == [
        {"date": "2026-08-01", "count": 1},
        {"date": "2026-08-12", "count": 1},
    ]
    assert section["new_total_in_window"] == 2
    assert section["archived_in_window"] == 2
    assert section["cycle_days"]["pairs"] == 2
    assert section["cycle_days"]["median"] == 7  # beta 2 天、gamma 12 天
    assert section["cycle_days"]["max"] == 12
    assert section["cycle_days"]["min"] == 2
    assert created == {
        "alpha": "2026-08-04", "beta": "2026-08-10", "gamma": "2026-07-20",
    }


def test_changes_missing_created_and_archive_reported(tmp_path):
    repo = _repo(tmp_path)
    directory = _change(repo, "delta", "2026-09-01")
    (directory / ".openspec.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
    section, created = loop.collect_changes(repo, "2026-08-01", "2026-12-05")
    assert section["status"] == "partial"
    assert section["created_missing"] == 1
    assert section["reasons"] == ["active:delta:missing-created"]
    assert "delta" not in created

    empty = tmp_path / "no-catalog"
    empty.mkdir()
    missing, created_map = loop.collect_changes(empty)
    assert missing["status"] == "unavailable"
    assert missing["reasons"] == ["no-openspec-changes"]
    assert created_map == {}


def test_changes_reuses_iteration_metrics_archive_entries(tmp_path, monkeypatch):
    repo = _repo(tmp_path)
    _change(repo, "beta", "2026-08-10", archived="2026-08-12")
    monkeypatch.setattr(
        loop.iteration_metrics, "archive_entries",
        lambda _repo: [("2026-08-11", "2026-08-12-beta")],
    )
    section, _created = loop.collect_changes(repo, "2026-08-01", "2026-12-05")
    assert section["archived_per_day"] == [{"date": "2026-08-11", "count": 1}]
    assert section["archive_date_parsed"] == 1


def test_changes_archive_dir_without_date_recorded(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "beta", "2026-08-10", archived="2026-08-12")
    _change(repo, "orphan-name", "2026-08-20")
    # 手工造一个无日期前缀的归档目录（[禁止] 静默跳过）
    orphan = repo / "openspec" / "changes" / "archive" / "no-date-orphan"
    (repo / "openspec" / "changes" / "orphan-name").rename(orphan)
    section, _created = loop.collect_changes(repo, "2026-08-01", "2026-12-05")
    assert section["status"] == "partial"
    assert section["archive_date_missing"] == 1
    assert "archive-date-unparsed:no-date-orphan" in section["reasons"]


# ---------------------------------------------------------------------------
# 载体面
# ---------------------------------------------------------------------------


def test_carriers_dispatch_anchor_created_fallback_and_in_flight(tmp_path):
    repo = _repo(tmp_path)
    (repo / ".git").mkdir()
    _change(repo, "alpha", "2026-11-20", archived="2026-11-30")
    _change(repo, "beta", "2026-11-25")
    _write_events(repo, [
        _dispatch("2026-11-22T10:00:00+08:00", "alpha"),
        _dispatch("2026-11-21T09:00:00+08:00", "alpha"),
    ])
    dispatch_anchors, undated, max_ts = loop.collect_dispatch_anchors(repo)
    assert dispatch_anchors == {"alpha": "2026-11-21"}
    assert undated == 0
    assert max_ts.startswith("2026-11-22")
    _, created = loop.collect_changes(repo, "2026-08-01", "2026-12-05")
    anchor_rows, anchor_summary = loop.build_anchor_table(
        dispatch_anchors, created, "2026-08-01", "2026-12-05"
    )
    assert anchor_rows["alpha"] == {"kind": "dispatch", "date": "2026-11-21"}
    assert anchor_rows["beta"] == {"kind": "change-created", "date": "2026-11-25"}
    assert anchor_summary["dispatch"] == 1
    assert anchor_summary["change-created"] == 1
    assert anchor_summary["new_per_day"] == [
        {"date": "2026-11-21", "count": 1},
        {"date": "2026-11-25", "count": 1},
    ]

    inventory = _inventory(
        [
            _worktree("D:/x/master", "master", is_master=True),
            _worktree("D:/x/wt-alpha", "feature/alpha", merged=False),
            _worktree("D:/x/wt-merged", "feature/merged", merged=True),
            _worktree("D:/x/wt-detached", None, detached=True),
        ],
        [
            _branch("feature/alpha", merged=False),
            _branch("feature/beta", merged=False),
            _branch("feature/merged", merged=True),
        ],
    )
    carriers = loop.collect_carriers(
        repo, anchor_rows, anchor_summary, "2026-08-01", "2026-12-05",
        "2026-12-07", inventory_loader=_loader(inventory),
    )
    assert carriers["snapshot_only"] is True
    assert carriers["snapshot_day"] == "2026-12-07"
    assert carriers["source"] == "worktree_inventory --json"
    in_flight = carriers["in_flight"]
    assert in_flight["total"] == 4  # alpha / merged / detached 三个 worktree + beta 孤儿分支
    assert in_flight["anchored"] + in_flight["unanchored"] == in_flight["total"]
    assert in_flight["anchored"] == 2
    assert in_flight["unanchored"] == 2
    assert in_flight["merged_present"] == 1
    rows = {row["id"]: row for row in in_flight["items"]}
    assert rows["feature/alpha"]["anchor_kind"] == "dispatch"
    assert rows["feature/alpha"]["age_days"] == 16
    assert rows["feature/beta"]["anchor_kind"] == "change-created"
    assert rows["feature/beta"]["age_days"] == 12
    assert rows["feature/merged"]["anchor_kind"] == "unobserved"
    assert rows["feature/merged"]["merged_to_master"] is True
    assert len([row for row in in_flight["items"] if row["source"] == "branch"]) == 1
    assert carriers["anchors"]["in_flight_anchored"] == 2
    assert carriers["anchors"]["in_flight_unanchored"] == 2
    assert carriers["new_total_in_window"] == 2


def test_carriers_fallback_to_worktree_dirs_when_inventory_fails(tmp_path):
    def _boom(master_root):
        raise RuntimeError("inventory-boom")

    repo = _repo(tmp_path)
    (repo / ".agents" / "worktrees" / "wt-a").mkdir(parents=True)
    (repo / ".agents" / "worktrees" / "wt-b").mkdir(parents=True)
    carriers = loop.collect_carriers(
        repo, {}, {"changes_total": 0, "dispatch": 0, "change-created": 0,
                   "unobserved": 0, "coverage": {"anchored": 0, "total": 0},
                   "new_per_day": [], "new_total_in_window": 0},
        None, None, "2026-12-07", inventory_loader=_boom,
    )
    assert carriers["source"] == "fallback-dir"
    assert carriers["in_flight"]["total"] == 2
    assert carriers["in_flight"]["unanchored"] == 2
    assert all(row["source"] == "fallback-dir" for row in carriers["in_flight"]["items"])
    assert any("inventory-degraded" in reason for reason in carriers["reasons"])


def test_carriers_unavailable_is_not_zero(tmp_path):
    def _boom(master_root):
        raise RuntimeError("inventory-boom")

    repo = _repo(tmp_path)
    carriers = loop.collect_carriers(
        repo, {}, {"changes_total": 0, "dispatch": 0, "change-created": 0,
                   "unobserved": 0, "coverage": {"anchored": 0, "total": 0},
                   "new_per_day": [], "new_total_in_window": 0},
        None, None, "2026-12-07", inventory_loader=_boom,
    )
    assert carriers["source"] == "unavailable"
    assert carriers["in_flight"]["total"] is None
    assert carriers["in_flight"]["items"] == []
    assert any("inventory-degraded" in reason for reason in carriers["reasons"])


def test_inventory_partial_faces_decode_as_unavailable(tmp_path):
    repo = _repo(tmp_path)
    (repo / ".git").mkdir()
    carriers = loop.collect_carriers(
        repo, {}, {"changes_total": 0, "dispatch": 0, "change-created": 0,
                   "unobserved": 0, "coverage": {"anchored": 0, "total": 0},
                   "new_per_day": [], "new_total_in_window": 0},
        None, None, "2026-12-07", inventory_loader=_loader({"git_worktrees": None}),
    )
    assert carriers["in_flight"]["total"] is None
    assert any("inventory-partial" in reason for reason in carriers["reasons"])


# ---------------------------------------------------------------------------
# 台账面
# ---------------------------------------------------------------------------


def test_ledger_section_equals_timeseries(tmp_path):
    repo = _repo(tmp_path)
    _write_events(repo, [
        {
            "ts": "2026-11-20T23:59:00+08:00", "actor": "ledger-migrate",
            "type": "register", "ledger": "F", "id": "F-01",
            "payload": {"编号": "F-01", "评分": "55 [3,3,1,2,3]"},
        },
        {
            "ts": "2026-11-21T10:00:00+08:00", "actor": "aind-workitem-register",
            "type": "register", "ledger": "F", "id": "F-02",
            "payload": {"编号": "F-02", "评分": "40 [2,3,1,1,3]"},
        },
        _dispatch("2026-11-22T10:00:00+08:00", "alpha", item="F-02"),
    ])
    result = loop.build_metrics(
        repo, home=tmp_path / "empty-home", since="2026-11-21", until="2026-12-05",
        inventory_loader=_loader(_inventory([], [])),
    )
    expected = ledger.ledger_timeseries(repo, "2026-11-21", "2026-12-05")
    assert result["ledger"] == expected
    assert result["ledger"]["daily"][0]["register"] == 1
    assert result["meta"]["counts"]["ledger_events"] == 3


def test_bad_event_line_recorded_via_meta_reasons(tmp_path):
    repo = _repo(tmp_path)
    path = _write_events(repo, [
        {
            "ts": "2026-11-21T10:00:00+08:00", "actor": "aind-workitem-register",
            "type": "register", "ledger": "F", "id": "F-01",
            "payload": {"编号": "F-01", "评分": "40 [2,3,1,1,3]"},
        },
    ])
    with path.open("a", encoding="utf-8") as handle:
        handle.write("{broken}\n")
    result = loop.build_metrics(
        repo, home=tmp_path / "empty-home", since="2026-11-21", until="2026-11-22",
        inventory_loader=_loader(_inventory([], [])),
    )
    assert result["ledger"]["status"] == "partial"
    assert any(
        reason.startswith("ledger:bad-event-line") for reason in result["meta"]["reasons"]
    )
    assert result["ledger"]["daily"][0]["register"] == 1


# ---------------------------------------------------------------------------
# skill 命中面
# ---------------------------------------------------------------------------


def _seed_sessions(project, base_iso="2026-12-01T10:00:00+08:00"):
    pdir = project["project_dir"]
    base = _ms(base_iso)
    # A：最后一条 end-seed 之前的命中是继承前缀，之后才计数
    rows_a = [
        fx.session_header(fx.sid(1), base),
        _seed_row(base + 1000),
        _skill_row(fx.user_id(10), "aind-alpha", base + 2000),
        _seed_row(base + 3000),
        _skill_row(fx.user_id(11), "and-legacy-skill", base + 4000),
        _skill_row(fx.user_id(12), "aind-alpha", base + 5000),
        fx.assistant_row(fx.msg(1), 1, 1, time=base + 6000),
    ]
    fx.write_session(pdir, fx.sid(1), rows_a)
    # B：无 end-seed 但有 user/message -> no-seed-boundary（不猜）
    rows_b = [
        fx.session_header(fx.sid(2), base + 10000),
        _skill_row(fx.user_id(20), "aind-alpha", base + 11000),
    ]
    fx.write_session(pdir, fx.sid(2), rows_b)
    # C：无 user/message 的空会话 -> 空会话排除
    fx.write_session(pdir, fx.sid(3), [fx.session_header(fx.sid(3), base + 20000)])
    # D：裸 id 子代理目录（种子重放）-> 只计入 subagent_sessions，不参与命中
    rows_d = [
        fx.session_header(fx.sid(4), base + 30000, parent=fx.sid(1)),
        _seed_row(base + 31000),
        _skill_row(fx.user_id(30), "aind-alpha", base + 32000),
        _skill_row(fx.user_id(31), "aind-alpha", base + 33000),
    ]
    fx.write_session(pdir, fx.sid(4), rows_d, bare=True)
    # E：目录是 session-* 但首帧带 parentSession -> 父会话，不计顶层
    rows_e = [
        fx.session_header(fx.sid(5), base + 40000, parent=fx.sid(1)),
        _seed_row(base + 41000),
        _skill_row(fx.user_id(40), "aind-alpha", base + 42000),
    ]
    fx.write_session(pdir, fx.sid(5), rows_e)
    return base


def test_skill_hits_top_level_seed_boundary_and_coverage(tmp_path):
    project = fx.make_project(tmp_path)
    repo = project["repo"]
    (repo / "skills" / "aind-alpha").mkdir(parents=True)
    (repo / "skills" / "aind-beta").mkdir(parents=True)
    _seed_sessions(project)

    result = loop.collect_skill_hits(
        repo, repo, home=project["home"], since_day=None, until_day=None
    )
    assert result["status"] == "ok"
    assert result["raw"] == 7  # A(3) + B(1) + D(2) + E(1)；C 空会话 0
    assert result["raw_top_level"] == 4  # E 是 session-* 目录但首帧有父，不算顶层
    assert result["counted"] == 2
    assert result["by_skill"] == {"aind-alpha": 1, "and-legacy-skill": 1}
    assert result["forms"] == {"instructions": 2}
    assert result["session_coverage"] == {"denominator": 2, "numerator": 1, "ratio": 0.5}
    assert result["excluded"]["no-seed-boundary"] == 1
    assert result["excluded"]["empty-session"] == 1
    assert result["subagent_sessions"] == 1
    assert result["parented_sessions"] == 1
    assert result["archived_excluded"] == 0
    assert result["zero_hit"] == ["aind-beta"]
    assert result["legacy_names"] == ["and-legacy-skill"]
    assert len(result["hits"]) == 2
    assert {hit["skill"] for hit in result["hits"]} == {"aind-alpha", "and-legacy-skill"}
    assert all(hit["date"] == "2026-12-01" for hit in result["hits"])
    assert any("archive-state-unavailable" in reason for reason in result["reasons"])


def test_skill_hits_window_filters_by_event_time(tmp_path):
    project = fx.make_project(tmp_path)
    repo = project["repo"]
    _seed_sessions(project, base_iso="2026-11-30T10:00:00+08:00")
    result = loop.collect_skill_hits(
        repo, repo, home=project["home"], since_day="2026-12-01", until_day="2026-12-01"
    )
    assert result["status"] == "ok"
    assert result["counted"] == 0
    assert result["session_coverage"]["numerator"] == 0
    assert result["excluded"]["out-of-window-hits"] == 7


def test_skill_hits_skipped_when_zstd_unavailable(tmp_path, monkeypatch):
    def _raise():
        raise session_log.DecoderUnavailable("no zstd backend")

    monkeypatch.setattr(loop.session_log, "decoder_info", _raise)
    project = fx.make_project(tmp_path)
    result = loop.collect_skill_hits(
        project["repo"], project["repo"], home=project["home"],
        since_day=None, until_day=None,
    )
    assert result["status"] == "skipped"
    assert result["reasons"] == ["zstd-unavailable"]
    assert result["raw"] is None
    assert result["counted"] is None


def test_skill_hits_skipped_without_session_root(tmp_path):
    repo = _repo(tmp_path)
    result = loop.collect_skill_hits(
        repo, repo, home=tmp_path / "no-dsh-home", since_day=None, until_day=None
    )
    assert result["status"] == "skipped"
    assert result["reasons"] == ["no-session-root"]
    assert result["raw"] is None


def test_skill_hits_skipped_when_reader_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "session_log", None)
    monkeypatch.setattr(loop, "dsh_source", None)
    repo = _repo(tmp_path)
    result = loop.collect_skill_hits(repo, repo, home=None, since_day=None, until_day=None)
    assert result["status"] == "skipped"
    assert result["reasons"][0].startswith("reader-unavailable")
    assert result["counted"] is None


# ---------------------------------------------------------------------------
# 聚合 / CLI / 确定性 / 守卫
# ---------------------------------------------------------------------------


def test_build_metrics_degrades_sections_independently(tmp_path, monkeypatch):
    def _raise():
        raise session_log.DecoderUnavailable("no zstd backend")

    monkeypatch.setattr(loop.session_log, "decoder_info", _raise)
    repo = _repo(tmp_path)
    _change(repo, "alpha", "2026-11-20")
    _write_events(repo, [
        {
            "ts": "2026-11-21T09:00:00+08:00", "actor": "aind-workitem-register",
            "type": "register", "ledger": "F", "id": "F-01",
            "payload": {"编号": "F-01", "评分": "40 [2,3,1,1,3]"},
        },
        _dispatch("2026-11-21T10:00:00+08:00", "alpha"),
    ])
    result = loop.build_metrics(
        repo, home=tmp_path / "no-session-root", inventory_loader=_loader(_inventory([], [])),
        since="2026-11-21", until="2026-12-05",
    )
    assert sorted(result) == ["changes", "iterations", "ledger", "meta", "skill_hits"]
    assert result["skill_hits"]["status"] == "skipped"
    assert result["skill_hits"]["counted"] is None
    assert result["ledger"]["status"] == "ok"
    assert result["changes"]["status"] == "ok"  # 归档目录存在（空集即 0 归档，非缺失）
    assert result["iterations"]["in_flight"]["total"] is None
    assert any("skill_hits:zstd-unavailable" in reason for reason in result["meta"]["reasons"])
    assert any("iterations:inventory-degraded" in reason for reason in result["meta"]["reasons"])


def test_build_metrics_is_deterministic(tmp_path):
    repo = _repo(tmp_path)
    _change(repo, "alpha", "2026-11-20")
    _change(repo, "beta", "2026-11-25", archived="2026-12-01")
    _write_events(repo, [
        _dispatch("2026-11-21T10:00:00+08:00", "alpha"),
    ])
    kwargs = dict(
        home=tmp_path / "empty-home", since="2026-08-01", until="2026-12-05",
        today="2026-12-07", inventory_loader=_loader(_inventory([], [])),
    )
    first = loop.build_metrics(repo, **kwargs)
    second = loop.build_metrics(repo, **kwargs)
    assert json.dumps(first, ensure_ascii=False) == json.dumps(second, ensure_ascii=False)


def test_cli_temp_repo_returns_four_sections_and_reasons(tmp_path, capsys):
    repo = _repo(tmp_path)
    rc = loop.main([
        "--repo", str(repo), "--home", str(tmp_path / "empty-home"), "--json",
    ])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert sorted(data) == ["changes", "iterations", "ledger", "meta", "skill_hits"]
    assert data["meta"]["reasons"]
    assert data["skill_hits"]["status"] == "skipped"
    assert data["ledger"]["status"] == "unavailable"
    assert data["iterations"]["in_flight"]["total"] is None


def test_cli_fatal_repo_returns_two(tmp_path, capsys):
    assert loop.main(["--repo", str(tmp_path / "missing"), "--json"]) == 2
    assert "仓库目录不存在" in capsys.readouterr().err
    assert loop.main(["--repo", str(tmp_path), "--since", "2026-13-01", "--json"]) == 2


def test_module_has_no_direct_zstandard_import():
    source = Path(loop.__file__).read_text(encoding="utf-8")
    import_lines = [
        line.strip() for line in source.splitlines()
        if line.strip().startswith(("import ", "from "))
    ]
    assert not [line for line in import_lines if "zstandard" in line]
    assert "zstandard.ZstdDecompressor" not in source
