#!/usr/bin/env python3
"""本地镜像：feature worktree 内自举同步 skill 运行期副本（按已装宿主枚举）。

场景分工（规范唯一权威见 norms/core/AGENTS-skill.md §五）：
- feature worktree：本脚本把【当前 worktree】的 skills/ 镜像到同 worktree 的
  各已装宿主技能目录（`.opencode/skills/`、`.dsh/skills/`，取宿主目录存在者），
  使会话运行期读到本轮改动——测试的 skill = 本轮改的 skill。
- master 主工作树：副本再生归 `and update`（正源部署），[禁止] 用本脚本替代。

口径与 check_skill_copy_sync.walk 一致（tests/ 有用例锚定）：顶层 `and-*/`
与 `_shared/`，跳过 __pycache__。单向全量镜像：源 -> 每个副本，幂等，
并清除副本侧源中不存在的文件（副本面归工具所有，不承载人工改动）。

自举约束：源 [必须] 由脚本自身位置推导（本脚本所在仓库 / worktree 的
skills/），[禁止] 跨 worktree 取源；目标 [必须] 为同一 worktree 的宿主技能目录。

输出：JSON（stdout）—— { mirrored, removed, source, targets, per_target }
退出码：0 成功；1 源不存在。
"""
import filecmp
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "skills"
import declaration_root  # noqa: E402  （同目录原语；清单唯一权威 = norms/defaults/agents-defaults.yaml hosts 段）
HOST_DIRS = declaration_root.HOST_DIRS
SKIP_DIRS = {"__pycache__"}


def mirror_dirs() -> list[Path]:
    """镜像目标：宿主目录存在者的 `<host>/skills/`（不存在则不新建宿主面）。"""
    return [ROOT / host / "skills" for host in HOST_DIRS if (ROOT / host).is_dir()]


def walk(base: Path) -> set[str]:
    """受管文件集合：顶层 and-*/ 与 _shared/ 下的普通文件（跳过 SKIP_DIRS）。"""
    out: set[str] = set()
    if not base.is_dir():
        return out
    for entry in sorted(base.iterdir()):
        if not entry.is_dir():
            continue
        if not (entry.name.startswith("and-") or entry.name == "_shared"):
            continue
        for p in entry.rglob("*"):
            if p.is_file() and not any(part in SKIP_DIRS for part in p.parts):
                out.add(str(p.relative_to(base)).replace("\\", "/"))
    return out


def prune_empty_dirs(base: Path) -> int:
    """清除 base 下因镜像收缩而变空的目录（含最深层优先），返回清除数。"""
    if not base.is_dir():
        return 0
    removed = 0
    for p in sorted(base.rglob("*"), reverse=True):
        if p.is_dir() and not any(p.iterdir()):
            p.rmdir()
            removed += 1
    return removed


def main() -> int:
    if not SRC.is_dir():
        print(json.dumps({"error": f"源不存在：{SRC}（自举断言失败，拒绝跨 worktree 取源）"},
                         ensure_ascii=False))
        return 1
    src_files = walk(SRC)
    targets = mirror_dirs()
    if not targets:
        print(json.dumps({"error": f"没有可镜像的宿主目录：{ROOT}（缺 .opencode/ 与 .dsh/）"},
                         ensure_ascii=False))
        return 1

    total_mirrored = 0
    total_removed = 0
    per_target: dict[str, dict[str, int]] = {}
    for dst in targets:
        dst.mkdir(parents=True, exist_ok=True)
        dst_files = walk(dst)

        removed = sorted(dst_files - src_files)
        for rel in removed:
            (dst / rel).unlink()
        prune_empty_dirs(dst)

        mirrored = 0
        for rel in sorted(src_files):
            s = SRC / rel
            d = dst / rel
            if d.is_file() and filecmp.cmp(s, d, shallow=False):
                continue
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(s, d)
            # mtime 置为写入时刻：git 的 stat 缓存按 mtime/size 判「改动」，继承源 mtime
            # 会让「副本已同步但内容落后」在 git 侧静默不可见（F-92 / change make-copy-sync-visible D1）
            os.utime(d, None)
            mirrored += 1

        total_mirrored += mirrored
        total_removed += len(removed)
        per_target[dst.relative_to(ROOT).as_posix()] = {"mirrored": mirrored, "removed": len(removed)}

    print(json.dumps(
        {"mirrored": total_mirrored, "removed": total_removed,
         "source": str(SRC), "targets": [t.relative_to(ROOT).as_posix() for t in targets],
         "per_target": per_target},
        ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
