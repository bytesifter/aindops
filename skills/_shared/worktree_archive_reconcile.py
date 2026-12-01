#!/usr/bin/env python3
"""worktree_archive_reconcile —— worktree change 对 master 归档的核销（共享权威，纯标准库）

对 worktree 侧报「未完成」的 change，在 master 执行入口的 `openspec/changes/archive/`
按目录名匹配同名归档（命名约定 `YYYY-MM-DD-<change>/`），统计归档 `tasks.md` 勾选数。
worktree 侧「未完成」若是滞后副本（本地 openspec 状态未随 master 前进），归档侧应全勾——
据此核销，防止把滞后副本误判为实质未完成（校准集：worktree 0/23 vs master 归档 23/23）。

三态（verdict）：
  - `reconciled`     恰好一个同名归档，且归档 tasks 全勾（done == total > 0）
                     -> worktree 侧「未完成」信号作废（滞后副本，E4 候选）
  - `not-reconciled` 无同名归档 -> worktree 侧信号成立（真实未完成 / 未收口）
  - `undecidable`    双判据（目录名匹配 + 勾选数）任一存疑，交人判，[禁止] 臆断：
                     多个同名归档 / 归档 tasks.md 缺失或为空（total 0）/
                     归档本身未全勾（admit 侧缺陷信号）

只读：仅读 master 归档文件系统，[禁止] 任何写操作。与 worktree 侧任务完成度
（`worktree_inventory.worktree_change_tasks`，cwd=worktree 的 openspec list --json）
配合使用：worktree 侧给「本地报数」，本模块给「归档对照」，消费方（aind-worktree-audit
L2）合成核销结论——本模块不做合成。

用法:
    python worktree_archive_reconcile.py --master-dir <dir> --change <name> [--change <name> ...]
"""

import argparse
import json
import re
import sys
from pathlib import Path

import worktree_merge_check

ARCHIVE_REL = "openspec/changes/archive"

# 归档目录名：`YYYY-MM-DD-<change>`；<change> 自身可含连字符，
# 故按「日期前缀剥除后 == change 名」精确匹配（防止 `-machine-115` 误匹配
# `...-rebind-andops-machine-115` 这类后缀撞名）
_DATE_PREFIX = re.compile(r"\d{4}-\d{2}-\d{2}-(.+)\Z")


def find_archive_dirs(master_dir, change_name):
    """同名归档目录清单：`<date>-<name>`（剥日期后精确同名）或裸 `<name>`，按名排序。

    无归档根目录 / change 名为空 -> []。
    """
    if not change_name:
        return []
    archive_root = Path(master_dir) / ARCHIVE_REL
    if not archive_root.is_dir():
        return []
    hits = []
    for entry in sorted(archive_root.iterdir()):
        if not entry.is_dir():
            continue
        m = _DATE_PREFIX.match(entry.name)
        exact = m.group(1) if m else entry.name
        if exact == change_name:
            hits.append(entry.name)
    return hits


def reconcile_change(master_dir, change_name):
    """单 change 核销三态 -> {change, verdict, reason, archive_dir, archive_tasks}。

    `archive_tasks` 为归档侧 `{total, done, incomplete}`（勾选数经
    `worktree_merge_check.task_completeness` 计数）；无归档或 tasks.md 缺失时为 None。
    """
    base = {"change": change_name, "archive_dir": None, "archive_tasks": None}
    hits = find_archive_dirs(master_dir, change_name)
    if not hits:
        return {**base, "verdict": "not-reconciled",
                "reason": "master 归档无同名归档（worktree 侧信号成立）"}
    if len(hits) > 1:
        return {**base, "verdict": "undecidable",
                "reason": f"多个同名归档（{'、'.join(hits)}），双判据存疑，交人判"}
    archive_dir = hits[0]
    tasks = worktree_merge_check.task_completeness(Path(master_dir) / ARCHIVE_REL / archive_dir)
    if tasks["total"] <= 0:
        return {**base, "archive_dir": archive_dir, "verdict": "undecidable",
                "reason": f"归档 {archive_dir} 的 tasks.md 缺失或为空（total 0），交人判"}
    if tasks["incomplete"] > 0:
        return {**base, "archive_dir": archive_dir, "archive_tasks": tasks,
                "verdict": "undecidable",
                "reason": f"归档 {archive_dir} 本身未全勾（{tasks['done']}/{tasks['total']}），"
                          "admit 侧存疑，交人判"}
    return {**base, "archive_dir": archive_dir, "archive_tasks": tasks,
            "verdict": "reconciled",
            "reason": f"归档 {archive_dir} 全勾（{tasks['done']}/{tasks['total']}），"
                      "worktree 侧未完成信号作废（滞后副本）"}


def reconcile_changes(master_dir, change_names):
    """批量核销 -> {change_name: 核销结果}。"""
    return {name: reconcile_change(master_dir, name) for name in change_names}


def main():
    ap = argparse.ArgumentParser(description="worktree change 对 master 归档的核销（三态）")
    ap.add_argument("--master-dir", required=True, help="master 执行入口 worktree 目录")
    ap.add_argument("--change", action="append", required=True,
                    help="待核销 change 名（可重复传入多个）")
    a = ap.parse_args()
    print(json.dumps(reconcile_changes(a.master_dir, a.change), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
