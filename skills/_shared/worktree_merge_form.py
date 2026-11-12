#!/usr/bin/env python3
"""worktree_merge_form —— 准入合并形态判定（单一权威，纯标准库，只读）

对「feature → master 合并」的**形态事实**做只读判定，与门禁内容判定
（`worktree_merge_check.py`）分离：门禁在合并前判 feature 侧内容；本模块在
master worktree 判「合并动作是否真的产生了 `--no-ff` 合并提交」。

两模式：

- `precheck`（不带 `--before`）：feature 是否已入 HEAD 主干；若已入，是否留下
  「第二父 == feature」的合并提交。
- `postmerge`（带 `--before`）：HEAD 是否为合并提交，且第一父 == `before`、
  第二父 == `feature`。

状态与退出码：

- `0` = `pending` / `already_merged` / `ok`
- `1` = `bypassed` / `invalid`
- `2` = `undecidable`（非 git / ref 缺失 / 命令失败；[禁止] 当通过）

用法：

    python worktree_merge_form.py --dir <master worktree> --feature <sha|ref> [--before <sha|ref>] [--json]

只读：仅 `rev-parse` / `rev-list` / `merge-base` / `log`，不写 git 状态。
"""

import argparse
import json
import subprocess
import sys

EXIT_CODES = {
    "pending": 0,
    "already_merged": 0,
    "ok": 0,
    "bypassed": 1,
    "invalid": 1,
    "undecidable": 2,
}


def _run(dirpath, args):
    """跑只读 git 命令；返回 (rc, stdout)；不可执行返回 (None, "")。"""
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except OSError:
        return None, ""
    return proc.returncode, proc.stdout


def _git(dirpath, args):
    rc, out = _run(dirpath, args)
    return out if rc == 0 else None


def _rev(dirpath, ref):
    out = _git(dirpath, ["rev-parse", "--verify", f"{ref}^{{commit}}"])
    if out is None:
        return None
    sha = out.strip().splitlines()
    return sha[0] if sha else None


def _parents(dirpath, sha):
    out = _git(dirpath, ["rev-list", "--parents", "-n", "1", sha])
    if out is None:
        return None
    parts = out.split()
    return parts[1:] if parts else None


def _is_ancestor(dirpath, ancestor, descendant):
    rc, _ = _run(dirpath, ["merge-base", "--is-ancestor", ancestor, descendant])
    if rc is None or rc > 1:
        return None
    return rc == 0


def _find_merge(dirpath, feature):
    """在 HEAD 历史里找「第二父 == feature」的合并提交，返回其 SHA 或 None。"""
    out = _git(dirpath, ["log", "--merges", "--format=%H %P", "HEAD"])
    if out is None:
        return None
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[2] == feature:
            return parts[0]
    return None


def precheck(dirpath, feature):
    head = _rev(dirpath, "HEAD")
    tip = _rev(dirpath, feature)
    if head is None or tip is None:
        return {
            "verdict": "undecidable", "head": head, "feature": tip,
            "merge_sha": None, "reasons": ["无法解析 HEAD 或 feature ref"],
        }
    ancestor = _is_ancestor(dirpath, tip, head)
    if ancestor is None:
        return {
            "verdict": "undecidable", "head": head, "feature": tip,
            "merge_sha": None, "reasons": ["git merge-base 不可判"],
        }
    if not ancestor:
        return {
            "verdict": "pending", "head": head, "feature": tip,
            "merge_sha": None, "reasons": [],
        }
    merge_sha = _find_merge(dirpath, tip)
    if merge_sha is None:
        return {
            "verdict": "bypassed", "head": head, "feature": tip,
            "merge_sha": None,
            "reasons": ["feature 已入 HEAD 主干，但历史中无第二父为 feature 的合并提交"],
        }
    return {
        "verdict": "already_merged", "head": head, "feature": tip,
        "merge_sha": merge_sha, "reasons": [],
    }


def postmerge(dirpath, before, feature):
    head = _rev(dirpath, "HEAD")
    base = _rev(dirpath, before)
    tip = _rev(dirpath, feature)
    result = {
        "verdict": "undecidable", "head": head, "before": base, "feature": tip,
        "first_parent": None, "second_parent": None, "merge_sha": None,
        "reasons": [],
    }
    if head is None or base is None or tip is None:
        result["reasons"] = ["无法解析 HEAD / before / feature（ref 缺失或非 git 目录）"]
        return result
    parents = _parents(dirpath, head)
    if parents is None:
        result["reasons"] = ["git rev-list 不可判"]
        return result
    if len(parents) < 2:
        result["verdict"] = "invalid"
        result["merge_sha"] = head
        result["reasons"] = ["head-not-merge：HEAD 不是合并提交（FF 或人工单提交）"]
        return result
    first, second = parents[0], parents[1]
    result.update({"first_parent": first, "second_parent": second, "merge_sha": head})
    reasons = []
    if first != base:
        reasons.append("parent-mismatch：第一父不是合并前 master（主干被并发移动）")
    if second != tip:
        reasons.append("parent-mismatch：第二父不是 feature 尖端（合错对象）")
    if reasons:
        result["verdict"] = "invalid"
        result["reasons"] = reasons
    else:
        result["verdict"] = "ok"
    return result


def exit_code(verdict):
    return EXIT_CODES.get(verdict, 2)


def main(argv=None):
    ap = argparse.ArgumentParser(description="准入合并形态判定（只读）")
    ap.add_argument("--dir", required=True, help="master worktree 根目录")
    ap.add_argument("--feature", required=True, help="feature 分支全 ref 或尖端 SHA")
    ap.add_argument("--before", default=None, help="合并前记录的 master HEAD（postmerge 模式）")
    ap.add_argument("--json", action="store_true", help="stdout 输出单对象 JSON")
    args = ap.parse_args(argv)

    if args.before:
        result = postmerge(args.dir, args.before, args.feature)
        result["mode"] = "postmerge"
    else:
        result = precheck(args.dir, args.feature)
        result["mode"] = "precheck"

    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"verdict={result['verdict']} mode={result['mode']}")
        if result.get("merge_sha"):
            print(f"merge_sha={result['merge_sha']}")
        for reason in result.get("reasons") or []:
            print(f"reason={reason}", file=sys.stderr)
    return exit_code(result["verdict"])


if __name__ == "__main__":
    sys.exit(main())
