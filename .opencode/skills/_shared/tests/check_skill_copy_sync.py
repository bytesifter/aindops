#!/usr/bin/env python3
"""4.4 副本同步：运行期副本 `.opencode/skills/` 必须与 `skills/` 源一致（源仓库自举）。

不一致 -> 运行期读的是旧契约（等于没改）。修复按层分场景：
- feature worktree：`python skills/_shared/local_copy_sync.py`（本地镜像，当前 worktree 自举）
- master 主工作树：`and update`（正源再生）
"""
import filecmp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "skills"
DST = ROOT / ".opencode" / "skills"
SKIP = {"__pycache__"}


def walk(base):
    """只遍历 AndOps 管理的面：顶层 `and-*/` 与 `_shared/`（其余生态 skill 不属本副本）。"""
    out = set()
    if not base.is_dir():
        return out
    for entry in sorted(base.iterdir()):
        if not entry.is_dir():
            continue
        if not (entry.name.startswith("and-") or entry.name == "_shared"):
            continue
        for p in entry.rglob("*"):
            if p.is_file() and not any(part in SKIP for part in p.parts):
                out.add(str(p.relative_to(base)).replace("\\", "/"))
    return out


def main():
    if not DST.is_dir():
        print(f"[4.4] 副本缺失：{DST.relative_to(ROOT)}（未刷副本）")
        return 1
    s, d = walk(SRC), walk(DST)
    only_src = sorted(s - d)
    only_dst = sorted(d - s)
    diff = [rel for rel in sorted(s & d) if not filecmp.cmp(SRC / rel, DST / rel, shallow=False)]
    for rel in only_src:
        print(f"[4.4] 源有副本无：{rel}")
    for rel in only_dst:
        print(f"[4.4] 副本有源无：{rel}")
    for rel in diff:
        print(f"[4.4] 内容不一致：{rel}")
    n = len(only_src) + len(only_dst) + len(diff)
    print(f"[4.4] 副本同步：{n} 处不一致")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
