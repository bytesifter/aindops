#!/usr/bin/env python3
"""4.1 共享契约危险动作字面量：L3 契约（skills/_shared/references/*.md）不得出现下列危险动作。

判据：命中 `add -A` / `branch -d` / `merge --no-ff` / `kubectl` 之一即违规；
例外：含 `[禁止]` 的行（禁止条款合法点名动作 / 工具），跳过。

本检查**不是**「禁止所有动作动词」：`build` / `up` / `test` 等步骤身份可合法出现；
危险动作字面量清单仅以上述四串为准。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TARGET_DIR = ROOT / "skills" / "_shared" / "references"
VERBS = ["add -A", "branch -d", "merge --no-ff", "kubectl"]


def scan():
    hits = []
    for p in sorted(TARGET_DIR.glob("*.md")):
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if "[禁止]" in line:  # 禁止条款合法点名
                continue
            for v in VERBS:
                if v in line:
                    hits.append(f"{p.relative_to(ROOT)}:{i}: 执行动作 «{v}»")
    return hits


def main():
    hits = scan()
    for h in hits:
        print(h)
    print(f"[4.1] 共享契约动作动词：{len(hits)} 处命中")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
