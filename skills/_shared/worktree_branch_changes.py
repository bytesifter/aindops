#!/usr/bin/env python3
"""worktree_branch_changes —— worktree 携带的 changes 判定（共享权威，纯标准库）

输出某个 worktree **实际携带哪些 openspec change**，并给出三态结论：

识别来源（合并去重）：
  - **命名匹配**：分支名 `feature/<change>` -> `<change>`
  - **diff 派生**：分支相对 `--base` 的三点 diff（`base...HEAD`）命中的
    `openspec/changes/<name>/`（排除 `archive/`）
  - **工作树未提交 / 未跟踪**：`git status --porcelain` 命中、且目录实有并含
    `.openspec.yaml` 的 `openspec/changes/<name>/`（排除 `archive/`）——覆盖
    「游离态（无分支名）+ change 目录未跟踪」这一状态：此时命名匹配与 diff 皆空，
    唯有工作树改动可见。

  只认「本 worktree 引入或改动」的 change：相对基线已存在且未被触碰的 change 不算
  携带（那是基线带来的），否则会把基线（master）上滞留的未完成 change 误判为本
  worktree 携带，令门禁对所有新 worktree 恒判未完成。

结论三态（`verdict`）：
  - `complete`    实有 changes 非空，且全部 `done == total`（`total > 0`）；
  - `incomplete`  存在未完成 change（`incomplete > 0`）；
  - `undecidable` 无法确定——空集，或某 change 任务数不可信 / 不可得
                  （如 `tasks.md` 缺失，`total == 0`）。

[必须] `incomplete` 与 `undecidable` 均**不得放行**（交人判）；[禁止] 以空集表达
「全部 complete」（空集的「全部」恒真，会静默绕过完整性门禁）。

与 `worktree_inventory.py` 的分工（口径**有意不同**）：
  - inventory 的 `branch_touched_changes` 用「命名 ∪ 三点 diff」，语义是「某**分支**
    触及过哪些 change」，用于治理盘点（分支↔change 关联）。
  - 本模块用「命名 ∪ diff ∪ **工作树未提交 / 未跟踪**」，语义是「这个 **worktree 现在**
    携带什么」，供 `aind-feature-qualify` 前置门禁消费。故本模块**不**声称与 inventory 口径一致。

用法:
    python worktree_branch_changes.py --dir <worktree> [--base master] [--openspec openspec]

输出: JSON —— { verdict, reason, changes: [{change, status, total, done, incomplete, source}] }
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import data_plane
import dev_notes_layout


CHANGES_REL = "openspec/changes"
RE_CHANGE_LIST = re.compile(r"\*\*change 清单\*\*\s*[：:]\s*(.+)")


def _change_dir_exists(dirpath, name, changes_rel=CHANGES_REL):
    """change 目录实有判据（与 `worktree_changes` 同口径：`.openspec.yaml` 存在）。"""
    return (Path(dirpath) / changes_rel / name / ".openspec.yaml").is_file()


def iter_declared_changes(dirpath, feat_dir):
    """迭代 README 页脚 `**change 清单**` 声明的 change 名：返回 `(items, error)`。

    切分 [必须] 走 `dev_notes_layout.split_change_list`（单一实现，F-150）；`error` 非空表示
    清单含非法分隔符（`/` / `|`），调用方 [必须] 记进结论原因、[禁止] 静默按错集继续。

    批次多 change 时分支名不等于任何单个 change；页脚清单是唯一能表达
    「本批有哪些 change」的声明面（change fix-completeness-named-phantom D3）。
    """
    if not feat_dir:
        return [], None
    root = Path(dirpath) / "dev-notes" / "feature"
    for readme in sorted(root.glob(f"*-{feat_dir}/README.md")):
        try:
            text = readme.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        m = RE_CHANGE_LIST.search(text)
        if not m:
            return [], None
        raw = m.group(1).strip()
        return dev_notes_layout.split_change_list(raw)
    return [], None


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


def branch_name(dirpath):
    """当前 worktree 的 checkout 分支名（游离态返回空）。"""
    code, out, _ = git(dirpath, "branch", "--show-current")
    return out.strip() if code == 0 else ""


def named_change(branch):
    """命名匹配：`feature/<change>` -> `<change>`；非 feature 分支返回 None。"""
    if branch.startswith("feature/"):
        return branch[len("feature/"):] or None
    return None


def diff_changes(dirpath, base):
    """分支相对 `--base` 的三点 diff 命中的 `openspec/changes/<name>/`（排除 `archive/`）。"""
    code, out, _ = git(dirpath, "diff", "--name-only", f"{base}...HEAD")
    if code != 0:
        return set()
    return _names_from_paths(out.splitlines())


def worktree_changes(dirpath, changes_rel=CHANGES_REL):
    """工作树**未提交 / 未跟踪**的 change 目录（含 `.openspec.yaml`，排除 `archive/`）。

    用 `git status --porcelain` 取「本 worktree 引入或改动」的路径；相对基线已存在且
    未被触碰的 change 不算携带（那是基线带来的）。再以目录实有 + `.openspec.yaml`
    现状校验，兼作删除态（`D`）过滤。
    """
    code, out, _ = git(
        dirpath, "status", "--porcelain", "--untracked-files=all", "--", changes_rel,
    )
    if code != 0:
        return set()
    names = set()
    for line in out.splitlines():
        if len(line) < 4:
            continue
        status = line[:2]
        if "D" in status:
            continue
        path = line[3:].strip().strip('"')
        names |= _names_from_paths([path])
    return {
        n for n in names
        if (Path(dirpath) / changes_rel / n / ".openspec.yaml").is_file()
    }


def changed_paths(dirpath, base="master", ref="HEAD"):
    """`diff(base...ref)` ∪ （仅 `ref == HEAD` 时）工作树未提交/未跟踪的路径集。

    评估对象是 **ref** 而非"当前 worktree"：admit 在 master worktree 上评估
    feature 分支时传 ref=feature/<迭代>，才能看到分支自身的改动（工作区改动只属于
    当前检出，故 ref != HEAD 时不并入 status）。
    """
    paths = set()
    code, out, _ = git(dirpath, "diff", "--name-only", f"{base}...{ref}")
    if code == 0:
        paths |= {line.strip().replace("\\", "/") for line in out.splitlines() if line.strip()}
    if ref not in (None, "", "HEAD"):
        return paths
    code, out, _ = git(dirpath, "status", "--porcelain", "--untracked-files=all")
    if code == 0:
        for line in out.splitlines():
            if len(line) < 4:
                continue
            status = line[:2]
            if "D" in status:
                continue
            p = line[3:].strip().strip('"').replace("\\", "/")
            if " -> " in p:
                p = p.split(" -> ", 1)[1].strip()
            if p:
                paths.add(p)
    return paths


def carried_from_paths(paths):
    """路径集 -> 携带的 change 名集合（`openspec/changes/<name>/` 口径，排除 archive/）。"""
    return _names_from_paths(list(paths))


def iterations_from_paths(paths, iter_prefix="dev-notes/feature/"):
    """路径集 -> 被触碰的迭代目录名集合（`dev-notes/feature/<iter>/...` 口径）。"""
    out = set()
    for p in paths:
        norm = p.replace("\\", "/")
        if not norm.startswith(iter_prefix):
            continue
        rest = norm[len(iter_prefix):]
        name = rest.split("/", 1)[0]
        if name:
            out.add(name)
    return out


def branch_ledger(dirpath, remote="origin", base="master"):
    """只读分支台账：本地 / 远端 `feature/*` 逐条分类 + 尖端 SHA。

    分类：
      A 已并入 base（可删，本地 + 远端均属此类）
      B 未合并但有现场（该分支树内含 `dev-notes/feature/<feat_dir>/` 迭代目录）
      C 孤儿（未合并且无现场）-> 交 aind-feature-discard 人挑
    台账 [必须] 记录尖端 SHA：远端删除不可回滚，删除前以此留痕。
    """
    def refs(pattern):
        code, out, _ = git(dirpath, "for-each-ref", "--format=%(refname:short) %(objectname)", pattern)
        if code != 0:
            return {}
        rows = {}
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                rows[parts[0]] = parts[1]
        return rows

    local = refs("refs/heads/feature/")
    remote_refs = refs(f"refs/remotes/{remote}/feature/")
    entries = []
    for name, sha in sorted(local.items()):
        merged = git(dirpath, "merge-base", "--is-ancestor", sha, base)[0] == 0
        feat = name.split("/", 1)[1] if "/" in name else name
        has_scene = any(
            (Path(dirpath) / "dev-notes" / "feature" / f"{d}-{feat}").is_dir()
            for d in _dates(dirpath)
        )
        cls = "A" if merged else ("B" if has_scene else "C")
        entries.append({"scope": "local", "branch": name, "sha": sha, "class": cls})
    for name, sha in sorted(remote_refs.items()):
        merged = git(dirpath, "merge-base", "--is-ancestor", sha, base)[0] == 0
        entries.append({"scope": "remote", "branch": name, "sha": sha,
                        "class": "A" if merged else "C"})
    counts = {c: sum(1 for e in entries if e["class"] == c) for c in "ABC"}
    return {"base": base, "entries": entries, "counts": counts}


def _dates(dirpath):
    """迭代目录日期前缀集合（`<YYYY.MM.DD>-`），用于「有现场」判定。"""
    root = Path(dirpath) / "dev-notes" / "feature"
    if not root.is_dir():
        return set()
    return {p.name.split("-", 1)[0] for p in root.iterdir() if p.is_dir()}


def _names_from_paths(lines):
    """从 git 输出路径行提取 `openspec/changes/<name>/` 的 `<name>`（排除 `archive/`）。"""
    names = set()
    for line in lines:
        m = re.match(r"openspec/changes/([^/]+)/", line.strip().replace("\\", "/"))
        if m:
            seg = m.group(1)
            if seg and seg != "archive":
                names.add(seg)
    return names


def _openspec_list(dirpath, argv):
    """单次调用 `<argv...> list --json` 并解析；成功返回 dict（可能为空），失败返回 None。"""
    try:
        p = subprocess.run(
            argv + ["list", "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(dirpath),
        )
        data = json.loads(p.stdout)
    except Exception:
        return None
    if isinstance(data, dict):
        data = data.get("changes", [])
    out = {}
    for c in data:
        nm = c.get("name", "")
        if not nm:
            continue
        try:
            total = int(c.get("totalTasks") or 0)
            done = int(c.get("completedTasks") or 0)
        except (TypeError, ValueError):
            total = done = 0
        out[nm] = {"status": c.get("status", ""), "total": total, "done": done}
    return out


def change_statuses_with_source(dirpath, openspec_bin="openspec"):
    """change_statuses 的带来源版本：返回 (name -> {status, total, done}, source)。

    source ∈ "cli"（清单取得，可能为空 dict，即无活跃 change）| "cli-failed"
    （全部候选入口失败）。区分二者供盘点侧记因，避免「失败」与「真无 change」混淆。

    Windows 下同名入口可能不止一个（npm 的 .CMD/.PS1 shim、bun 全局 exe、无扩展
    sh shim），子进程裸名直调可能命中损坏入口（如指向已卸载安装路径的旧 launcher，
    rc!=0 且无输出）。按序尝试候选 argv，取首个成功解析的：
      1. 裸名（POSIX 与 shim 正常机器的快路径，行为不变）；
      2. `shutil.which` 解析出的绝对路径（Windows 下命中 npm 官方 shim，其转发
         目标由 shim 按自身所在目录解析，与全局包真实安装位置一致）。
    """
    candidates = [[openspec_bin]]
    if os.name == "nt":
        resolved = shutil.which(openspec_bin)
        if resolved and resolved != openspec_bin:
            candidates.append([resolved])
    for argv in candidates:
        out = _openspec_list(str(dirpath), argv)
        if out is not None:
            return out, "cli"
    return {}, "cli-failed"


def change_statuses(dirpath, openspec_bin="openspec"):
    """worktree 内 `openspec list --json` 的 name -> {status, total, done}（失败返回空）。

    全部失败返回空 dict（三态判定随即给 undecidable 交人判）；候选入口尝试逻辑
    （Windows shim 兼容）见 `change_statuses_with_source`。
    """
    return change_statuses_with_source(dirpath, openspec_bin)[0]


def verdict_of(changes):
    """由 changes 报数推出三态结论 -> (verdict, reason)。"""
    if not changes:
        return (
            "undecidable",
            "空集：无法解析出该 worktree 携带的 changes"
            "（无分支名、无 diff 命中、工作树亦无未提交 / 未跟踪 change 目录）",
        )
    untrusted = [c["change"] for c in changes if c["total"] <= 0]
    if untrusted:
        return (
            "undecidable",
            "任务数不可信（tasks.md 缺失或为空，total 0）：" + "、".join(untrusted),
        )
    unknown = [c["change"] for c in changes if c["status"] == "unknown"]
    if unknown:
        return (
            "undecidable",
            "change 未在 openspec 登记或状态不可得：" + "、".join(unknown),
        )
    incomplete = [c["change"] for c in changes if c["incomplete"] > 0]
    if incomplete:
        return "incomplete", "存在未完成 change：" + "、".join(incomplete)
    return "complete", "全部 change 已完成"


def collect(dirpath, base="master", openspec_bin="openspec"):
    """worktree 携带的 changes（命名 ∪ diff ∪ 工作树未提交/未跟踪 ∪ 页脚清单）+ 三态结论。

    `phantom` 字段记「名字像 change 但目录不存在」的条目（分支名 / 页脚清单），
    [禁止] 参与 `verdict` 判定（change fix-completeness-named-phantom D1/D2/D3）。
    """
    dirpath = Path(dirpath)
    sources = {}
    names = set()
    phantom = []

    branch = branch_name(str(dirpath))
    n = named_change(branch)
    if n:
        if _change_dir_exists(dirpath, n):
            names.add(n)
            sources.setdefault(n, "branch")
        else:
            phantom.append({"name": n, "source": "branch-name"})
    for x in diff_changes(str(dirpath), base):
        names.add(x)
        sources.setdefault(x, "diff")
    for x in worktree_changes(dirpath):
        names.add(x)
        sources.setdefault(x, "worktree")
    footer_items, footer_err = iter_declared_changes(dirpath, named_change(branch) or "")
    for x in footer_items:
        if _change_dir_exists(dirpath, x):
            names.add(x)
            sources.setdefault(x, "iteration-footer")
        else:
            phantom.append({"name": x, "source": "iteration-footer", "note": "声明了但未建"})

    statuses, status_source = change_statuses_with_source(dirpath, openspec_bin)

    changes = []
    for name in sorted(names):
        st = statuses.get(name)
        if st is None:
            changes.append({
                "change": name, "status": "unknown",
                "total": 0, "done": 0, "incomplete": 0,
                "source": sources.get(name, ""),
            })
        else:
            total, done = st["total"], st["done"]
            changes.append({
                "change": name, "status": st["status"],
                "total": total, "done": done, "incomplete": total - done,
                "source": sources.get(name, ""),
            })

    # 数据面退化（change fix-governance-dataplane-failopen §D5）：change 状态源
    # 不可信时三态一律 undecidable，原因码与 classify / gate 共用同一常量。
    if status_source != "cli":
        status = data_plane.source_status("changes", status_source)
        verdict, reason = "undecidable", data_plane.changes_code(status)
    else:
        verdict, reason = verdict_of(changes)
    if phantom and verdict == "undecidable" and reason.startswith("空集"):
        reason += "；另见 phantom：" + "、".join(p["name"] for p in phantom)
    if footer_err:
        # 页脚清单畸形（非法分隔符）：名字不入携带集，但错误 [必须] 可见（F-150）
        reason = (reason + "；" + footer_err) if reason else footer_err
    return {"verdict": verdict, "reason": reason, "changes": changes, "phantom": phantom}


def main():
    ap = argparse.ArgumentParser(description="worktree 携带的 changes 判定（三态）")
    ap.add_argument("--dir", required=True, help="worktree 目录")
    ap.add_argument("--base", default="master", help="diff 基线分支（默认 master）")
    ap.add_argument("--openspec", default="openspec", help="openspec 可执行文件")
    a = ap.parse_args()
    print(json.dumps(collect(a.dir, a.base, a.openspec), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
