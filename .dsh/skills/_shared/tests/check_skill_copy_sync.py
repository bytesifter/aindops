#!/usr/bin/env python3
"""4.4 副本同步：各已装宿主的技能副本必须与 `skills/` 源一致（源仓库自举）。

目标集合 = 宿主目录存在者的 `<host>/skills/`（`.opencode/skills/`、`.dsh/skills/`）。
不一致 -> 运行期读的是旧契约（等于没改）。修复按层分场景：
- feature worktree：`python skills/_shared/local_copy_sync.py`（本地镜像，当前 worktree 自举）
- master 主工作树：`aind update`（正源再生）
"""
import filecmp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "skills"
HOST_DIRS = (".opencode", ".dsh")
SKIP = {"__pycache__"}


def mirror_dirs():
    """镜像目标：宿主目录存在者的 `<host>/skills/`。"""
    return [ROOT / host / "skills" for host in HOST_DIRS if (ROOT / host).is_dir()]


def walk(base):
    """只遍历 AINDops 管理的面：顶层 `aind-*/` 与 `_shared/`（其余生态 skill 不属本副本）。"""
    out = set()
    if not base.is_dir():
        return out
    for entry in sorted(base.iterdir()):
        if not entry.is_dir():
            continue
        if not (entry.name.startswith("aind-") or entry.name == "_shared"):
            continue
        for p in entry.rglob("*"):
            if p.is_file() and not any(part in SKIP for part in p.parts):
                out.add(str(p.relative_to(base)).replace("\\", "/"))
    return out


def main():
    targets = mirror_dirs()
    if not targets:
        print(f"[4.4] 无宿主副本目录：{ROOT}（缺 .opencode/skills 与 .dsh/skills）")
        return 1
    s = walk(SRC)
    total = 0
    for dst in targets:
        label = dst.relative_to(ROOT).as_posix()
        if not dst.is_dir():
            print(f"[4.4] 副本缺失：{label}（未刷副本）")
            continue
        d = walk(dst)
        only_src = sorted(s - d)
        only_dst = sorted(d - s)
        diff = [rel for rel in sorted(s & d) if not filecmp.cmp(SRC / rel, dst / rel, shallow=False)]
        for rel in only_src:
            print(f"[4.4] {label}：源有副本无：{rel}")
        for rel in only_dst:
            print(f"[4.4] {label}：副本有源无：{rel}")
        for rel in diff:
            print(f"[4.4] {label}：内容不一致：{rel}")
        total += len(only_src) + len(only_dst) + len(diff)
    print(f"[4.4] 副本同步：{total} 处不一致（{len(targets)} 个宿主镜像）")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
