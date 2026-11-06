#!/usr/bin/env python3
"""worktree_mirror_check —— worktree 未提交内容的滞后镜像判定（共享权威，纯标准库）

判定 worktree 的**未提交内容**是否为 master 内容的滞后镜像（逐文件 blob 对照）：
每个 dirty 路径的 worktree 侧内容指纹（`git hash-object`）与 master 侧 blob 指纹
（`git ls-tree master`）逐文件对照。全部相等 -> 滞后镜像（E4 候选，由消费方记因
合成）；存在不等（真实修改 / master 无此路径 / 侧删 master 有）-> 不是镜像。

校准集背景：滞后副本现场的 dirty 面是「内容其实等于 master 的过程残留」，不能据
未提交状态直接判真实工作（陷阱 3 的姊妹面：未提交不等于有价值）。

四态（verdict，保守优先）：
  - `clean`       无未提交内容（仅 dirty 现场需判定）
  - `mirror`      全部 dirty 路径与 master blob 相等，且零存疑
  - `not-mirror`  任一路径不等（决定性事实；dirty 信号成立，不作废）
  - `undecidable` 存疑（git 调用失败 / 非常规文件 / 符号链接）且无决定性不等 ->
                  交人判；[禁止] 静默作废 dirty 信号，也 [禁止] 在存疑下判 mirror
                  （宁把镜像误报为真实工作，不漏报真实工作为镜像）

比较经内容指纹而非字节读入：与 git 提交视角等价（属性过滤器按各自路径生效），
换行符差异不产生假不等。子模块 / 符号链接路径保守记存疑。

只读：全部 git 命令显式 `git -C <目录>` 锁定；hash-object 不带 `-w`，不写对象库。

用法:
    python worktree_mirror_check.py --dir <worktree> --master-dir <dir>
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

# ls-tree 单次调用的路径分片上限（防 Windows 命令行长度上限）
_CHUNK = 200


def git(dirpath, *args):
    """git -C <dirpath> <args...>：显式锁定仓库目录。"""
    try:
        p = subprocess.run(
            ["git", "-C", str(dirpath)] + list(args),
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        return p.returncode, p.stdout, p.stderr
    except FileNotFoundError:
        return 127, "", "command not found"


def dirty_entries(worktree_dir):
    """`git -C <wt> status --porcelain -z --untracked-files=all` -> [(xy, path)]。

    重命名 / 复制条目（XY 含 R/C）的第二个 NUL 记录是原路径，跳过不作为独立条目。
    git 失败 -> None（调用方记存疑）。
    """
    code, out, _ = git(worktree_dir, "status", "--porcelain", "-z", "--untracked-files=all")
    if code != 0:
        return None
    records = out.split("\0")
    entries = []
    i = 0
    while i < len(records):
        rec = records[i]
        i += 1
        if not rec:
            continue
        if len(rec) < 4:
            entries.append(("!!", rec))  # 畸形记录 -> 按存疑处理（xy 不含 D/R，走非常规路径）
            continue
        xy, path = rec[:2], rec[3:]
        entries.append((xy, path))
        if "R" in xy or "C" in xy:
            i += 1  # 跳过紧随的原路径记录
    return entries


def master_blobs(master_dir, paths):
    """`git -C <master> ls-tree -z master -- <paths...>` -> ({path: blob_sha}, ok)。

    仅收 type=blob 的条目（tree / gitlink 不入映射，对照时记「master 无此 blob」语义
    由调用方转存疑）；git 失败 -> ({}, False)。
    """
    blobs = {}
    for i in range(0, len(paths), _CHUNK):
        chunk = paths[i:i + _CHUNK]
        code, out, _ = git(master_dir, "ls-tree", "-z", "master", "--", *chunk)
        if code != 0:
            return {}, False
        for rec in out.split("\0"):
            if not rec:
                continue
            meta, _, path = rec.partition("\t")
            parts = meta.split()
            if len(parts) == 3 and parts[1] == "blob":
                blobs[path] = parts[2]
    return blobs, True


def worktree_blob_shas(worktree_dir, rel_paths):
    """`git -C <wt> hash-object --stdin-paths` -> {path: sha}（不带 -w，不写对象库）。

    失败或输出条数不齐 -> None（调用方记存疑）。
    """
    if not rel_paths:
        return {}
    try:
        p = subprocess.run(
            ["git", "-C", str(worktree_dir), "hash-object", "--stdin-paths"],
            input="\n".join(rel_paths) + "\n",
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except (OSError, ValueError):
        return None
    if p.returncode != 0:
        return None
    shas = p.stdout.split()
    if len(shas) != len(rel_paths):
        return None
    return dict(zip(rel_paths, shas))


def dirty_mirror_verdict(worktree_dir, master_dir):
    """滞后镜像四态判定 -> {verdict, reason, dirty_count, compared, equal,
    mismatched: [{path, why}], uncertain: [{path, why}]}。

    判定优先级：决定性不等 -> not-mirror；存疑且无决定性不等 -> undecidable；
    全等且零存疑 -> mirror；无 dirty -> clean。
    """
    result = {
        "verdict": None, "reason": "", "dirty_count": 0,
        "compared": 0, "equal": 0, "mismatched": [], "uncertain": [],
    }
    entries = dirty_entries(worktree_dir)
    if entries is None:
        result["verdict"] = "undecidable"
        result["reason"] = "git status 失败，dirty 面不可得，交人判"
        return result
    dirty = [(xy, p) for (xy, p) in entries if p]
    result["dirty_count"] = len(dirty)
    if not dirty:
        result["verdict"] = "clean"
        result["reason"] = "无未提交内容（滞后镜像判定不适用）"
        return result

    to_compare = []
    for xy, path in dirty:
        if "D" in xy:
            # worktree 侧删除、master 侧存在（tracked 删除）-> 内容不等
            result["mismatched"].append({"path": path, "why": "worktree 侧删除、master 侧存在"})
        else:
            fp = Path(worktree_dir) / path
            if fp.is_symlink():
                result["uncertain"].append({"path": path, "why": "符号链接，保守记存疑"})
            elif not fp.is_file():
                result["uncertain"].append({"path": path, "why": "非常规文件（目录/子模块/已消失），保守记存疑"})
            else:
                to_compare.append(path)

    blobs, ok = master_blobs(master_dir, to_compare)
    if not ok:
        result["uncertain"] += [
            {"path": p, "why": "master 侧 ls-tree 失败，无法对照"} for p in to_compare
        ]
        to_compare = []
    shas = worktree_blob_shas(worktree_dir, to_compare)
    if shas is None:
        result["uncertain"] += [
            {"path": p, "why": "worktree 侧 hash-object 失败，无法对照"} for p in to_compare
        ]
        to_compare = []

    for path in to_compare:
        wt_sha = shas[path]
        m_sha = blobs.get(path)
        if m_sha is None:
            result["mismatched"].append({"path": path, "why": "master 无此 blob（新增内容）"})
        elif wt_sha == m_sha:
            result["equal"] += 1
        else:
            result["mismatched"].append({"path": path, "why": "内容指纹不等（真实修改）"})
    result["compared"] = len(to_compare)

    if result["mismatched"]:
        result["verdict"] = "not-mirror"
        result["reason"] = (
            f"存在与 master 不等的未提交内容（{len(result['mismatched'])} 处），dirty 信号成立"
        )
    elif result["uncertain"]:
        result["verdict"] = "undecidable"
        result["reason"] = (
            f"存在存疑路径（{len(result['uncertain'])} 处）且无决定性不等，"
            "[禁止] 静默判镜像，交人判"
        )
    else:
        result["verdict"] = "mirror"
        result["reason"] = (
            f"全部未提交内容与 master blob 相等（{result['equal']} 文件），滞后镜像（E4 候选）"
        )
    return result


def main():
    ap = argparse.ArgumentParser(description="worktree 未提交内容的滞后镜像判定（四态）")
    ap.add_argument("--dir", required=True, help="待判定的 worktree 目录")
    ap.add_argument("--master-dir", required=True, help="master 执行入口 worktree 目录")
    a = ap.parse_args()
    print(json.dumps(dirty_mirror_verdict(a.dir, a.master_dir), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
