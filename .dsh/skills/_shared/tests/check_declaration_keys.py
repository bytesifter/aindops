#!/usr/bin/env python3
"""4.3 声明面键校验：契约引用的键必须在项目声明面 `<宿主目录>/aindops.yaml` 存在（空头键检测）。

`<宿主目录>` 由 `declaration_root.detect()` 解析（候选为两个宿主目录中含 `aindops.yaml` 者（旧名 andops.yaml 兼容）；
分裂 / 未安装 -> 记「声明面缺失」并返回非零，不猜）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import declaration_root  # noqa: E402  （共享模块：声明面根探测，规则唯一权威）

_HOST, _STATUS = declaration_root.detect(ROOT)
# 声明面文件：新名 aindops.yaml 优先；旧名 andops.yaml 兼容读（产品更名 AINDops 过渡期）
_DECL_NEW = ROOT / _HOST / "aindops.yaml" if _HOST else None
_DECL_LEGACY = ROOT / _HOST / "andops.yaml" if _HOST else None
DECL = _DECL_NEW if (_DECL_NEW and _DECL_NEW.is_file()) else _DECL_LEGACY
REQUIRED = ["skills.aind-env-tidy.idle_days"]


def has_key(text, dotted):
    leaf = dotted.split(".")[-1]
    return bool(re.search(r"(^|\n)[^\S\n]*" + re.escape(leaf) + r"\s*:", text))


def main():
    if DECL is None or not DECL.is_file():
        where = _HOST + "/aindops.yaml" if _HOST else f"（声明面根未解析：{_STATUS}）"
        print(f"[4.3] 声明面缺失：{where}（未声明 -> 提示）")
        return 1
    text = DECL.read_text(encoding="utf-8", errors="replace")
    missing = [k for k in REQUIRED if not has_key(text, k)]
    for k in missing:
        print(f"[4.3] 空头键：{k} 缺失于 {DECL.relative_to(ROOT)}")
    print(f"[4.3] 声明面键校验：{len(missing)} 处缺失")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
