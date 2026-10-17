#!/usr/bin/env python3
"""4.5 基础定义不变量：收口 / 看管 skill 引用共享基础定义，且产出报告的 skill 有「产物必达」依据。

判据：
  ① `skills/_shared/references/base-definition.md` 存在，含三节（价值序 / 不变量 / 委托边界）
     并以指针引用 `safety-redlines.md`；
  ② 收口 / 看管 skill 的 `SKILL.md` 引用 `base-definition.md`（运行时裁决依据可见）；
  ③ 产出报告的 skill 的 `references/*-standards.md` 引用 `base-definition.md`（产物必达义务有据）。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "skills" / "_shared" / "references" / "base-definition.md"
SKILLS = ["and-feature-qualify", "and-feature-admit", "and-env-tidy", "and-feature-discard"]
REPORT_STANDARDS = [
    "and-env-tidy/references/governance-standards.md",
    "and-feature-discard/references/discard-standards.md",
    "and-feature-admit/references/integration-standards.md",
    "and-feature-qualify/references/verify-standards.md",
]
BASE_SECTIONS = ["一、价值序", "二、不变量", "三、委托边界"]


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    hits = []
    if not BASE.is_file():
        hits.append(f"基础定义缺失：{BASE.relative_to(ROOT)}")
    else:
        text = read(BASE)
        for sec in BASE_SECTIONS:
            if sec not in text:
                hits.append(f"基础定义缺节：{sec}")
        if "safety-redlines.md" not in text:
            hits.append("基础定义未以指针引用 safety-redlines.md")
    for s in SKILLS:
        p = ROOT / "skills" / s / "SKILL.md"
        if not p.is_file():
            hits.append(f"skill 缺失：skills/{s}/SKILL.md")
        elif "base-definition.md" not in read(p):
            hits.append(f"skill 未引用基础定义：skills/{s}/SKILL.md")
    for rel in REPORT_STANDARDS:
        p = ROOT / "skills" / rel
        if not p.is_file():
            hits.append(f"标准缺失：skills/{rel}")
        elif "base-definition.md" not in read(p):
            hits.append(f"报告标准未引用基础定义（产物必达依据）：skills/{rel}")
    for h in hits:
        print(f"[4.5] {h}")
    print(f"[4.5] 基础定义不变量：{len(hits)} 处违规")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
