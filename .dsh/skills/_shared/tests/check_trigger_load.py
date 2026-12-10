#!/usr/bin/env python3
"""触发面加载清单（advisory）：本轮触碰路径 -> 应加载的触发型规范。

判据权威：根 `AGENTS.md` §2.2（加载条件的唯一权威，§六.1）。本脚本只消费
`norms/agents-defaults.yaml` 的 `triggers:` 取值数据（change add-trigger-mechanical-signals），
不承载规则正文，也不做硬门禁——只输出 expected / declared / missing 供收口报告留痕与人复核。

用法：
    python check_trigger_load.py --paths "skills/a/SKILL.md,AGENTS.md"
    python check_trigger_load.py --base origin/master --report <报告路径>
    python check_trigger_load.py --paths ""        # 空集边界：expected 为空、rc=0

退出码：0 = missing 为空；1 = 有 missing；2 = 用法 / 环境错误（yaml 缺失、git 不可用）。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT_DEFAULT = Path(".")
TRIGGERS_REL = Path("norms") / "agents-defaults.yaml"
MANIFEST_LABEL = "触发面加载清单"
RE_NORM_PATH = re.compile(r"norms/[\w./-]+\.md")


def glob_to_regex(pattern: str) -> re.Pattern:
    """glob -> 正则：`**` 跨段、`*` 单段（不跨 `/`）、其余字面。"""
    out: list[str] = []
    i = 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "*":
            if i + 1 < len(pattern) and pattern[i + 1] == "*":
                out.append(".*")
                i += 2
                if i < len(pattern) and pattern[i] == "/":
                    i += 1
                continue
            out.append("[^/]*")
        elif ch == "?":
            out.append("[^/]")
        else:
            out.append(re.escape(ch))
        i += 1
    return re.compile("".join(out) + r"\Z")


def load_triggers(root: Path) -> list[dict]:
    """读 `triggers.paths`；yaml 缺失或不可解析抛 ValueError（由调用方转 rc=2）。"""
    path = root / TRIGGERS_REL
    if not path.is_file():
        raise ValueError(f"缺 {TRIGGERS_REL.as_posix()}（触发映射取值面不存在）")
    try:
        import yaml
    except ImportError as error:  # pragma: no cover - 环境缺少 PyYAML
        raise ValueError(f"PyYAML 不可用：{error}") from error
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = (((data or {}).get("triggers") or {}).get("paths")) or []
    if not isinstance(entries, list):
        raise ValueError("triggers.paths 不是列表")
    return entries


def match_paths(entries: list[dict], paths: list[str]) -> dict:
    """逐路径套映射，返回 `{matches, expected}`（norms 去重 + 排序）。"""
    matches: list[dict] = []
    expected: set[str] = set()
    for raw in paths:
        text = raw.strip().replace("\\", "/")
        if not text:
            continue
        hits = [
            str(entry.get("match") or "")
            for entry in entries
            if str(entry.get("match") or "") and glob_to_regex(str(entry["match"])).match(text)
        ]
        norms = sorted({
            str(ref) for entry in entries
            if str(entry.get("match") or "") and glob_to_regex(str(entry["match"])).match(text)
            for ref in (entry.get("norms") or [])
        })
        if not hits:
            continue
        matches.append({"path": text, "matches": hits, "norms": norms})
        expected.update(norms)
    return {"matches": matches, "expected": sorted(expected)}


def extract_declared(report_text: str) -> list[str]:
    """从报告的「触发面加载清单」行提取规范路径（字符串匹配，不做自然语言抽取）。"""
    found: set[str] = set()
    for line in report_text.splitlines():
        if MANIFEST_LABEL in line:
            found.update(RE_NORM_PATH.findall(line))
    return sorted(found)


def _git_paths(root: Path, base: str) -> list[str]:
    proc = subprocess.run(
        ["git", "-C", str(root), "diff", "--name-only", f"{base}...HEAD"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise ValueError(f"git diff 失败（base={base}）：{(proc.stderr or proc.stdout).strip()[:300]}")
    return [line.strip() for line in (proc.stdout or "").splitlines() if line.strip()]


def run(root: Path, *, paths: list[str] | None, base: str, report: Path | None) -> dict:
    empty = {"error": None, "matches": [], "expected": [], "declared": [], "missing": [], "ok": True}
    try:
        entries = load_triggers(root)
        touched = paths if paths is not None else _git_paths(root, base)
    except ValueError as error:
        return {**empty, "error": str(error), "ok": False}
    matched = match_paths(entries, touched)
    declared = extract_declared(report.read_text(encoding="utf-8")) if report and report.is_file() else []
    missing = [ref for ref in matched["expected"] if ref not in declared]
    return {
        "error": None,
        "matches": matched["matches"],
        "expected": matched["expected"],
        "declared": declared,
        "missing": missing,
        "ok": not missing,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="触发面加载清单（advisory）")
    parser.add_argument("--root", default=str(ROOT_DEFAULT), help="仓库根（缺省当前目录）")
    parser.add_argument("--paths", default=None, help="显式触碰路径集（逗号分隔；空串 = 空集）")
    parser.add_argument("--base", default="origin/master", help="git base（未给 --paths 时生效）")
    parser.add_argument("--report", default=None, help="报告路径（提取 declared 清单行）")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args(argv)

    paths = None if args.paths is None else [item for item in args.paths.split(",")]
    report = Path(args.report) if args.report else None
    result = run(Path(args.root), paths=paths, base=args.base, report=report)

    if args.format == "text":
        if result["error"]:
            print(f"[trigger-load] {result['error']}")
            return 2
        print(
            f"触发面加载清单（check_trigger_load.py）：expected {len(result['expected'])}"
            f" / declared {len(result['declared'])} / missing {len(result['missing'])}"
            + (f"（{'，'.join(result['missing'])}）" if result["missing"] else "")
        )
        return 0 if result["ok"] else 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["error"]:
        return 2
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
