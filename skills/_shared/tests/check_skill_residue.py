#!/usr/bin/env python3
"""skill 残留探测：报出「空壳 skill 目录」。

结构不变式（**不依赖旧名清单**，对任何改名 / 退役残留都有效）：

- **I1 空壳 skill**：`skills/` 与 `.opencode/skills/` 下每个 `aind-*` 目录必须含 `SKILL.md`。
  （改名 / 退役后 `git mv` 删不掉被忽略产物（如 `__pycache__/`），会留下只含被忽略文件的
  空壳目录；CLI 若以「目录存在」判定 skill，空壳会被提升为幽灵 skill。）
- （原 I2「悬空 spec」已随 specs 机制退役——change `remove-specs` 删除全部能力
  spec，无对象可查。）

0 处命中 -> 退出 0；否则打印命中项并退出 1。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TAG = "[skill-residue]"


def hollow_skill_dirs(root: Path) -> list[str]:
    """I1：返回「`aind-*` 目录缺 `SKILL.md`」的相对路径清单。"""
    out: list[str] = []
    for base in (root / "skills", root / ".opencode" / "skills", root / ".dsh" / "skills"):
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            if not entry.is_dir() or not entry.name.startswith("aind-"):
                continue
            if not (entry / "SKILL.md").is_file():
                rel = str(entry.relative_to(root)).replace("\\", "/")
                out.append(f"{rel}/（缺 SKILL.md）")
    return out


def main() -> int:
    hollow = hollow_skill_dirs(ROOT)
    for p in hollow:
        print(f"{TAG} 空壳 skill 目录：{p}")
    n = len(hollow)
    print(f"{TAG} 残留探测：{n} 处命中")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
