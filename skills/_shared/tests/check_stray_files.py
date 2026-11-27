"""散落未跟踪件守卫（只读）。

判据权威：`norms/core/AGENTS-project.md` §5.2（临时资源统一 `temp/`、提交前清理、[禁止] 在项目根目录散落临时文件）。
本脚本只做一件事：把工作树里**未跟踪且不在声明落点/受管面**的件列为违规，供准出 / 收口套件调用。

用法：
    python skills/_shared/tests/check_stray_files.py <仓库根>

退出码：0 无违规；1 有违规；2 参数或执行失败。

判定口径：
    只在 `??`（未跟踪）上判定——已完成 `git add` 的件不在此列（提交前置检查应在 add 之后跑）。
    排除面见 EXCLUDED_PREFIXES（受管声明面、工作台自身、声明临时根）；被忽略的件本就不出现在
    `git status --porcelain -uall` 里，无需另行排除。
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# 排除面：单一常量（新增受管面须同轮改这里，并同步自测断言）
EXCLUDED_PREFIXES = (
    "temp/",            # §5.2 声明的临时根（本身也被 .gitignore 覆盖）
    ".agents/",         # 宿主装配面（worktree 容器）
    ".dsh/",            # DSH 宿主装配面
    ".opencode/",       # opencode 宿主装配面
    "openspec/changes/",  # 变更工作台自身（并行判据同口径排除）
)


def classify(porcelain_lines: list[str]) -> list[str]:
    """从 `git status --porcelain -uall` 行中挑出违规未跟踪件（相对路径）。"""
    stray: list[str] = []
    for line in porcelain_lines:
        if not line.startswith("?? "):
            continue
        rel = line[3:].strip()
        if not rel:
            continue
        rel = rel.replace("\\", "/")
        if any(rel.startswith(prefix) for prefix in EXCLUDED_PREFIXES):
            continue
        stray.append(rel)
    return stray


def collect_stray_files(root: Path) -> list[str]:
    """执行 git status 并分类；失败抛出 RuntimeError。

    引擎（`worktree_merge_check.stray_files_state`）与 CLI 共用本函数：
    判据只此一份，[禁止] 调用方复制 `classify` / `EXCLUDED_PREFIXES` 逻辑。
    """
    proc = subprocess.run(
        ["git", "-C", str(root), "-c", "core.quotepath=false", "status", "--porcelain", "-uall"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git status 失败（rc={proc.returncode}）：{(proc.stderr or '').strip()}")
    return classify(proc.stdout.splitlines())


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("用法：check_stray_files.py <仓库根>", file=sys.stderr)
        return 2
    root = Path(argv[0])
    try:
        stray = collect_stray_files(root)
    except RuntimeError as error:
        print(f"[stray-files] {error}", file=sys.stderr)
        return 2
    if not stray:
        print("[stray-files] OK（无散落未跟踪件）")
        return 0
    print(f"[stray-files] 违规 {len(stray)} 件（未跟踪且不在 temp/ 或受管面）：")
    for item in stray:
        print(f"  - {item}")
    print("[stray-files] 处置：移入 temp/、加入 .gitignore 忽略面，或按 §5.2 清理后重跑。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
