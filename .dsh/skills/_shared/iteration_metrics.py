#!/usr/bin/env python3
"""iteration_metrics —— 迭代效率分析报告的只读复现脚本（纯标准库）

用途：一键复现 `dev-notes/analysis/iteration-efficiency/README.md` §八「可复现命令」
给出的关键数字（窗口内提交数 / rename-aware 耐久源改动分解 / 窗口内归档变更数）。

定位（对应 change add-iteration-efficiency-analysis-report 任务 4.2 的评估结论）：
  - **只读**：仅调用 `git log` 与读取 `openspec/changes/archive/` 目录名，不写任何对象；
  - **非行为路径**：不被任何 `aind-*` skill 引用，不进入任何 skill 的运行时裁决；
    它是团队级分析工具（与分析报告同族），放置于 `_shared/` 仅为共享落点。
  - 口径：排除 `openspec/` 与 `.opencode/skills`（镜像）后统计「耐久源」改动。

用法:
    python iteration_metrics.py [--repo <路径>] [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--json]
默认窗口 = 报告窗口 2026-09-25 .. 2026-10-09（含端点）。
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})")
# 耐久源排除项（与报告 §八 一致）：openspec 产物与 .opencode/skills 镜像副本
EXCLUDES = ["openspec", ".opencode/skills", ".dsh/skills"]


def run(args):
    """执行命令并返回 stdout（跨平台、utf-8 容错）。只读调用方保证。"""
    p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError("命令失败：%s\n%s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def window_commits(repo, since, until):
    """窗口内每日提交数（含 merge），返回 (total, {date: count})。"""
    out = run(["git", "-C", repo, "log",
               "--since=%s" % since, "--until=%s" % until,
               "--date=short", "--format=%ad"])
    per_day = {}
    for line in out.splitlines():
        d = line.strip()
        if d:
            per_day[d] = per_day.get(d, 0) + 1
    return sum(per_day.values()), dict(sorted(per_day.items()))


def rename_aware(repo, since, until):
    """耐久源改动的 rename-aware 分解（排除 EXCLUDES）。"""
    args = ["git", "-C", repo, "log",
            "--since=%s" % since, "--until=%s" % until,
            "-M", "--name-status", "--format=", "--", "."]
    args += [":(exclude)%s" % e for e in EXCLUDES]
    out = run(args)
    counts = {"A": 0, "M": 0, "D": 0, "R": 0, "C": 0}
    renamed_pure = 0
    renamed_partial = 0
    for line in out.splitlines():
        line = line.rstrip("\n")
        if not line:
            continue
        parts = line.split("\t")
        status = parts[0]
        kind = status[0]
        if kind in counts:
            counts[kind] += 1
        if kind == "R":
            score = int(status[1:] or "0")
            if score >= 100:
                renamed_pure += 1
            else:
                renamed_partial += 1
    counts["renamed-pure"] = renamed_pure
    counts["renamed-partial"] = renamed_partial
    return counts


def archive_entries(repo):
    """`openspec/changes/archive/` 条目：[(YYYY-MM-DD, 目录名)]，按 (日期, 名称) 升序。

    日期只取目录名的 `YYYY-MM-DD` 前缀（归档日口径）；无法解析的目录跳过。
    供 `archived_in_window` 与运营指标派生（`loop_ops_metrics`）共用同一口径。
    """
    arch = Path(repo) / "openspec" / "changes" / "archive"
    if not arch.is_dir():
        return []
    out = []
    for child in arch.iterdir():
        m = DATE_RE.match(child.name)
        if m:
            out.append((m.group(1), child.name))
    return sorted(out)


def archived_in_window(repo, since, until):
    """`openspec/changes/archive/` 下创建日期前缀落在 [since, until]（含）的变更数。"""
    return sum(1 for d, _name in archive_entries(repo) if since <= d <= until)


def main(argv):
    ap = argparse.ArgumentParser(description="迭代效率分析报告只读复现")
    ap.add_argument("--repo", default=".", help="仓库路径（默认当前目录）")
    ap.add_argument("--since", default="2026-09-25", help="窗口起（含）")
    ap.add_argument("--until", default="2026-10-09", help="窗口止（含）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ns = ap.parse_args(argv)

    repo = ns.repo
    total, per_day = window_commits(repo, ns.since, ns.until)
    changes = rename_aware(repo, ns.since, ns.until)
    archived = archived_in_window(repo, ns.since, ns.until)

    result = {
        "repo": repo,
        "window": {"since": ns.since, "until": ns.until},
        "commits": {"total": total, "per_day": per_day},
        "durable_changes": changes,
        "archived_changes": archived,
    }

    if ns.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("仓库: %s" % repo)
        print("窗口: %s .. %s（含）" % (ns.since, ns.until))
        print("提交总数: %d" % total)
        print("每日提交:")
        for d, c in per_day.items():
            print("  %s  %d" % (d, c))
        print("耐久源改动 (rename-aware):")
        print("  added=%d modified=%d deleted=%d renamed=%d (pure=%d partial=%d) copied=%d"
              % (changes["A"], changes["M"], changes["D"], changes["R"],
                 changes["renamed-pure"], changes["renamed-partial"], changes["C"]))
        print("窗口内归档变更数: %d" % archived)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
