#!/usr/bin/env python3
"""tag_closeout.py——审计格 C6 版本对账（确定性）

断言：每个已发布 tag 区间内的合并提交有对应归档 change 与台账闭环。
机械面只核「归档存在」：对每个区间（t_i..t_{i+1}，末段 t_last..HEAD）取 --merges 提交，
从合并主题提取分支名 token，与 openspec/changes/archive/ 目录名做包含匹配；
匹配不到归档 → 记「缺归档候选」。台账闭环一列机械面不判定（标「未核」，交人工 / AI 复核）。

审计语义：只出候选，[禁止] 修改任何文件；退出码恒为 0（非门禁）。纯标准库实现。

用法:
    python tag_closeout.py [--root <仓库根>] [--format json|text]
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RE_BRANCH = re.compile(r"Merge (?:remote-tracking )?branch '([^']+)'")
RE_SYNC_HINT = re.compile(r"同步主干|sync master|master 同步", re.IGNORECASE)


def classify(subject: str) -> str:
    """合并分类：被合并源为 master / origin/master 或主题含同步字样 → 主干同步（免核）。"""
    m = RE_BRANCH.search(subject or "")
    src = (m.group(1) if m else "").lower()
    if src in ("master", "origin/master") or RE_SYNC_HINT.search(subject or ""):
        return "主干同步"
    return "准入合并"


def git(root: Path, *args) -> str:
    out = subprocess.run(["git", "-C", str(root), *args],
                         capture_output=True, text=True, encoding="utf-8")
    return (out.stdout or "").strip()


def list_tags(root: Path) -> list[str]:
    """tag 按创建日期升序。"""
    out = git(root, "for-each-ref", "refs/tags",
              "--sort=creatordate", "--format=%(refname:short)")
    return [ln for ln in (s.strip() for s in out.splitlines()) if ln]


def list_merges(root: Path, rng: str) -> list[dict]:
    out = git(root, "log", rng, "--merges", "--format=%h|%cs|%s")
    rows = []
    for ln in (s.strip() for s in out.splitlines()):
        if not ln:
            continue
        parts = ln.split("|", 2)
        if len(parts) == 3:
            rows.append({"commit": parts[0], "date": parts[1], "subject": parts[2]})
    return rows


def archive_dirs(root: Path) -> list[str]:
    base = root / "openspec" / "changes" / "archive"
    if not base.is_dir():
        return []
    return [p.name for p in base.iterdir() if p.is_dir()]


def match_archive(subject: str, archives: list[str]) -> str | None:
    """合并主题的分支名末段与归档目录名做包含匹配；命中返回目录名。"""
    m = RE_BRANCH.search(subject or "")
    token = m.group(1).split("/")[-1].lower() if m else None
    if not token:
        return None
    for a in archives:
        low = a.lower()
        if token in low or low.endswith(token):
            return a
    return None


def collect(root: Path) -> list[dict]:
    tags = list_tags(root)
    archives = archive_dirs(root)
    ranges: list[str] = []
    for i in range(len(tags) - 1):
        ranges.append(f"{tags[i]}..{tags[i + 1]}")
    if tags:
        ranges.append(f"{tags[-1]}..HEAD")

    rows = []
    for rng in ranges:
        for mg in list_merges(root, rng):
            kind = classify(mg["subject"])
            arch = match_archive(mg["subject"], archives) if kind == "准入合并" else None
            rows.append({
                "range": rng, "commit": mg["commit"], "date": mg["date"],
                "subject": mg["subject"], "kind": kind,
                "archive_match": arch,
                "finding": kind == "准入合并" and arch is None,
                "closeout": ("随归档行核对" if arch
                             else "免核（主干同步合并，非准入）" if kind == "主干同步"
                             else "未核（缺归档候选，人工 / AI 复核）"),
            })
    rows.sort(key=lambda r: (not r["finding"], r["range"], r["commit"]))
    return rows


def main():
    ap = argparse.ArgumentParser(description="C6 tag 区间对账候选表（审计，非门禁）")
    ap.add_argument("--root", default=".", help="仓库根（默认当前目录）")
    ap.add_argument("--format", choices=["json", "text"], default="text")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    tags = list_tags(root)
    rows = collect(root)
    n_find = sum(1 for r in rows if r["finding"])

    if args.format == "json":
        print(json.dumps({
            "root": str(root), "tags": tags, "scanned": len(rows),
            "findings": n_find, "rows": rows,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"tags {len(tags)} 个，区间合并 {len(rows)} 条，C6 候选 {n_find} 条")
        for r in rows:
            mark = "缺归档候选" if r["finding"] else f"归档 {r['archive_match']}"
            print(f"  [{r['range']}] {r['commit']} {r['subject']}  → {mark}；台账：{r['closeout']}")
        if not rows:
            print("  无区间合并（或无 tag）")

    sys.exit(0)


if __name__ == "__main__":
    main()
