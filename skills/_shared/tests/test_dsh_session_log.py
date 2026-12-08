#!/usr/bin/env python3
"""dsh_session_log 单元测试：多帧解码、cutoff 早停、逐源状态、身份键、父链。"""

import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import _session_fixtures as fx  # noqa: E402
import dsh_session_log as log  # noqa: E402


def _simple_rows(session_id=None):
    session_id = session_id or fx.sid(1)
    return [
        fx.session_header(session_id, fx.BASE),
        fx.user_row(fx.user_id(1), "user", "hi", fx.BASE + 100),
        fx.assistant_row(fx.msg(1), 1, 1, input_tokens=10, output_tokens=2,
                         cache_read=100, time=fx.BASE + 200),
        fx.user_row(fx.user_id(2), "agent-instructions", "hello", fx.BASE + 300),
        fx.assistant_row(fx.msg(2), 1, 2, input_tokens=20, output_tokens=3,
                         cache_read=200, time=fx.BASE + 400),
    ]


def test_decoder_info_is_available():
    info = log.decoder_info()
    assert info["backend"] in {"compression.zstd", "zstandard"}
    assert info["version"]


def test_multiframe_read_and_metadata(tmp_path):
    project = fx.make_project(tmp_path)
    rows = _simple_rows()
    path = fx.write_session(project["project_dir"], fx.sid(1), rows, frame_splits=[2, 2, 1])

    result = log.read_source(path)
    assert result["status"] == "ok"
    assert result["reason"] in (None, "ok", "cutoff")
    assert result["rows_included"] == len(rows)
    assert result["rows_seen"] == len(rows)
    assert result["first_frame"]["id"] == "session-" + fx.sid(1)
    assert result["first_frame"]["createdAt"] == fx.BASE
    assert result["version"] == "v4"
    assert result["identity"]["sizeBytes"] == path.stat().st_size
    assert result["identity"]["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert result["non_monotonic_time"] is False
    assert [row["type"] for row in result["rows"]] == [
        "session", "user/message", "assistant/message", "user/message", "assistant/message"
    ]


def test_source_identity_roundtrip(tmp_path):
    project = fx.make_project(tmp_path)
    path = fx.write_session(project["project_dir"], fx.sid(1), _simple_rows())
    identity = log.source_identity(path)
    assert identity["sizeBytes"] == path.stat().st_size
    assert identity["mtimeNs"] == path.stat().st_mtime_ns
    assert identity["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()


def test_cutoff_inclusive_and_early_stop_avoids_truncated_tail(tmp_path):
    project = fx.make_project(tmp_path)
    rows = [
        fx.session_header(fx.sid(1), fx.BASE),
        fx.user_row(fx.user_id(1), "user", "a", fx.BASE + 100),
        fx.user_row(fx.user_id(2), "user", "b", fx.BASE + 200),
        fx.user_row(fx.user_id(3), "user", "c", fx.BASE + 300),
        fx.user_row(fx.user_id(4), "user", "d", fx.BASE + 400),
        fx.user_row(fx.user_id(5), "user", "e", fx.BASE + 500),
    ]
    # 第 3 帧被截断；cutoff 在第 2 帧内触发早停，不应读到第 3 帧
    path = fx.write_session(project["project_dir"], fx.sid(1), rows,
                            frame_splits=[3, 1, 2], truncate_tail=3)
    result = log.read_source(path, cutoff_ms=fx.BASE + 200)
    assert result["status"] == "ok"
    assert result["rows_included"] == 3  # 首帧 + 100 + 200
    assert result["rows_seen"] == 4      # 300 已解析但 > cutoff，随后早停
    assert result["rows"][-1]["data"]["id"] == fx.user_id(2)


def test_created_after_cutoff_yields_no_rows(tmp_path):
    project = fx.make_project(tmp_path)
    path = fx.write_session(project["project_dir"], fx.sid(1), _simple_rows())
    result = log.read_source(path, cutoff_ms=fx.BASE - 1)
    assert result["status"] == "ok"
    assert result["rows_included"] == 0
    assert result["first_frame"]["id"] == "session-" + fx.sid(1)


def test_tail_incomplete_keeps_complete_rows(tmp_path):
    project = fx.make_project(tmp_path)
    rows = [
        fx.session_header(fx.sid(1), fx.BASE),
        fx.user_row(fx.user_id(1), "user", "a", fx.BASE + 100),
        fx.user_row(fx.user_id(2), "user", "b", fx.BASE + 200),
        fx.user_row(fx.user_id(3), "user", "c", fx.BASE + 300),
    ]
    path = fx.write_session(project["project_dir"], fx.sid(1), rows,
                            frame_splits=[2, 1, 1], truncate_tail=4)
    result = log.read_source(path)
    assert result["status"] == "tail-incomplete"
    assert result["reason"]
    assert result["rows_included"] == 3  # 首帧 + 100 + 200；截断的 300 行不计入
    assert result["rows_seen"] >= 3


def test_decode_error_and_empty(tmp_path):
    project = fx.make_project(tmp_path)
    bad = fx.write_raw(project["project_dir"], fx.sid(1), b"not a zstd frame")
    result = log.read_source(bad)
    assert result["status"] == "decode-error"
    assert result["rows"] == []

    empty = fx.write_raw(project["project_dir"], fx.sid(2), b"")
    result = log.read_source(empty)
    assert result["status"] == "empty"
    assert result["rows"] == []


def test_format_unknown_version_and_non_session_first_row(tmp_path):
    project = fx.make_project(tmp_path)
    path = fx.write_session(project["project_dir"], fx.sid(1), _simple_rows(), version="v9")
    result = log.read_source(path)
    assert result["status"] == "format-unknown"
    assert result["rows"] == []
    assert result["identity"]["sha256"]

    not_session = [
        fx.turn_start(1, fx.BASE + 1),
        fx.assistant_row(fx.msg(1), 1, 1, input_tokens=1, time=fx.BASE + 2),
    ]
    path = fx.write_session(project["project_dir"], fx.sid(2), not_session)
    result = log.read_source(path)
    assert result["status"] == "format-unknown"
    assert result["rows"] == []


def test_non_monotonic_time_reads_through_and_skips_beyond_cutoff(tmp_path):
    project = fx.make_project(tmp_path)
    rows = [
        fx.session_header(fx.sid(1), fx.BASE),
        fx.user_row(fx.user_id(1), "user", "a", fx.BASE + 100),
        fx.user_row(fx.user_id(2), "user", "b", fx.BASE + 130),
        fx.user_row(fx.user_id(3), "user", "c", fx.BASE + 100),
        fx.user_row(fx.user_id(4), "user", "d", fx.BASE + 300),
        fx.user_row(fx.user_id(5), "user", "e", fx.BASE + 120),
        fx.user_row(fx.user_id(6), "user", "f", fx.BASE + 400),
    ]
    path = fx.write_session(project["project_dir"], fx.sid(1), rows, frame_splits=[3, 2, 2])
    result = log.read_source(path, cutoff_ms=fx.BASE + 200)
    assert result["status"] == "ok"
    assert result["non_monotonic_time"] is True
    assert "non-monotonic-time" in result["warnings"]
    assert result["rows_seen"] == 7  # 时间回退 -> 读完
    assert result["rows_included"] == 5  # 首帧 + 100 + 130 + 100 + 120
    included_ids = [row["data"]["id"] for row in result["rows"] if row["type"] == "user/message"]
    assert included_ids == [fx.user_id(1), fx.user_id(2), fx.user_id(3), fx.user_id(5)]


def test_row_identity_contract():
    identity = log.row_identity(
        {"type": "assistant/message", "data": {"message": {"id": "m-1"}}}
    )
    assert identity == {"kind": "assistant/message", "key": "m-1",
                        "key_path": "data.message.id"}
    assert log.row_identity({"type": "user/message", "data": {"id": "u-1"}}) == {
        "kind": "user/message", "key": "u-1", "key_path": "data.id"
    }
    assert log.row_identity({"type": "tool/call", "data": {"callId": "c-1"}}) == {
        "kind": "tool/call", "key": "c-1", "key_path": "data.callId"
    }
    assert log.row_identity(
        {"type": "tool/result", "data": {"message": {"toolCallId": "c-2"}}}
    ) == {"kind": "tool/result", "key": "c-2", "key_path": "data.message.toolCallId"}
    fallback = log.row_identity({
        "type": "tool/result",
        "data": {"message": {"source": {"callId": "c-3"}}},
    })
    assert fallback == {"kind": "tool/result", "key": "c-3",
                        "key_path": "data.message.source.callId"}
    assert log.row_identity({"type": "turn/start", "data": {}}) is None
    missing = log.row_identity({"type": "assistant/message", "data": {"message": {}}})
    assert missing["key"] is None


def test_session_chain_parent_unknown_and_cycle():
    chain = log.session_chain({
        "A": None,
        "B": "A",
        "C": "B",
        "D": "missing",
        "E": "E",
        "F": "G",
        "G": "F",
    })
    assert chain["chains"]["A"] == {"root": "A", "depth": 0, "path": ["A"], "status": "ok"}
    assert chain["chains"]["B"]["root"] == "A" and chain["chains"]["B"]["depth"] == 1
    assert chain["chains"]["C"]["root"] == "A" and chain["chains"]["C"]["depth"] == 2
    assert chain["chains"]["D"] == {"root": "D", "depth": 0, "path": ["D"],
                                    "status": "parent-unknown"}
    assert chain["chains"]["E"]["status"] == "cycle"
    assert chain["chains"]["F"]["status"] == "cycle"
    assert chain["chains"]["F"]["root"] == "F"
    assert chain["counts"] == {"parentUnknown": 1, "cycle": 2, "cycleSessions": 3}


def test_discover_sources_uses_dsh_source_and_filter(tmp_path):
    project = fx.make_project(tmp_path)
    fx.write_session(project["project_dir"], fx.sid(1), _simple_rows(fx.sid(1)), bare=False)
    fx.write_session(project["project_dir"], fx.sid(2), _simple_rows(fx.sid(2)), bare=True)
    mapping = {str(project["project_dir"]): str(project["repo"])}
    sources = log.discover_sources(mapping)
    assert {item["sessionId"] for item in sources} == {fx.sid(1), fx.sid(2)}
    assert sources[0]["version"] == "v4"
    assert any(item["subagent"] for item in sources)  # 裸 id 目录 = subagent 形态

    filtered = log.discover_sources(mapping, session_filter=[fx.sid(1)])
    assert [item["sessionId"] for item in filtered] == [fx.sid(1)]
    prefixed = log.discover_sources(mapping, session_filter=[fx.sid(2)[:8]])
    assert [item["sessionId"] for item in prefixed] == [fx.sid(2)]


def test_bad_argument_free_helpers(tmp_path):
    with pytest.raises(FileNotFoundError):
        log.source_identity(tmp_path / "nope.zstd")
