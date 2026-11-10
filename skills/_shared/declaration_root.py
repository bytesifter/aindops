"""声明面根探测（唯一原语）：以 `andops.yaml` 为标记，候选宿主目录 `.opencode` / `.dsh`。

规则正文（唯一权威）：`skills/_shared/references/base-definition.md` §六。
- 命中一个 → 该目录即声明面根；
- 命中两个 → 声明面分裂（fail-closed，本工具不自动删）；
- 都不命中 → 未安装（调用方按「未安装」处置）。

退出码（CLI）：0 命中；2 分裂；1 未安装。
"""
from __future__ import annotations

import sys
from pathlib import Path

HOST_DIRS = (".opencode", ".dsh")
MARKER = "andops.yaml"


def detect(project_dir: str | Path) -> tuple[str | None, str]:
    """返回 `(宿主目录名, 状态)`；状态 ∈ `ok` / `split:<目录清单>` / `missing`。"""
    root = Path(project_dir)
    hits = [d for d in HOST_DIRS if (root / d / MARKER).is_file()]
    if len(hits) == 1:
        return hits[0], "ok"
    if len(hits) > 1:
        return None, "split:" + ",".join(hits)
    return None, "missing"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("用法：declaration_root.py <project_dir>", file=sys.stderr)
        return 2
    host, status = detect(argv[1])
    if status == "ok":
        print(host)
        return 0
    if status.startswith("split:"):
        dirs = status.split(":", 1)[1].split(",")
        print(
            f"声明面分裂：{argv[1]} 下同时存在 {' / '.join(d + '/' + MARKER for d in dirs)}；"
            "请删除多余的一份（本工具不自动删）",
            file=sys.stderr,
        )
        return 2
    print(f"未安装：{argv[1]} 下没有 {HOST_DIRS[0]}/{MARKER} 或 {HOST_DIRS[1]}/{MARKER}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
