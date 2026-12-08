#!/usr/bin/env python3
"""会话日志合成夹具（test_dsh_session_log / test_context_cost_ledger 共用）。

只造**读取面所需的形状**：首帧 session、带 `time` 的事件、D3 身份键字段；
支持多 zstd 帧、截断尾帧、未知版本、父子链与分叉副本。
压缩后端与生产读取器同序：Python 3.14+ stdlib `compression.zstd` 优先，`zstandard` 兜底。
时间一律用真实 epoch 毫秒量级（BASE 起偏移），便于 `--until` 的 ISO / ms 两种入参。
"""

import json
from pathlib import Path

try:
    from compression import zstd as _zstd  # Python 3.14+ stdlib
    _STDLIB_ZSTD = True
except ImportError:  # pragma: no cover - 开发机 Python 3.12
    import pytest

    _zstd = pytest.importorskip("zstandard")
    _STDLIB_ZSTD = False

BASE = 1_700_000_000_000


def sid(n):
    """确定性 UUID 形态（session_id 正则接受十六进制；首段也随 n 变化，便于前缀过滤）。"""
    return "0000000%x-0000-4000-8000-%012x" % (n, n)


def msg(n):
    return "msg-%03d" % n


def user_id(n):
    return "user-%03d" % n


def call_id(n):
    return "call-%03d" % n


def mangled(path):
    body = str(path).replace("\\", "/").replace(":", "").replace("/", "-")
    return "--%s--" % body


def make_project(tmp_path, repo_name="repo"):
    """建立 {home, repo, project_dir}；project_dir 已创建。"""
    home = Path(tmp_path) / ".dsh"
    repo = Path(tmp_path) / repo_name
    repo.mkdir(parents=True, exist_ok=True)
    project_dir = home / "sessions" / mangled(repo)
    project_dir.mkdir(parents=True, exist_ok=True)
    return {"home": home, "repo": repo, "project_dir": project_dir}


def _compress_frame(payload):
    """产出一个完整 zstd 帧；stdlib 的 `compress` 会缓冲到 `flush`，zstandard 一次成型。"""
    compressor = _zstd.ZstdCompressor()
    if _STDLIB_ZSTD:
        return compressor.compress(payload) + compressor.flush()
    return compressor.compress(payload)


def encode_rows(rows, frame_splits=None):
    """行 -> 多帧 zstd 字节；每个分片独立压缩为一个完整帧。"""
    if not rows:
        return b""
    if frame_splits is None:
        frame_splits = [len(rows)]
    out, pos = b"", 0
    for count in frame_splits:
        chunk = rows[pos:pos + count]
        payload = b"".join(
            json.dumps(row, ensure_ascii=False).encode("utf-8") + b"\n" for row in chunk
        )
        out += _compress_frame(payload)
        pos += count
    if pos < len(rows):
        rest = b"".join(
            json.dumps(row, ensure_ascii=False).encode("utf-8") + b"\n"
            for row in rows[pos:]
        )
        out += _compress_frame(rest)
    return out


def write_session(project_dir, session_id, rows, version="v4", frame_splits=None,
                  truncate_tail=0, bare=False):
    """写一个会话目录 + `session.<version>.jsonl.zstd`；返回文件路径。"""
    name = session_id if bare else "session-" + session_id
    directory = Path(project_dir) / name
    directory.mkdir(parents=True, exist_ok=True)
    payload = encode_rows(rows, frame_splits)
    if truncate_tail:
        payload = payload[:-truncate_tail]
    path = directory / ("session.%s.jsonl.zstd" % version)
    path.write_bytes(payload)
    return path


def write_raw(project_dir, session_id, payload, version="v4", bare=False):
    name = session_id if bare else "session-" + session_id
    directory = Path(project_dir) / name
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ("session.%s.jsonl.zstd" % version)
    path.write_bytes(payload)
    return path


def session_header(session_id, created_at, parent=None, origin="user", seeded=False,
                   depth=0, version=4, cwd="D:\\code\\andops"):
    return {
        "type": "session",
        "version": version,
        "id": "session-" + session_id,
        "createdAt": created_at,
        "cwd": cwd,
        "parentSession": "session-" + parent if parent else None,
        "origin": origin,
        "isSeeded": seeded,
        "delegationDepth": depth,
        "agentPreset": "standard",
    }


def turn_start(turn, time):
    return {"type": "turn/start", "seq": 0, "time": time, "data": {"turn": turn}}


def user_row(uid, kind, text, time, turn=None, extra=None):
    data = {
        "content": [{"type": "text", "text": text}],
        "source": {"kind": kind},
        "role": "user",
        "id": uid,
    }
    if extra:
        data.update(extra)
    return {"type": "user/message", "seq": 0, "time": time, "data": data}


def assistant_row(mid, turn, step, input_tokens=0, output_tokens=0, cache_read=0,
                  cache_write=None, time=0, total=None, negative=False):
    usage = {
        "inputTokens": input_tokens,
        "outputTokens": output_tokens,
        "cacheReadTokens": cache_read,
        "totalTokens": (input_tokens + output_tokens + cache_read
                        + (cache_write or 0)) if total is None else total,
    }
    if cache_write is not None:
        usage["cacheWriteTokens"] = cache_write
    if negative:
        usage["inputTokens"] = -1
    return {
        "type": "assistant/message",
        "seq": 0,
        "time": time,
        "data": {
            "turn": turn,
            "step": step,
            "message": {"role": "assistant", "id": mid,
                        "content": [{"type": "text", "text": "ok"}]},
            "usage": usage,
        },
    }


def tool_call(number, turn, step, name, time):
    return {
        "type": "tool/call",
        "seq": 0,
        "time": time,
        "data": {"turn": turn, "step": step, "callId": call_id(number),
                 "name": name, "arguments": "{}"},
    }


def tool_result(number, text, time, turn=1, step=1, fallback_source=False):
    message = {
        "role": "tool",
        "toolCallId": None if fallback_source else call_id(number),
        "source": {"kind": "tool", "callId": call_id(number)},
        "content": [{"type": "text", "text": text}],
        "id": "res-%03d" % number,
    }
    return {
        "type": "tool/result",
        "seq": 0,
        "time": time,
        "data": {"turn": turn, "step": step, "message": message},
    }


def system_row(text, time, turn=1, step=1):
    return {
        "type": "system/message",
        "seq": 0,
        "time": time,
        "data": {"turn": turn, "step": step,
                 "message": {"role": "system", "content": [{"type": "text", "text": text}]}},
    }


def user_bytes(row):
    """与 context_cost_ledger 相同的 `user/message.data` 字节口径。"""
    return len(json.dumps(row["data"], ensure_ascii=False).encode("utf-8"))


def tool_text_bytes(text):
    return len(text.encode("utf-8"))
