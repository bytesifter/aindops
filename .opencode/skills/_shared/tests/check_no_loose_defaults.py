#!/usr/bin/env python3
"""4.2 默认常量不散落：skill 策略 / 共享契约 / 编排 层不得有 idle_days 的**赋值默认**。

判据：命中 `idle_days: <数字>` / `default=<数字>` / 「会话闲置阈值…默认 <数字>」即违规。
例外：散文里的「兜底 2」不算（非赋值），机制层兜底允许。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGETS = []
TARGETS += sorted((ROOT / "skills" / "_shared" / "references").glob("*.md"))  # 共享契约
TARGETS += sorted((ROOT / "skills").glob("*/SKILL.md"))                        # 编排
TARGETS += sorted((ROOT / "skills").glob("*/references/*.md"))                 # skill 策略

PATTERNS = [
    re.compile(r"idle[-_]days\s*[:=]\s*\d"),
    re.compile(r"default\s*=\s*\d"),
    re.compile(r"会话闲置阈值[^\n]*默认\s*[:：]?\s*\d"),
]


def scan():
    hits = []
    for p in TARGETS:
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for pat in PATTERNS:
                if pat.search(line):
                    hits.append(f"{p.relative_to(ROOT)}:{i}: {line.strip()}")
    return hits, len(TARGETS)


def main():
    hits, n = scan()
    for h in hits:
        print(h)
    print(f"[4.2] 默认常量散落：{len(hits)} 处命中（扫 {n} 文件）")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
