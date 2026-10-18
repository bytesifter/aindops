#!/usr/bin/env python3
"""4.3 声明面键校验：契约引用的键必须在项目声明面 `.opencode/andops.yaml` 存在（空头键检测）。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DECL = ROOT / ".opencode" / "andops.yaml"
REQUIRED = ["skills.and-env-tidy.idle_days"]


def has_key(text, dotted):
    leaf = dotted.split(".")[-1]
    return bool(re.search(r"(^|\n)[^\S\n]*" + re.escape(leaf) + r"\s*:", text))


def main():
    if not DECL.is_file():
        print(f"[4.3] 声明面缺失：{DECL.relative_to(ROOT)}（未声明 -> 提示）")
        return 1
    text = DECL.read_text(encoding="utf-8", errors="replace")
    missing = [k for k in REQUIRED if not has_key(text, k)]
    for k in missing:
        print(f"[4.3] 空头键：{k} 缺失于 .opencode/andops.yaml")
    print(f"[4.3] 声明面键校验：{len(missing)} 处缺失")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
