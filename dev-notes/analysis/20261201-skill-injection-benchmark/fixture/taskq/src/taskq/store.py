"""taskq 的 JSON 存储层。

存储结构：{"version": 1, "next_id": N, "tasks": [{"id": int, "text": str, "done": bool}]}
旧数据允许缺少 version / next_id，load 时补全。
"""

import json
from pathlib import Path

DEFAULT_DB = "tasks.json"


def load(path):
    """读取存储；文件不存在时返回空存储，旧数据补全默认值。"""
    p = Path(path)
    if not p.exists():
        return {"version": 1, "next_id": 1, "tasks": []}

    # utf-8-sig 兼容 Windows 工具写出的 BOM
    with p.open("r", encoding="utf-8-sig") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
        raise ValueError(f"存储格式无效: {p}")

    data.setdefault("version", 1)
    if "next_id" not in data:
        ids = [t.get("id", 0) for t in data["tasks"] if isinstance(t, dict)]
        data["next_id"] = max(ids + [0]) + 1
    return data


def save(path, data):
    """原子写入存储。"""
    p = Path(path)
    if p.parent != Path("."):
        p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(p)
