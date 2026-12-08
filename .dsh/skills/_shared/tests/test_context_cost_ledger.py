#!/usr/bin/env python3
"""context_cost_ledger 单元测试：三列、去重归属、每轮 / step、注入字节、账与校验。"""

import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import _session_fixtures as fx  # noqa: E402
import context_cost_ledger as cc  # noqa: E402
import dsh_session_log as log  # noqa: E402

CUTOFF = fx.BASE + 100_000


def _scene(tmp_path):
    """父会话 A + 子会话 B + 分叉副本 F；返回 (project, expected)。"""
    project = fx.make_project(tmp_path)
    a, b, f = fx.sid(1), fx.sid(2), fx.sid(3)
    result_text = "结果" * 50

    u1_row = fx.user_row(fx.user_id(1), "skill-invocation", "alpha", fx.BASE + 1150)
    u2_row = fx.user_row(fx.user_id(2), "user", "beta", fx.BASE + 2200)
    m1_row = fx.assistant_row(fx.msg(1), 1, 1, input_tokens=100, output_tokens=10,
                              cache_read=1000, time=fx.BASE + 1200)
    m2_row = fx.assistant_row(fx.msg(2), 1, 2, input_tokens=50, output_tokens=5,
                              cache_read=500, time=fx.BASE + 1400)
    m3_row = fx.assistant_row(fx.msg(3), 2, 1, input_tokens=20, output_tokens=3,
                              cache_read=200, time=fx.BASE + 1600)
    c1_row = fx.tool_call(1, 1, 1, "pwsh", fx.BASE + 1201)
    r1_row = fx.tool_result(1, result_text, fx.BASE + 1300)
    m4_row = fx.assistant_row(fx.msg(4), 1, 1, input_tokens=30, output_tokens=4,
                              cache_read=300, time=fx.BASE + 2300)
    m5_row = fx.assistant_row(fx.msg(5), 1, 2, input_tokens=40, output_tokens=6,
                              cache_read=400, time=fx.BASE + 3400)
    sys_row = fx.system_row("SYSTEM-PROMPT" * 200, fx.BASE + 1050)

    a_rows = [
        fx.session_header(a, fx.BASE + 1000),
        sys_row,
        fx.turn_start(1, fx.BASE + 1100),
        u1_row,
        m1_row,
        c1_row,
        r1_row,
        m2_row,
        fx.turn_start(2, fx.BASE + 1500),
        m3_row,
    ]
    b_rows = [
        fx.session_header(b, fx.BASE + 2000, parent=a, origin="subagent", depth=1),
        fx.turn_start(1, fx.BASE + 2100),
        u2_row,
        m4_row,
    ]
    f_rows = [
        fx.session_header(f, fx.BASE + 3000, seeded=True),
        fx.turn_start(1, fx.BASE + 3100),
        u1_row,
        m1_row,
        r1_row,
        m2_row,
        c1_row,
        m5_row,
    ]
    fx.write_session(project["project_dir"], a, a_rows, frame_splits=[1, 4, 5])
    fx.write_session(project["project_dir"], b, b_rows, bare=True)
    fx.write_session(project["project_dir"], f, f_rows, frame_splits=[2, 3, 3])

    expected = {
        "a": a, "b": b, "f": f,
        "u1_bytes": fx.user_bytes(u1_row),
        "u2_bytes": fx.user_bytes(u2_row),
        "result_bytes": fx.tool_text_bytes(result_text),
        "system_bytes": fx.tool_text_bytes("SYSTEM-PROMPT" * 200),
    }
    return project, expected


def _run(project, *extra, out_name="ledger.json", until=CUTOFF):
    out = Path(project["repo"]).parent / out_name
    argv = [
        "--repo", str(project["repo"]),
        "--home", str(project["home"]),
        "--until", str(until),
        "--out", str(out),
        *extra,
    ]
    code = cc.main(argv)
    return code, out


def _ledger(project, *extra, out_name="ledger.json", until=CUTOFF):
    code, out = _run(project, *extra, out_name=out_name, until=until)
    assert code == 0, code
    return json.loads(out.read_text(encoding="utf-8"))


def test_ledger_totals_three_columns_and_rollup(tmp_path):
    project, expected = _scene(tmp_path)
    ledger = _ledger(project)

    required = {"schema", "scope", "cutoff", "parser", "sources", "skipped", "totals",
                "dedupe", "perSession", "perTurn", "perStep", "digest"}
    assert required <= set(ledger)
    assert ledger["schema"] == cc.SCHEMA
    assert ledger["cutoff"]["untilMs"] == CUTOFF
    assert ledger["cutoff"]["untilIso"].endswith("+08:00") or "T" in ledger["cutoff"]["untilIso"]

    totals = ledger["totals"]
    assert totals["calls"] == 5
    assert (totals["input"], totals["output"], totals["cacheRead"]) == (240, 28, 2400)
    assert totals["contextRead"] == 2640
    assert totals["contextPerCall"] == 528.0
    assert totals["missRatio"] == round(240 / 2640, 6)
    assert totals["fullPriceEquivalent"] == 268
    assert totals["toolCalls"] == 1
    expected_bytes = (expected["u1_bytes"] + expected["u2_bytes"]
                      + expected["result_bytes"])
    assert totals["newInjectionBytes"] == expected_bytes
    assert totals["injectionByKind"] == {
        "skill-invocation": expected["u1_bytes"],
        "user": expected["u2_bytes"],
    }
    assert totals["aux"]["cacheWriteTokens"] == 0
    assert totals["aux"]["systemMessages"] == 1
    assert totals["aux"]["systemMessageBytes"] == expected["system_bytes"]

    sessions = {row["sessionId"]: row for row in ledger["perSession"]}
    assert sessions[expected["a"]]["calls"] == 3
    assert sessions[expected["b"]]["calls"] == 1
    assert sessions[expected["f"]]["calls"] == 1
    assert sessions[expected["f"]]["copiedCalls"] == 2
    assert sessions[expected["f"]]["inheritedEvents"] == 5
    assert sessions[expected["f"]]["copiedBytes"] == (
        expected["u1_bytes"] + expected["result_bytes"]
    )
    rollup = sessions[expected["a"]]["rollup"]
    assert (rollup["calls"], rollup["input"], rollup["output"], rollup["cacheRead"]) == (
        4, 200, 22, 2000
    )
    assert rollup["contextRead"] == 2200
    assert rollup["contextPerCall"] == 550.0
    assert rollup["missRatio"] == round(200 / 2200, 6)
    assert rollup["newInjectionBytes"] == (
        expected["u1_bytes"] + expected["u2_bytes"] + expected["result_bytes"]
    )
    assert sessions[expected["a"]]["isRoot"] is True
    assert sessions[expected["b"]]["isRoot"] is False
    assert sessions[expected["b"]]["rootSession"] == expected["a"]
    assert sessions[expected["f"]]["isRoot"] is True
    assert "rollup" not in sessions[expected["b"]]


def test_dedupe_counts_and_inherited(tmp_path):
    project, expected = _scene(tmp_path)
    ledger = _ledger(project)
    dedupe = ledger["dedupe"]
    assert dedupe["assistant/message"] == {"unique": 5, "occurrences": 7, "copied": 2}
    assert dedupe["user/message"] == {"unique": 2, "occurrences": 3, "copied": 1}
    assert dedupe["tool/call"] == {"unique": 1, "occurrences": 2, "copied": 1}
    assert dedupe["tool/result"] == {"unique": 1, "occurrences": 2, "copied": 1}
    assert dedupe["origin-missing"] == 0
    assert dedupe["ambiguous"] == 0
    assert dedupe["same-session-duplicates"] == 0
    assert dedupe["parent-unknown"] == 0
    assert dedupe["cycle"] == 0

    inherited = ledger["totals"]["inherited"]
    assert inherited["calls"] == 2
    assert (inherited["input"], inherited["output"], inherited["cacheRead"]) == (150, 15, 1500)
    assert inherited["contextRead"] == 1650
    assert inherited["userMessageBytes"] == expected["u1_bytes"]
    assert inherited["toolResultBytes"] == expected["result_bytes"]
    assert inherited["totalBytes"] == expected["u1_bytes"] + expected["result_bytes"]


def test_per_turn_and_per_step_rows(tmp_path):
    project, expected = _scene(tmp_path)
    ledger = _ledger(project)
    turns = {(row["sessionId"], row["turn"]): row for row in ledger["perTurn"]}
    assert turns[(expected["a"], 1)]["calls"] == 2
    assert turns[(expected["a"], 1)]["toolCalls"] == 1
    assert turns[(expected["a"], 1)]["input"] == 150
    assert turns[(expected["a"], 2)]["calls"] == 1
    assert turns[(expected["f"], 1)]["calls"] == 1
    assert turns[(expected["f"], 1)]["toolCalls"] == 0  # 复制调用不计 native

    steps = {(row["sessionId"], row["turn"], row["step"]): row for row in ledger["perStep"]}
    assert steps[(expected["a"], 1, 1)]["calls"] == 1
    assert steps[(expected["a"], 1, 1)]["toolCalls"] == 1
    assert steps[(expected["a"], 1, 2)]["calls"] == 1
    assert steps[(expected["a"], 2, 1)]["calls"] == 1
    assert steps[(expected["f"], 1, 2)]["calls"] == 1
    assert (expected["f"], 1, 1) not in steps  # 复制调用（m1）不产 native step


def test_origin_missing_and_ambiguous(tmp_path):
    project = fx.make_project(tmp_path)
    p, q, x = fx.sid(1), fx.sid(2), fx.sid(3)
    m7 = fx.assistant_row(fx.msg(7), 1, 1, input_tokens=7, output_tokens=1,
                          cache_read=70, time=fx.BASE + 1100)
    p1 = fx.assistant_row(fx.msg(11), 1, 2, input_tokens=11, output_tokens=2,
                          cache_read=110, time=fx.BASE + 1200)
    q1 = fx.assistant_row(fx.msg(12), 1, 2, input_tokens=12, output_tokens=3,
                          cache_read=120, time=fx.BASE + 1200)
    m1_copy = fx.assistant_row(fx.msg(1), 9, 9, input_tokens=1, output_tokens=1,
                               cache_read=10, time=fx.BASE + 1000)
    x9 = fx.assistant_row(fx.msg(90), 1, 1, input_tokens=9, output_tokens=1,
                          cache_read=90, time=fx.BASE + 3500)
    fx.write_session(project["project_dir"], p, [
        fx.session_header(p, fx.BASE + 1000), m7, p1,
    ])
    fx.write_session(project["project_dir"], q, [
        fx.session_header(q, fx.BASE + 1000), m7, q1,
    ])
    fx.write_session(project["project_dir"], x, [
        fx.session_header(x, fx.BASE + 3000, seeded=True), m1_copy, x9,
    ])
    ledger = _ledger(project, out_name="ledger-extra.json")
    assert ledger["dedupe"]["ambiguous"] == 1
    assert ledger["dedupe"]["origin-missing"] == 1
    assert ledger["dedupe"]["assistant/message"] == {
        "unique": 5, "occurrences": 6, "copied": 1
    }
    assert ledger["totals"]["calls"] == 5
    sessions = {row["sessionId"]: row for row in ledger["perSession"]}
    # 并列 createdAt 按 session id 字典序：p 取得被复制事件
    assert sessions[p]["calls"] == 2
    assert sessions[q]["calls"] == 1
    assert sessions[x]["calls"] == 2


def test_parent_unknown_and_cycle_in_ledger(tmp_path):
    project = fx.make_project(tmp_path)
    orphan = fx.sid(1)
    c1, c2 = fx.sid(2), fx.sid(3)
    fx.write_session(project["project_dir"], orphan, [
        fx.session_header(orphan, fx.BASE + 1000, parent=fx.sid(999)),
        fx.assistant_row(fx.msg(1), 1, 1, input_tokens=1, time=fx.BASE + 1100),
    ], bare=True)
    fx.write_session(project["project_dir"], c1, [
        fx.session_header(c1, fx.BASE + 2000, parent=c2),
        fx.assistant_row(fx.msg(2), 1, 1, input_tokens=2, time=fx.BASE + 2100),
    ], bare=True)
    fx.write_session(project["project_dir"], c2, [
        fx.session_header(c2, fx.BASE + 3000, parent=c1),
        fx.assistant_row(fx.msg(3), 1, 1, input_tokens=3, time=fx.BASE + 3100),
    ], bare=True)
    ledger = _ledger(project, out_name="ledger-chain.json")
    assert ledger["dedupe"]["parent-unknown"] == 1
    assert ledger["dedupe"]["cycle"] == 1
    assert ledger["dedupe"]["cycle-sessions"] == 2
    sessions = {row["sessionId"]: row for row in ledger["perSession"]}
    assert sessions[orphan]["chainStatus"] == "parent-unknown"
    assert sessions[orphan]["isRoot"] is True
    assert sessions[c1]["chainStatus"] == "cycle"
    assert sessions[c1]["rootSession"] == min(c1, c2)


def test_injection_dedupe_and_system_exclusion(tmp_path):
    project, expected = _scene(tmp_path)
    ledger = _ledger(project, out_name="ledger-injection.json")
    totals = ledger["totals"]
    assert totals["newInjectionBytes"] == (
        expected["u1_bytes"] + expected["u2_bytes"] + expected["result_bytes"]
    )
    assert "system/message" not in json.dumps(ledger["totals"])
    assert totals["aux"]["systemMessages"] == 1
    sessions = {row["sessionId"]: row for row in ledger["perSession"]}
    assert sessions[expected["a"]]["newInjectionBytes"] == (
        expected["u1_bytes"] + expected["result_bytes"]
    )
    assert sessions[expected["f"]]["newInjectionBytes"] == 0  # 复制注入不计


def test_usage_shape_drift_cachewrite_and_null_derivatives(tmp_path):
    project = fx.make_project(tmp_path)
    sid = fx.sid(1)
    rows = [
        fx.session_header(sid, fx.BASE),
        fx.assistant_row(fx.msg(1), 1, 1, input_tokens=10, output_tokens=1,
                         cache_read=100, cache_write=7, time=fx.BASE + 100),
        fx.assistant_row(fx.msg(2), 1, 2, input_tokens=20, output_tokens=2,
                         cache_read=200, time=fx.BASE + 200, total=999),
        fx.assistant_row(fx.msg(3), 1, 3, input_tokens=5, output_tokens=1,
                         cache_read=50, time=fx.BASE + 300, negative=True),
        fx.system_row("SYSTEM", fx.BASE + 400),
        fx.user_row(fx.user_id(1), "user", "x", fx.BASE + 500),
    ]
    fx.write_session(project["project_dir"], sid, rows)
    ledger = _ledger(project, out_name="ledger-drift.json")
    warnings = ledger["warnings"]
    assert warnings["usage-shape-drift"] >= 2
    source = ledger["sources"][0]
    assert source["warnings"]["usage-shape-drift"] >= 2
    totals = ledger["totals"]
    assert totals["calls"] == 3  # 形状破裂的行仍计调用
    assert (totals["input"], totals["output"], totals["cacheRead"]) == (30, 3, 300)
    assert totals["aux"]["cacheWriteTokens"] == 7
    assert totals["aux"]["systemMessages"] == 1
    assert totals["newInjectionBytes"] == fx.user_bytes(rows[5])


def test_no_out_stdout_and_digest_stability(tmp_path, capsys):
    project, _expected = _scene(tmp_path)
    ledger = _ledger(project)
    out2 = Path(project["repo"]).parent / "ledger-2.json"
    code = cc.main([
        "--repo", str(project["repo"]), "--home", str(project["home"]),
        "--until", str(CUTOFF), "--out", str(out2),
    ])
    assert code == 0
    second = json.loads(out2.read_text(encoding="utf-8"))
    assert ledger["digest"] == second["digest"]

    capsys.readouterr()  # 丢弃 --out 模式的摘要输出
    code = cc.main([
        "--repo", str(project["repo"]), "--home", str(project["home"]),
        "--until", str(CUTOFF),
    ])
    assert code == 0
    stdout_ledger = json.loads(capsys.readouterr().out)
    assert stdout_ledger["digest"] == ledger["digest"]


def test_until_tightens_and_iso_equals_ms(tmp_path, capsys):
    project, _expected = _scene(tmp_path)
    tight_ms = fx.BASE + 2000
    full = _ledger(project, out_name="full.json", until=CUTOFF)
    tight = _ledger(project, out_name="tight.json", until=tight_ms)
    assert tight["totals"]["calls"] < full["totals"]["calls"]
    assert sum(source["rowsIncluded"] for source in tight["sources"]) < sum(
        source["rowsIncluded"] for source in full["sources"]
    )
    assert tight["digest"] != full["digest"]
    # 同一时点的 ISO 与 epoch-ms 入参应得同一摘要
    iso = datetime.fromtimestamp(tight_ms / 1000).astimezone().isoformat(timespec="milliseconds")
    iso_ledger = _ledger(project, out_name="tight-iso.json", until=iso)
    assert iso_ledger["digest"] == tight["digest"]


def test_out_exists_requires_force(tmp_path):
    project, _expected = _scene(tmp_path)
    code, out = _run(project, out_name="exists.json")
    assert code == 0
    digest = json.loads(out.read_text(encoding="utf-8"))["digest"]
    code, _ = _run(project, out_name="exists.json")
    assert code == cc.EXIT_USAGE
    assert json.loads(out.read_text(encoding="utf-8"))["digest"] == digest
    code, _ = _run(project, "--force", out_name="exists.json")
    assert code == 0


def test_session_filter(tmp_path):
    project, expected = _scene(tmp_path)
    ledger = _ledger(project, "--session", expected["a"], out_name="filtered.json")
    assert [source["sessionId"] for source in ledger["sources"]] == [expected["a"]]
    assert ledger["scope"]["sessionFilter"] == [expected["a"]]
    assert ledger["totals"]["calls"] == 3


def test_strict_rejects_skipped_and_zero_sources(tmp_path):
    project = fx.make_project(tmp_path)
    good = fx.sid(1)
    fx.write_session(project["project_dir"], good, [
        fx.session_header(good, fx.BASE),
        fx.assistant_row(fx.msg(1), 1, 1, input_tokens=1, time=fx.BASE + 100),
    ])
    fx.write_session(project["project_dir"], fx.sid(2), [
        fx.session_header(fx.sid(2), fx.BASE), fx.turn_start(1, fx.BASE + 1),
    ], version="v9")
    out = Path(tmp_path) / "strict.json"
    code = cc.main([
        "--repo", str(project["repo"]), "--home", str(project["home"]),
        "--until", str(CUTOFF), "--strict", "--out", str(out),
    ])
    assert code == cc.EXIT_STRICT
    assert not out.exists()

    code = cc.main([
        "--repo", str(tmp_path / "none"), "--home", str(project["home"]),
        "--until", str(CUTOFF), "--strict",
    ])
    assert code == cc.EXIT_STRICT


def test_verify_three_states(tmp_path):
    project, _expected = _scene(tmp_path)
    ledger = _ledger(project)
    path = Path(project["repo"]).parent / "ledger.json"
    code = cc.main(["--verify", str(path)])
    assert code == cc.EXIT_OK

    tampered = dict(ledger)
    tampered["totals"] = dict(ledger["totals"])
    tampered["totals"]["calls"] = ledger["totals"]["calls"] + 1
    path.write_text(json.dumps(tampered, ensure_ascii=False, indent=2), encoding="utf-8")
    code = cc.main(["--verify", str(path)])
    assert code == cc.EXIT_MISMATCH

    path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    source = ledger["sources"][0]
    source_path = Path(source["path"].replace("~/", str(project["home"]) + "/"))
    source_path.unlink()
    code = cc.main(["--verify", str(path)])
    assert code == cc.EXIT_UNAVAILABLE


def test_verify_detects_replay_drift_when_source_rewritten(tmp_path):
    project, _expected = _scene(tmp_path)
    ledger = _ledger(project)
    path = Path(project["repo"]).parent / "ledger.json"
    assert cc.main(["--verify", str(path)]) == cc.EXIT_OK
    # 把某个已记录源在 cutoff 内改写（行数/数值变化）：ledger 自身摘要仍有效，
    # 但重放摘要变化 -> mismatch（不是 unavailable）。
    source = ledger["sources"][0]
    source_path = Path(source["path"].replace("~/", str(project["home"]) + "/"))
    sid = source["sessionId"]
    rewritten = [
        fx.session_header(sid, fx.BASE),
        fx.assistant_row(fx.msg(999), 1, 1, input_tokens=1, output_tokens=1,
                         cache_read=10, time=fx.BASE + 1500),
    ]
    source_path.write_bytes(fx.encode_rows(rewritten))
    code = cc.main(["--verify", str(path)])
    assert code == cc.EXIT_MISMATCH


def test_decoder_unavailable_exit_4(tmp_path, monkeypatch):
    project, _expected = _scene(tmp_path)

    def _raise():
        raise log.DecoderUnavailable("no zstd")

    monkeypatch.setattr(cc.log, "decoder_info", _raise)
    code = cc.main([
        "--repo", str(project["repo"]), "--home", str(project["home"]),
        "--until", str(CUTOFF),
    ])
    assert code == cc.EXIT_DECODER


def test_help_lists_all_options(capsys):
    parser = cc._parser()
    with pytest.raises(SystemExit) as raised:
        parser.parse_args(["--help"])
    assert raised.value.code == 0
    text = capsys.readouterr().out
    for flag in ("--repo", "--home", "--sessions-dir", "--session", "--until",
                 "--out", "--verify", "--force", "--strict"):
        assert flag in text
