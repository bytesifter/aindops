#!/usr/bin/env python3
"""dsh_source —— DSH 状态面的项目锚点与会话目录发现（只读，纯标准库）

职责边界：
  - 宿主探测：`<master_dir>/.dsh/andops.yaml` 命中即 DSH 装配面。
  - 项目锚点：`~/.dsh/sessions/<mangled-cwd>/` 是 cwd 的投影；目录名快路径 +
    首帧/投影 cwd 校验，碰撞 fail-closed（返回 `ambiguous`）。
  - 会话目录：同时接受 top-level `session-<id>/` 与 subagent 裸 `<id>/` 两形态；
    只读文件名与首帧，不写、不删、不调用宿主 CLI。

按 D8：版本前缀不是 `session.v4` 时记 `format-unknown`，由调用方决定降级；
本模块只返回探测结果，不吞错。
"""

import json
import os
import re
from pathlib import Path

UUID_RE = re.compile(
    r"^(?:session-)?([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$"
)
SESSION_FILE_RE = re.compile(r"^session\.v(\d+)\.jsonl\.zstd$")
SUPPORTED_VERSION = "v4"


def normalize(p):
    """目录 / 路径统一正斜杠（与 inventory 的 normalize 同口径）。"""
    if not p:
        return p
    return str(p).replace("\\", "/").rstrip("/")


def norm_key(p):
    return normalize(p).lower()


def dsh_home(home=None):
    return Path(home or os.environ.get("DSH_HOME") or (Path.home() / ".dsh"))


def detect_host(master_dir):
    """DSH 装配面判定：`.dsh/aindops.yaml`（新名）或 `.dsh/andops.yaml`（旧名兼容）存在即 dsh。"""
    base = Path(master_dir) / ".dsh"
    return "dsh" if (base / "aindops.yaml").is_file() or (base / "andops.yaml").is_file() else None


def mangled_name(cwd):
    """cwd → DSH 会话目录名（`D:\\code\\andops` → `--D-code-andops--`）。"""
    body = normalize(cwd).replace(":", "").replace("/", "-")
    return f"--{body}--"


def session_id(name):
    """目录 / 文件名 → 归一 session id（剥可选 `session-` 前缀）；非会话名返回 None。"""
    m = UUID_RE.match(str(name))
    return m.group(1) if m else None


def session_file(dirpath):
    """返回 (文件路径, 版本) 或 (None, reason)。"""
    p = Path(dirpath)
    for f in sorted(p.glob("session.v*.jsonl.zstd")):
        m = SESSION_FILE_RE.match(f.name)
        if m:
            return f, "v" + m.group(1)
    return None, "missing"


def read_first_frame(path):
    """读取压缩会话文件的第一帧（仅首行），返回 dict 或 None。

    优先 Python 3.14 stdlib `compression.zstd`，其次可选 `zstandard` 包；
    两者都不可用时返回 None（调用方记因，不臆断字段）。
    """
    p = Path(path)
    try:
        raw = p.read_bytes()
    except OSError:
        return None
    line = None
    try:
        from compression import zstd  # Python 3.14+ 标准库

        line = zstd.decompress(raw).split(b"\n", 1)[0]
    except Exception:
        try:
            import zstandard  # 开发机可选依赖

            with p.open("rb") as fh:
                reader = zstandard.ZstdDecompressor().stream_reader(fh)
                chunk = reader.read(8192)
                if b"\n" not in chunk:
                    chunk = reader.read()
                line = chunk.split(b"\n", 1)[0]
        except Exception:
            return None
    try:
        return json.loads(line.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None


def _projection_cwd(dsh_root, sid):
    """投影缓存里的 identity.cwd（无投影返回 None）。"""
    cache = dsh_root / "storages" / "session_projcache" / "sessions"
    for name in (f"session-{sid}.json", f"{sid}.json"):
        p = cache / name
        if not p.is_file():
            continue
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
            cwd = rec.get("record", {}).get("identity", {}).get("cwd")
            if cwd:
                return normalize(cwd)
        except (OSError, ValueError):
            continue
    return None


def _dir_cwds(dirpath, dsh_root):
    """目录内各会话的 cwd 集合：首帧优先，失败用投影兜底。"""
    out = set()
    for entry in sorted(Path(dirpath).iterdir()):
        if not entry.is_dir():
            continue
        sid = session_id(entry.name)
        if not sid:
            continue
        f, _ = session_file(entry)
        if not f:
            continue
        frame = read_first_frame(f) or {}
        cwd = frame.get("cwd") or _projection_cwd(dsh_root, sid)
        if cwd:
            out.add(norm_key(cwd))
    return out


def resolve_project(master_dir, home=None):
    """解析 DSH 项目会话根目录。

    返回 (project_dir, reason)：
      - 命中：`(<~/.dsh/sessions/<mangled>>, None)`
      - `(<None>, "not-found" | "ambiguous" | "unverified" | "no-session-root")`
    """
    root = dsh_home(home) / "sessions"
    if not root.is_dir():
        return None, "no-session-root"
    target = norm_key(master_dir)
    expected = root / mangled_name(master_dir)
    hits = []
    candidates = [expected] if expected.is_dir() else sorted(p for p in root.iterdir() if p.is_dir())
    for d in candidates:
        cwds = _dir_cwds(d, dsh_home(home))
        if not cwds:
            # 目录存在但没有任何可读 cwd：候选但不可验证（D4 fail-closed）
            if d == expected:
                hits.append((d, "unverified"))
            continue
        if target in cwds:
            hits.append((d, None))
        elif d == expected:
            hits.append((d, "mismatch"))
    if not hits:
        return None, "not-found"
    if len(hits) > 1:
        return None, "ambiguous"
    return hits[0][0], hits[0][1]


def project_session_dirs(master_dir, home=None):
    """本仓会话目录集：master ∪ 现存 `.agents/worktrees/*` ∪ **前缀归属的孤儿目录**。

    返回 `({目录 Path: worktree 路径 | None}, reason)`：
      - `None` = 该目录属本项目（mangled 名以本项目锚点前缀开头）但**不对应任何现存工作树**
        （典型：工作树已被回收，F-157）；调用方据此照常扫目录、保留原始 cwd；
      - reason ∈ `None`（命中）/ `no-session-root` / `not-found`；
      - 前两源由 `mangled_name` **正向计算**、只收实际存在的目录；第三源为全域枚举后按
        **前缀 + 分隔符边界**归属（不做反解），相邻项目（如 `--D-code-andops2--`）不被误收；
        cwd 校验与逐类记因归调用方（`dsh_sessions.scan` 读首帧后判定）。
    """
    root = dsh_home(home) / "sessions"
    if not root.is_dir():
        return {}, "no-session-root"
    master_n = normalize(master_dir)
    known = [master_n]
    wt_root = Path(master_n) / ".agents" / "worktrees"
    if wt_root.is_dir():
        for wt in sorted(wt_root.iterdir()):
            if wt.is_dir():
                known.append(normalize(wt))
    pairs = {}
    for cwd in known:
        d = root / mangled_name(cwd)
        if d.is_dir():
            pairs[d] = cwd
    # 第三源：全域前缀归属（含已删工作树的孤儿目录）
    prefix = mangled_name(master_n)[:-2]  # 去掉尾部 `--`
    for d in sorted(root.iterdir()):
        if not d.is_dir() or d in pairs:
            continue
        name = d.name
        if not name.startswith(prefix):
            continue
        rest = name[len(prefix):]
        if not (rest == "--" or rest.startswith("-")):
            continue  # 分隔符边界：相邻项目 / 前缀撞名一律排除
        pairs[d] = None
    if not pairs:
        return {}, "not-found"
    return pairs, None


def session_dirs(project_dir):
    """枚举项目会话目录：`session-<id>/` 与 subagent `<id>/` 双形态。

    返回 [{id, path, version, session_file, mtime}]；未知版本记 version，目录
    不含 `session.vN.jsonl.zstd` 时跳过（由调用方按 cache-miss 处理）。
    """
    out = []
    pdir = Path(project_dir)
    if not pdir.is_dir():
        return out
    for entry in sorted(pdir.iterdir()):
        if not entry.is_dir():
            continue
        sid = session_id(entry.name)
        if not sid:
            continue
        f, version = session_file(entry)
        if not f:
            continue
        out.append(
            {
                "id": sid,
                "path": entry,
                "session_file": f,
                "version": version,
                "mtime": f.stat().st_mtime,
                "subagent": not entry.name.startswith("session-"),
            }
        )
    return out
