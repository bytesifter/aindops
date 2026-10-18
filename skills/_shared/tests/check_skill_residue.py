#!/usr/bin/env python3
"""skill 残留探测：报出「空壳 skill 目录」与「悬空 and-* 能力 spec」。

两条结构不变式（均**不依赖旧名清单**，对任何改名 / 退役残留都有效）：

- **I1 空壳 skill**：`skills/` 与 `.opencode/skills/` 下每个 `and-*` 目录必须含 `SKILL.md`。
  （改名 / 退役后 `git mv` 删不掉被忽略产物（如 `__pycache__/`），会留下只含被忽略文件的
  空壳目录；CLI 若以「目录存在」判定 skill，空壳会被提升为幽灵 skill。）
- **I2 悬空 spec**：`openspec/specs/` 下每个 `and-*` 能力目录必须有对应 `skills/<id>/SKILL.md`。
  （携带旧名 spec delta 的在飞 change 归档时，会按旧名写回能力 spec，复活旧名 spec。）

0 处命中 -> 退出 0；否则打印命中项并退出 1。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TAG = "[skill-residue]"


def hollow_skill_dirs(root: Path) -> list[str]:
    """I1：返回「`and-*` 目录缺 `SKILL.md`」的相对路径清单。"""
    out: list[str] = []
    for base in (root / "skills", root / ".opencode" / "skills"):
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            if not entry.is_dir() or not entry.name.startswith("and-"):
                continue
            if not (entry / "SKILL.md").is_file():
                rel = str(entry.relative_to(root)).replace("\\", "/")
                out.append(f"{rel}/（缺 SKILL.md）")
    return out


def dangling_and_specs(root: Path) -> list[str]:
    """I2：返回「`and-*` 能力 spec 无对应 skill」的清单。"""
    out: list[str] = []
    specs = root / "openspec" / "specs"
    if not specs.is_dir():
        return out
    for entry in sorted(specs.iterdir()):
        if not entry.is_dir() or not entry.name.startswith("and-"):
            continue
        if not (root / "skills" / entry.name / "SKILL.md").is_file():
            out.append(f"{entry.name}（无 skills/{entry.name}/SKILL.md）")
    return out


def main() -> int:
    hollow = hollow_skill_dirs(ROOT)
    dangling = dangling_and_specs(ROOT)
    for p in hollow:
        print(f"{TAG} 空壳 skill 目录：{p}")
    for p in dangling:
        print(f"{TAG} 悬空能力 spec：{p}")
    n = len(hollow) + len(dangling)
    print(f"{TAG} 残留探测：{n} 处命中")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
