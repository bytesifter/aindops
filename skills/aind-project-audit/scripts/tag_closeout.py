#!/usr/bin/env python3
"""tag_closeout.py——审计格 C6 版本对账（确定性）

断言：每个已发布 tag 区间内的合并提交有对应归档 change 与台账闭环。
免核主判据（design.md D1，2026-12-13 lead 裁决修正）：合并提交 M 的对方父 p2
（%P 第二父；单父提交不属合并）∈ HEAD 主干一阶父链（git rev-list --first-parent HEAD
集合成员判定）⇔ 未把侧支内容引入主干 = 主干同步 / 收敛合并，免核；
p2 ∉ 主干链 = 准入合并。拓扑不可用（p2 为空 / 主干链不可得）降级词面兜底
（RE_SYNC_HINT 扩词：合入 master / master 融合 / merge master）。
机械面只核「归档存在」：合并主题与 openspec/changes/archive/ 目录名做包含匹配；
匹配不到归档 → 记「缺归档候选」。台账闭环一列机械面不判定（注记复核条件
= 归档匹配 ∧ 台账承接行，交人工 / AI 复核）。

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
RE_SYNC_HINT = re.compile(r"同步主干|sync master|master 同步|合入 master|master 融合|merge master",
                          re.IGNORECASE)


def git(root: Path, *args) -> str:
    out = subprocess.run(["git", "-C", str(root), *args],
                         capture_output=True, text=True, encoding="utf-8")
    return (out.stdout or "").strip()


def parse_merges_output(out: str) -> list[dict]:
    """解析 git log --merges --format=%h|%cs|%P|%s 输出（%P 为父列表，置于主题前防主题含 | 截断）。"""
    rows = []
    for ln in (s.strip() for s in out.splitlines()):
        if not ln:
            continue
        parts = ln.split("|", 3)
        if len(parts) == 4:
            rows.append({"commit": parts[0], "date": parts[1],
                         "parents": parts[2].split(), "subject": parts[3]})
    return rows


def mainline_chain(root: Path) -> set[str]:
    """HEAD 主干一阶父链全量 sha 集合（design.md D1 修正形态；输出空 = 不可用）。"""
    out = git(root, "rev-list", "--first-parent", "HEAD")
    return set(out.split())


def classify(subject: str, p2: str | None, mainline: set[str] | None) -> tuple[str, str]:
    """合并分类（design.md D1 判定序）：拓扑主判据 → 词面兜底 → 两判均不中 = 准入合并候选。

    返回 (kind, basis)：kind ∈ 主干同步 / 准入合并；
    basis ∈ 拓扑（主干链成员判定决出）/ 词面（p2 缺失降级）/ 不可用降级（主干链不可得降级）。
    """
    if mainline:
        if not p2:
            basis = "词面"
        elif p2 in mainline:
            return "主干同步", "拓扑"
        else:
            return "准入合并", "拓扑"
    else:
        basis = "不可用降级"
    if RE_SYNC_HINT.search(subject or ""):
        return "主干同步", basis
    return "准入合并", basis


def list_tags(root: Path) -> list[str]:
    """tag 按创建日期升序。"""
    out = git(root, "for-each-ref", "refs/tags",
              "--sort=creatordate", "--format=%(refname:short)")
    return [ln for ln in (s.strip() for s in out.splitlines()) if ln]


def list_merges(root: Path, rng: str) -> list[dict]:
    out = git(root, "log", rng, "--merges", "--format=%h|%cs|%P|%s")
    return parse_merges_output(out)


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
    ranges = [f"{tags[i]}..{tags[i + 1]}" for i in range(len(tags) - 1)]
    if tags:
        ranges.append(f"{tags[-1]}..HEAD")

    mainline = mainline_chain(root) or None
    rows = []
    for rng in ranges:
        for mg in list_merges(root, rng):
            parents = mg["parents"]
            if len(parents) < 2:
                # 父数 < 2 不属合并形态：按候选处理并注记，不静默免核（design.md 风险条目）
                kind, basis, p2 = "准入合并", "非合并", ""
            else:
                p2 = parents[1]
                kind, basis = classify(mg["subject"], p2, mainline)
            arch = match_archive(mg["subject"], archives) if kind == "准入合并" else None
            rows.append({
                "range": rng, "commit": mg["commit"], "date": mg["date"],
                "subject": mg["subject"], "parents": len(parents), "p2": p2,
                "kind": kind, "basis": basis, "archive_match": arch,
                "finding": kind == "准入合并" and arch is None,
                "closeout": ("随归档行核对（复核条件 = 归档匹配 ∧ 台账承接行）" if arch
                             else "免核（主干同步合并，非准入）" if kind == "主干同步"
                             else "未核（缺归档候选；复核条件 = 归档匹配 ∧ 台账承接行）"),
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
            print(f"  [{r['range']}] {r['commit']} {r['subject']}"
                  f"  → {mark}；依据：{r['basis']}；台账：{r['closeout']}")
        if not rows:
            print("  无区间合并（或无 tag）")

    sys.exit(0)


if __name__ == "__main__":
    main()
