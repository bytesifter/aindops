#!/usr/bin/env python3
"""check_host_boundary_rows 的行集守卫回归（F-151 摘除预留白名单后）。

不依赖真实仓库：用临时 root 构造最小契约 + 边界表，子进程跑真实 checker。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

CHECKER = Path(__file__).resolve().parent / "check_host_boundary_rows.py"

CONTRACT = """# 契约

## 二、A 对象生命周期表

| object_type | lifetime | owner | produced_by | consumed_by | close_disposition | identity_kind | identity_pattern | authority | validation |
|---|---|---|---|---|---|---|---|---|---|
| session | ephemeral | host | qualify | merge | archive | session-id | top-level | inv | archivedSessionIds |
| child-session | ephemeral | host | 宿主编排 | merge | cascade | child-session-id | subagent | inv | validate-identity |

## 三、B 动作表

| action_id | phase | consumes | produces | executor | requires | requirement | skip_policy | evidence | failure |
|---|---|---|---|---|---|---|---|---|---|
| archive-session | admit | session / child-session | 已归档 | host | handoff | required | 无 | ids | blocked-host |
| cascade | admit / tidy / discard | child-session | archived / deleted | host | archive-session | required | 父不在 → blocked-host | ids | blocked-host |
"""

BOUNDARY_HEAD = """# 边界表

## 三、触达区

| 行 | 种类 | 供给/创建 | 观测/盘点 | 固化裁决 | 归档/回收执行 | 时机触发 | 授权 | 例外注记 |
|---|---|---|---|---|---|---|---|---|
"""

SESSION_ROW = (
    "| session | 对象 | N/A（宿主生成） | 宿主通道 | AINDops面 | 宿主通道 | AINDops面 | AINDops面 | 注记 |"
)
CHILD_ROW = (
    "| child-session | 对象 | N/A（宿主生成，随父编排） | 宿主通道 | AINDops面 | "
    "N/A（随父级联） | N/A（随父） | AINDops面 | 注记 |"
)
EXTRA_ROW = (
    "| ghost-object | 对象 | N/A（宿主生成） | 宿主通道 | AINDops面 | 宿主通道 | AINDops面 | AINDops面 | 注记 |"
)


def _build(root: Path, boundary_rows: list[str]) -> Path:
    ref = root / "skills" / "_shared" / "references"
    ref.mkdir(parents=True)
    (ref / "lifecycle-object-contract.md").write_text(CONTRACT, encoding="utf-8")
    (ref / "host-boundary.md").write_text(
        BOUNDARY_HEAD + "\n".join(boundary_rows) + "\n", encoding="utf-8"
    )
    return root


def _run(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CHECKER), str(root)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def test_missing_row_rejected(tmp_path: Path):
    """A 表有 child-session、边界表缺该行 → 红。"""
    _build(tmp_path, [SESSION_ROW])
    proc = _run(tmp_path)
    assert proc.returncode == 1, proc.stdout
    assert "未在边界表立行" in proc.stdout
    assert "child-session" in proc.stdout


def test_extra_row_rejected(tmp_path: Path):
    """边界表对象行不在 A 表闭集 → 红（白名单已摘除，无豁免）。"""
    _build(tmp_path, [SESSION_ROW, CHILD_ROW, EXTRA_ROW])
    proc = _run(tmp_path)
    assert proc.returncode == 1, proc.stdout
    assert "不在 A 表闭集" in proc.stdout
    assert "ghost-object" in proc.stdout


def test_closed_set_passes(tmp_path: Path):
    """A 表对象行与边界表对象行一一对应 → 绿。"""
    _build(tmp_path, [SESSION_ROW, CHILD_ROW])
    proc = _run(tmp_path)
    assert proc.returncode == 0, proc.stdout
    assert "对象行=2" in proc.stdout
