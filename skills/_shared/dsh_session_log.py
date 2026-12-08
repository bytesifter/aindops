#!/usr/bin/env python3
"""dsh_session_log —— DSH 会话日志的只读读取面（流式多帧 zstd + 逐行 JSON）

职责边界（design D6，change derive-context-cost-ledger）：
  - **只做读取面**：目录发现（复用 `dsh_source.project_session_dirs` /
    `session_dirs`）、首帧元数据、流式逐行、源身份（size / mtime / sha256）、
    事件身份键（`row_identity`）、父子链（`session_chain`）。
  - **不承载** usage 解释、注入字节口径、指标名、去重归属策略与任何输出格式；
    那些属于 `context_cost_ledger.py`（D-44 口径）。
  - D-46 只允许对本模块做**加性扩展**（新增函数或返回字段），不得改变既有语义。

读取口径：
  - 先读压缩字节（单文件通常 < 2MB）→ sha256；再交给解码后端流式逐行，
    不整段解压后 `.read().split("\\n")`。
  - `zstandard` 后端必须 `stream_reader(..., read_across_frames=True)` + `io.BufferedReader`
    （`ZstdDecompressionReader.readline` 直接调用会抛 `io.UnsupportedOperation`）。
  - Python 3.14 可走 stdlib `compression.zstd.ZstdFile`（原生支持多帧）。
  - `cutoff_ms`：读到第一条 `time > cutoff` 即早停（等于 cutoff 的行计入）；若此前已
    观测到时间回退，则改为读完并记 `non-monotonic-time`（回退行按行时间判定）。
  - 首帧必须是 `type == "session"`；文件名版本不是 `v4` 或首帧版本不符记
    `format-unknown`，[禁止] 猜字段。
  - 逐源状态：`ok / tail-incomplete / decode-error / format-unknown / empty`；
    截断尾帧（末行无换行 / 末行 JSON 不完整 / 解码异常且已有行）记 `tail-incomplete`，
    已解行保留；解码依赖完全不可用时由 `decoder_info()` 抛 `DecoderUnavailable`。

退出码（CLI 由 `context_cost_ledger.py` 定义）：本模块不提供 `__main__`。
"""

import hashlib
import io
import json
import re
import sys
from pathlib import Path

import dsh_source

SUPPORTED_VERSION = "v4"
STATUSES = ("ok", "tail-incomplete", "decode-error", "format-unknown", "empty")

# D3 身份键：事件类型 -> (字段路径, 字段路径字面量)。tool/result 有回退路径。
IDENTITY_FIELDS = {
    "assistant/message": (("data", "message", "id"), "data.message.id"),
    "user/message": (("data", "id"), "data.id"),
    "tool/call": (("data", "callId"), "data.callId"),
    "tool/result": (("data", "message", "toolCallId"), "data.message.toolCallId"),
}
TOOL_RESULT_FALLBACK = (("data", "message", "source", "callId"), "data.message.source.callId")


class DecoderUnavailable(RuntimeError):
    """两个 zstd 解码后端都不可用（调用方应退出 4，[禁止] 静默返回空账）。"""


_BACKEND = None


def _build_backend():
    """探测解码后端；stdlib 优先（与 dsh_source 口径一致），`zstandard` 兜底。"""
    errors = []
    try:
        from compression import zstd as _zstd  # Python 3.14+ stdlib

        def _open(raw):
            # ZstdFile 原生支持多帧，且是可迭代的 BufferedIOBase
            return _zstd.ZstdFile(io.BytesIO(raw), "rb")

        def _complete(raw):
            rest, frames = raw, 0
            while rest:
                decompressor = _zstd.ZstdDecompressor()
                try:
                    decompressor.decompress(rest)
                except Exception:
                    return False
                frames += 1
                if not getattr(decompressor, "eof", True):
                    return False
                nxt = getattr(decompressor, "unused_data", b"") or b""
                if not nxt:
                    return True
                if len(nxt) >= len(rest):
                    return False
                rest = nxt
            return frames > 0

        return {
            "backend": "compression.zstd",
            "version": "stdlib %d.%d" % (sys.version_info.major, sys.version_info.minor),
            "open": _open,
            "complete": _complete,
        }
    except ImportError as exc:  # pragma: no cover - 宿主为 Python 3.12
        errors.append("compression.zstd: %s" % exc)
    try:
        import zstandard as _zstandard

        def _open(raw):
            reader = _zstandard.ZstdDecompressor().stream_reader(
                io.BytesIO(raw), read_across_frames=True
            )
            # readline / 迭代直接调用会抛 io.UnsupportedOperation，必须包 BufferedReader
            return io.BufferedReader(reader)

        def _complete(raw):
            # 截断的末帧可能被 stream_reader 静默当作 EOF（不抛异常、不产出残行），
            # 因此 EOF 后逐帧验证：每帧必须 eof 且能交出 unused_data 的剩余帧。
            rest, frames = raw, 0
            while rest:
                decompressor = _zstandard.ZstdDecompressor()
                obj = decompressor.decompressobj()
                try:
                    obj.decompress(rest)
                except Exception:
                    return False
                frames += 1
                if not obj.eof:
                    return False
                nxt = obj.unused_data or b""
                if not nxt:
                    return True
                if len(nxt) >= len(rest):
                    return False
                rest = nxt
            return frames > 0

        return {
            "backend": "zstandard",
            "version": str(getattr(_zstandard, "__version__", "unknown")),
            "open": _open,
            "complete": _complete,
        }
    except ImportError as exc:
        errors.append("zstandard: %s" % exc)
    raise DecoderUnavailable("zstd 解码后端不可用：%s" % "；".join(errors) if errors else "zstd 解码后端不可用")


def decoder_info():
    """返回 {"backend", "version"}；两后端都不可用时抛 DecoderUnavailable。"""
    global _BACKEND
    if _BACKEND is None:
        _BACKEND = _build_backend()
    return {"backend": _BACKEND["backend"], "version": _BACKEND["version"]}


def file_version(path):
    """文件名 `session.v<N>.jsonl.zstd` -> `v<N>`；不匹配返回 `unknown`。"""
    m = dsh_source.SESSION_FILE_RE.match(Path(path).name)
    return "v" + m.group(1) if m else "unknown"


def source_identity(path, raw=None):
    """源文件身份：{"sizeBytes", "mtimeNs", "sha256"}（只读）。

    `raw` 已由调用方读入时复用，避免二次读盘；`sizeBytes` 取本次实际读到的
    字节数（与 sha256 同一份内容），不取 stat 尺寸，避免读取期间追加导致
    「尺寸与哈希不对应」。源不可读时抛 OSError。
    """
    p = Path(path)
    stat = p.stat()
    if raw is None:
        raw = p.read_bytes()
    return {
        "sizeBytes": len(raw),
        "mtimeNs": stat.st_mtime_ns,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def _norm_ref(value):
    """会话 id 归一：剥 `session-` 前缀；非 UUID（夹具 / 旧形态）原样保留。"""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    m = dsh_source.UUID_RE.match(text)
    return m.group(1) if m else text


def _nested(value, path):
    cur = value
    for key in path:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
    return cur if cur not in ("", None) else None


def row_identity(row):
    """事件身份键（D3，D-46 契约样例）。

    返回 `{"kind", "key", "key_path"}`：
      - `assistant/message` -> `data.message.id`
      - `user/message`      -> `data.id`
      - `tool/call`         -> `data.callId`
      - `tool/result`       -> `data.message.toolCallId`，缺省回退
        `data.message.source.callId`
    非身份事件（`turn/start` / `system/message` 等）返回 None；
    身份事件缺 id 时仍返回 dict 但 `key is None`（调用方记 `identity-missing`，
    不得伪造 id）。
    """
    if not isinstance(row, dict):
        return None
    kind = row.get("type")
    if kind not in IDENTITY_FIELDS:
        return None
    path, path_text = IDENTITY_FIELDS[kind]
    key = _nested(row, path)
    if key is None and kind == "tool/result":
        path, path_text = TOOL_RESULT_FALLBACK
        key = _nested(row, path)
    if isinstance(key, (int, float)) and not isinstance(key, bool):
        key = str(key)
    if key is not None and not isinstance(key, str):
        key = None
    return {"kind": kind, "key": key, "key_path": path_text}


def session_chain(parent_ids):
    """父子链：`parent_ids` 为 {sessionId: parentSession|None}。

    返回 `{"chains": {sid: {"root", "depth", "path", "status"}}, "counts":
    {"parentUnknown", "cycle", "cycleSessions"}}`：
      - `status=ok`：上溯到无父会话的顶层；
      - `parent-unknown`：父 id 不在样本集（父日志已删 / 跨项目），上溯停止，
        root = 当前最高已知节点（不伪造根）；
      - `cycle`：成环，停止上溯；root 取环内字典序最小 id（确定性并列规则），
        `depth` 为已走边数；`counts.cycle` 记**环组数**而非会话数（避免成环成员重复计）。
    缺父与成环都不递归展开，[禁止] 无限上溯。
    """
    mapping = {}
    for raw_sid, raw_parent in parent_ids.items():
        sid = _norm_ref(raw_sid)
        if sid:
            mapping[sid] = _norm_ref(raw_parent)
    chains, cycles = {}, set()
    for sid in mapping:
        path, seen = [], {}
        cur, status, root, depth = sid, "ok", sid, 0
        while True:
            if cur in seen:
                segment = path[seen[cur]:]
                root = min(segment) if segment else cur
                status = "cycle"
                cycles.add(frozenset(segment))
                depth = len(path) - 1
                break
            seen[cur] = len(path)
            path.append(cur)
            parent = mapping.get(cur)
            if not parent or parent not in mapping:
                root = cur
                status = "ok" if not parent else "parent-unknown"
                depth = len(path) - 1
                break
            cur = parent
        chains[sid] = {"root": root, "depth": depth, "path": path, "status": status}
    return {
        "chains": chains,
        "counts": {
            "parentUnknown": sum(1 for c in chains.values() if c["status"] == "parent-unknown"),
            "cycle": len(cycles),
            "cycleSessions": sum(1 for c in chains.values() if c["status"] == "cycle"),
        },
    }


def session_matches(session_id, filters):
    """`--session` 过滤：完整 id 精确匹配，否则按前缀匹配（可重复，任一命中即收）。"""
    if not filters:
        return True
    for raw in filters:
        value = _norm_ref(raw)
        if value and (value == session_id or session_id.startswith(value)):
            return True
    return False


def discover_sources(project_dirs, session_filter=None):
    """会话目录发现（复用 `dsh_source.session_dirs`，不重复实现命名规则）。

    `project_dirs` 可为单目录 / 目录列表 / `{目录: worktree|None}` 映射
    （后者即 `dsh_source.project_session_dirs` 的返回值）。返回按 sessionId
    排序的源清单；未知版本文件仍在清单内（由 `SourceStream` 判 `format-unknown`）。
    """
    if isinstance(project_dirs, dict):
        items = [(Path(p), w) for p, w in project_dirs.items()]
    elif isinstance(project_dirs, (list, tuple, set)):
        items = [(Path(p), None) for p in project_dirs]
    else:
        items = [(Path(project_dirs), None)]
    out = []
    for pdir, worktree in items:
        for entry in dsh_source.session_dirs(pdir):
            sid = entry["id"]
            if not session_matches(sid, session_filter):
                continue
            out.append(
                {
                    "sessionId": sid,
                    "path": Path(entry["session_file"]),
                    "sessionFile": entry["session_file"],
                    "sessionDir": entry["path"],
                    "projectDir": Path(pdir),
                    "worktree": dsh_source.normalize(worktree) if worktree else None,
                    "version": entry["version"],
                    "subagent": entry["subagent"],
                }
            )
    out.sort(key=lambda item: (item["sessionId"], str(item["path"])))
    return out


class SourceStream:
    """单个会话文件的流式逐行读取器（迭代结束后 status 为最终状态）。

    属性：
      - `first_frame`：首帧（type=session）dict 或 None；
      - `status` / `reason`：逐源状态与原因；
      - `rows_seen`：已解析行数（含 cutoff 之外、含首帧）；
      - `rows_included`：已产出（计入 cutoff）行数；
      - `non_monotonic_time`：观测到时间回退；
      - `warnings`：去重的告警名列表；
      - `identity`：`source_identity` 结果；
      - `version`：文件名版本（`v4` / `unknown` / ...）。
    """

    def __init__(self, path, cutoff_ms=None):
        self.path = Path(path)
        self.cutoff_ms = cutoff_ms
        self.version = file_version(self.path)
        self.first_frame = None
        self.status = "ok"
        self.reason = None
        self.rows_seen = 0
        self.rows_included = 0
        self.non_monotonic_time = False
        self.warnings = []
        self.identity = {"sizeBytes": 0, "mtimeNs": 0, "sha256": ""}
        self._reader = None
        self._raw = b""
        self._done = False
        self._first_checked = False
        self._last_time = None
        self._warned = set()
        self._stopped_at_cutoff = False
        try:
            raw = self.path.read_bytes()
            self._raw = raw
            self.identity = source_identity(self.path, raw=raw)
        except OSError as exc:
            self._finish("decode-error", "read-error: %s" % exc)
            return
        if self.version != SUPPORTED_VERSION:
            self._finish("format-unknown", "unsupported-version: %s" % self.version)
            return
        if self.identity["sizeBytes"] == 0:
            self._finish("empty", "zero-byte")
            return
        try:
            self._reader = _BACKEND_OPEN(raw)
        except DecoderUnavailable:
            raise
        except Exception as exc:  # 解码后端初始化失败（非依赖缺失）
            self._finish("decode-error", "decoder-init: %s: %s" % (type(exc).__name__, exc))

    def _warn(self, name):
        if name not in self._warned:
            self._warned.add(name)
            self.warnings.append(name)

    def _finish(self, status, reason=None):
        self.status = status
        self.reason = reason
        self._done = True

    def _read_error(self, exc):
        if self.rows_seen > 0 or self.rows_included > 0:
            self._finish("tail-incomplete", "%s: %s" % (type(exc).__name__, exc))
        else:
            self._finish("decode-error", "%s: %s" % (type(exc).__name__, exc))

    def _next_line(self):
        try:
            return self._reader.readline()
        except Exception as exc:  # zstd / IO 错误
            self._read_error(exc)
            return b""

    def __iter__(self):
        return self

    def __next__(self):
        while not self._done:
            line = self._next_line()
            if line is None:
                line = b""
            if not line:
                if self.rows_seen == 0 and self.status == "ok":
                    self._finish("empty", "no-lines")
                elif self.status == "ok":
                    if not self._stopped_at_cutoff and not _FRAMES_COMPLETE(self._raw):
                        self._finish("tail-incomplete", "incomplete-frame")
                    else:
                        self._finish("ok")
                else:
                    self._done = True
                raise StopIteration
            self.rows_seen += 1
            complete = line.endswith(b"\n")
            if not complete:
                # DSH 每条事件以换行收尾；无换行的末行 = 截断尾帧，[禁止] 当完整行计入
                self._finish("tail-incomplete", "truncated-tail-line")
                raise StopIteration
            try:
                row = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                self._finish("decode-error", "invalid-json: %s" % exc)
                raise StopIteration
            if not isinstance(row, dict):
                self._finish("decode-error", "row-not-object")
                raise StopIteration
            if not self._first_checked:
                self._first_checked = True
                if row.get("type") != "session":
                    self._finish("format-unknown", "first-row-not-session")
                    raise StopIteration
                if row.get("version") not in (None, 4):
                    self._finish("format-unknown", "first-frame-version: %s" % row.get("version"))
                    raise StopIteration
                if not row.get("id"):
                    self._finish("format-unknown", "first-frame-missing-id")
                    raise StopIteration
                self.first_frame = row
                created = row.get("createdAt")
                if (
                    self.cutoff_ms is not None
                    and isinstance(created, (int, float))
                    and created > self.cutoff_ms
                ):
                    self._stopped_at_cutoff = True
                    self._finish("ok", "created-after-cutoff")
                    raise StopIteration
                self.rows_included += 1
                return row
            time_value = row.get("time")
            if not isinstance(time_value, (int, float)) or isinstance(time_value, bool):
                self._warn("time-missing")
                time_value = None
            else:
                if self._last_time is not None and time_value < self._last_time:
                    self.non_monotonic_time = True
                    self._warn("non-monotonic-time")
                self._last_time = time_value
                if self.cutoff_ms is not None and time_value > self.cutoff_ms:
                    if not self.non_monotonic_time:
                        self._stopped_at_cutoff = True
                        self._finish("ok", "cutoff")
                        raise StopIteration
                    continue  # 已观测时间回退：读完，跳过 cutoff 之外的行
            self.rows_included += 1
            return row
        raise StopIteration

    def close(self):
        if self._reader is not None:
            try:
                self._reader.close()
            except Exception:
                pass
            self._reader = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()
        return False


def _BACKEND_OPEN(raw):
    """延迟探测并按后端打开流（模块级函数便于测试替换/打桩）。"""
    decoder_info()
    return _BACKEND["open"](raw)


def _FRAMES_COMPLETE(raw):
    """逐帧验证压缩流完整性（截断末帧检测；依赖后端 complete 能力）。"""
    decoder_info()
    complete = _BACKEND.get("complete")
    if complete is None:
        return True
    return bool(complete(raw))


def iter_rows(path, cutoff_ms=None):
    """返回 `SourceStream`（可迭代，迭代结束后读 `status` / `reason`）。"""
    return SourceStream(path, cutoff_ms=cutoff_ms)


def read_source(path, cutoff_ms=None):
    """读一个会话文件，返回读取面结果 dict（行已收集，供单源聚合使用）。"""
    stream = SourceStream(path, cutoff_ms=cutoff_ms)
    rows = []
    try:
        for row in stream:
            rows.append(row)
    finally:
        stream.close()
    return {
        "path": str(stream.path),
        "version": stream.version,
        "first_frame": stream.first_frame,
        "rows": rows,
        "rows_seen": stream.rows_seen,
        "rows_included": stream.rows_included,
        "status": stream.status,
        "reason": stream.reason,
        "non_monotonic_time": stream.non_monotonic_time,
        "warnings": list(stream.warnings),
        "identity": stream.identity,
    }
