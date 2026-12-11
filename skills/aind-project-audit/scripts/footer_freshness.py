#!/usr/bin/env python3
"""footer_freshness.py——审计格 C1 页脚一致性（确定性）

断言：docs 文档页脚「最后更新」日期 ≥ 该文件最后一次实质修订日期（git log -1 --format=%cs）。
输出候选表（页脚日早于最后提交日的文件），按差值降序。审计语义：只出候选，[禁止] 修改文件；
退出码恒为 0（非门禁），`--fail-on-findings` 可选用于沉淀为 checker 后的门禁用法。

用法:
    python footer_freshness.py [--root <仓库根>] [--docs-dir docs] [--format json|text]
                               [--fail-on-findings]

页脚格式（正则）：`最后更新**：YYYY-MM-DD`（兼容无加粗写法）。纯标准库实现。
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

RE_FOOTER = re.compile(r"最后更新\*{0,2}[：:]\s*(\d{4}-\d{2}-\d{2})")


def git_last_commit_date(root: Path, relpath: str) -> str | None:
    """文件最后一次提交日期（YYYY-MM-DD）；无提交历史返回 None。"""
    out = subprocess.run(
        ["git", "-C", str(root), "log", "-1", "--format=%cs", "--", relpath],
        capture_output=True, text=True, encoding="utf-8",
    )
    s = (out.stdout or "").strip()
    return s if s else None


def to_date(s: str | None):
    return date.fromisoformat(s) if s else None


def collect(root: Path, docs_dir: str = "docs") -> list[dict]:
    """扫描 docs 下全部 md，产出 C1 候选表（按差值降序）。"""
    base = root / docs_dir
    if not base.is_dir():
        return []
    rows = []
    for p in sorted(base.rglob("*.md")):
        rel = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        m = RE_FOOTER.search(text)
        footer = to_date(m.group(1)) if m else None
        commit = to_date(git_last_commit_date(root, rel))
        if footer is None or commit is None:
            rows.append({"file": rel, "footer_date": m.group(1) if m else None,
                         "last_commit": None, "delta_days": None,
                         "finding": False,
                         "issue": "页脚缺失或无提交历史（不入 C1 判定，归 N6 领域）"})
            continue
        delta = (commit - footer).days
        rows.append({"file": rel, "footer_date": footer.isoformat(),
                     "last_commit": commit.isoformat(), "delta_days": delta,
                     "finding": delta > 0, "issue": ""})
    findings = [r for r in rows if r["finding"]]
    findings.sort(key=lambda r: r["delta_days"], reverse=True)
    rest = [r for r in rows if not r["finding"]]
    return findings + rest


def main():
    ap = argparse.ArgumentParser(description="C1 页脚一致性候选表（审计，非门禁）")
    ap.add_argument("--root", default=".", help="仓库根（默认当前目录）")
    ap.add_argument("--docs-dir", default="docs", help="docs 目录（仓库根相对，默认 docs）")
    ap.add_argument("--format", choices=["json", "text"], default="text")
    ap.add_argument("--fail-on-findings", action="store_true",
                    help="有 finding 时退出码 1（沉淀为 checker 后的门禁用法）")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    rows = collect(root, args.docs_dir)
    n_find = sum(1 for r in rows if r["finding"])

    if args.format == "json":
        print(json.dumps({
            "root": str(root), "scanned": len(rows), "findings": n_find, "rows": rows,
        }, ensure_ascii=False, indent=2))
    else:
        print(f"扫描 {len(rows)} 篇，C1 候选 {n_find} 条（差值 = 最后提交日 − 页脚日，天）")
        for r in rows:
            if r["finding"]:
                print(f"  [{r['delta_days']:>4}d] {r['file']}  页脚 {r['footer_date']} / 提交 {r['last_commit']}")
        if n_find == 0:
            print("  无候选")

    sys.exit(1 if (args.fail_on_findings and n_find) else 0)


if __name__ == "__main__":
    main()
