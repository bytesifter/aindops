#!/usr/bin/env python3
"""skill_cache —— 规范驱动 skill 的通用 JIT 缓存（共享模块，单一权威）

按「适用规范内容 + 抽取器版本 + 指令集版本」计算 cache key，并提供 get/put
读写派生规则集。与具体 skill 无关：
  - skill 名缺省取本文件所在目录名（部署后即 skill 名），可用 --skill 覆盖
  - 缓存根 = $XDG_CACHE_HOME ?? ~/.cache  +  /opencode/skill-cache/<skill>/

用法:
    python cache.py key <规范文件...>
    python cache.py get <规范文件...>          # 命中: 打印路径, exit 0；未命中: 打印 MISS, exit 1
    python cache.py put <规范文件...> <ruleset.json>

版本来源（自动）:
    extractor_version = sha256(<skill目录>/SKILL.md)
    isa_version       = <skill目录>/engine.py 中的 ISA_VERSION 字面量

本模块由各 skill 的 sync.sh 从 skills/_shared/ 拷入部署目录后使用；
纯标准库实现，跨平台（Linux / macOS / Windows）。
"""

import os
import re
import sys
import json
import hashlib
import argparse
from pathlib import Path

RE_ISA = re.compile(r'ISA_VERSION\s*=\s*["\']([^"\']+)["\']')


def skill_name_from(module_file) -> str:
    """skill 名缺省取本文件所在目录名。"""
    return Path(module_file).parent.name


def cache_root() -> Path:
    """缓存根：$XDG_CACHE_HOME ?? ~/.cache，再加 opencode/skill-cache。"""
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg) if xdg else Path.home() / ".cache"
    return base / "opencode" / "skill-cache"


def cache_dir(skill: str) -> Path:
    return cache_root() / skill


def entry_path(skill: str, key: str) -> Path:
    return cache_dir(skill) / f"{key}.json"


def detect_extractor_version(skill_dir) -> str:
    """抽取器版本 = SKILL.md 内容哈希（不存在则空串）。"""
    p = Path(skill_dir) / "SKILL.md"
    if not p.is_file():
        return ""
    return hashlib.sha256(p.read_bytes()).hexdigest()


def detect_isa_version(skill_dir) -> str:
    """指令集版本 = 同目录 engine.py 的 ISA_VERSION 字面量（不存在则空串）。"""
    p = Path(skill_dir) / "engine.py"
    if not p.is_file():
        return ""
    m = RE_ISA.search(p.read_text(encoding="utf-8-sig", errors="replace"))
    return m.group(1) if m else ""


def compute_key(skill_dir, norm_paths) -> str:
    """key = sha256(各规范文件内容 + extractor_version + isa_version)。"""
    h = hashlib.sha256()
    for p in sorted((Path(x) for x in norm_paths), key=lambda x: x.name):
        h.update(p.name.encode("utf-8"))
        h.update(b"\0")
        h.update(p.read_bytes())
        h.update(b"\0")
    h.update(detect_extractor_version(skill_dir).encode("utf-8"))
    h.update(b"\0")
    h.update(detect_isa_version(skill_dir).encode("utf-8"))
    return h.hexdigest()


def ruleset_hash(data: bytes) -> str:
    """规则集内容哈希（sha256）：报告溯源锚，版本化缓存条目的身份段。"""
    return hashlib.sha256(data).hexdigest()


def versioned_entry_path(skill: str, key: str, rhash: str) -> Path:
    """按规则集哈希保留的版本化条目（同源不同抽取不互相覆盖）。"""
    return cache_dir(skill) / f"{key}-{rhash}.json"


def get(skill: str, key: str, expected_hash: str | None = None):
    """命中返回条目字节；未命中、损坏或哈希不符返回 None（损坏视为未命中）。

    给定 expected_hash 时先读版本化副本（同源不同抽取可分别取回），再回退 latest。
    """
    candidates = []
    if expected_hash:
        candidates.append(versioned_entry_path(skill, key, expected_hash))
    candidates.append(entry_path(skill, key))
    for p in candidates:
        if not p.is_file():
            continue
        try:
            data = p.read_bytes()
            json.loads(data.decode("utf-8-sig"))
        except Exception:
            continue
        if expected_hash and ruleset_hash(data) != expected_hash:
            continue
        return data
    return None


def put(skill: str, key: str, data: bytes) -> Path:
    """原子写入缓存条目（latest 指针 + 版本化副本），返回 latest 路径。"""
    d = cache_dir(skill)
    d.mkdir(parents=True, exist_ok=True)
    final = d / f"{key}.json"
    versioned = versioned_entry_path(skill, key, ruleset_hash(data))
    for target in (versioned, final):
        tmp = target.with_suffix(".json.tmp")
        tmp.write_bytes(data)
        os.replace(tmp, target)
    return final


def main():
    ap = argparse.ArgumentParser(description="规范驱动 skill 的通用 JIT 缓存")
    ap.add_argument("command", choices=["key", "get", "put"])
    ap.add_argument("args", nargs="+", help="规范文件...（put 时最后一个是 ruleset.json）")
    ap.add_argument("--skill", help="skill 名（缺省取本文件所在目录名）")
    ap.add_argument("--ruleset-hash", help="get 时要求的规则集哈希（sha256）；不符按未命中")
    a = ap.parse_args()

    module_file = Path(__file__).resolve()
    skill_dir = module_file.parent
    skill = a.skill or skill_name_from(module_file)

    if a.command == "put":
        if len(a.args) < 2:
            print("用法: cache.py put <规范文件...> <ruleset.json>", file=sys.stderr)
            sys.exit(2)
        norm_paths, ruleset = a.args[:-1], Path(a.args[-1])
    else:
        norm_paths, ruleset = a.args, None

    missing = [p for p in norm_paths if not Path(p).is_file()]
    if missing:
        print(f"规范文件不存在: {', '.join(missing)}", file=sys.stderr)
        sys.exit(2)

    key = compute_key(skill_dir, norm_paths)

    if a.command == "key":
        print(key)
        return

    if a.command == "put":
        if not ruleset.is_file():
            print(f"规则集不存在: {ruleset}", file=sys.stderr)
            sys.exit(2)
        print(put(skill, key, ruleset.read_bytes()))
        return

    # get
    data = get(skill, key, a.ruleset_hash)
    if data is None:
        print("MISS")
        sys.exit(1)
    print(entry_path(skill, key))


if __name__ == "__main__":
    main()
