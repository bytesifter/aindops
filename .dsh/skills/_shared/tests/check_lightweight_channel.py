#!/usr/bin/env python3
"""轻量通道守卫（硬判）：`Lightweight-Channel` trailer + 白名单 + 规模阈值 + 无行为契约变更。

判据权威：`norms/flow/AGENTS-workbench.md` §一「免开通道」（唯一权威，§六.7）。
取值权威：`norms/agents-defaults.yaml` 的 `admission.lightweight` 段（可迭代，§六.5）。
本脚本只做机械复核，不承载判据正文。

为什么硬判（与 `check_trigger_load.py` 的 advisory 相反）：轻量通道授的是「免全流程」的授权，
若可 advisory 忽略，等于授权可自证。

用法：
    python check_lightweight_channel.py                 # 校验 HEAD
    python check_lightweight_channel.py --commit <sha>
退出码：0 = 四项全过；1 = 有 finding；2 = 用法 / 环境错误。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TRIGGERS_REL = Path("norms") / "agents-defaults.yaml"
RE_TRAILER = re.compile(r"(?m)^Lightweight-Channel:\s*(.*)$")
BEHAVIOR_PREFIXES = ("norms/", "cli/", "deploy/")
BEHAVIOR_SUFFIXES = ("/SKILL.md",)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def load_admission(root: Path) -> dict:
    path = root / TRIGGERS_REL
    if not path.is_file():
        raise ValueError(f"缺 {TRIGGERS_REL.as_posix()}")
    try:
        import yaml
    except ImportError as error:  # pragma: no cover
        raise ValueError(f"PyYAML 不可用：{error}") from error
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    admission = (data.get("admission") or {}).get("lightweight")
    if not isinstance(admission, dict) or not admission:
        raise ValueError("缺 admission.lightweight 段（轻量通道取值面不存在）")
    return admission


def commit_message(root: Path, commit: str) -> str:
    proc = _git(root, "show", "-s", "--format=%B", commit)
    if proc.returncode != 0:
        raise ValueError(f"读 commit 失败（{commit}）：{(proc.stderr or proc.stdout).strip()[:200]}")
    return proc.stdout or ""


def commit_numstat(root: Path, commit: str) -> tuple[list[str], int]:
    proc = _git(root, "show", "--numstat", "--format=", commit)
    if proc.returncode != 0:
        raise ValueError(f"读 numstat 失败（{commit}）：{(proc.stderr or proc.stdout).strip()[:200]}")
    files: list[str] = []
    lines = 0
    for raw in (proc.stdout or "").splitlines():
        if not raw.strip():
            continue
        parts = raw.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, path = parts[0], parts[1], parts[2]
        files.append(path.replace("\\", "/"))
        for value in (added, deleted):
            if value.isdigit():
                lines += int(value)
    return files, lines


def _in(paths: list[str], target: str, *, prefix: bool) -> bool:
    normalized = target.replace("\\", "/")
    for item in paths:
        entry = str(item).replace("\\", "/")
        if prefix:
            if normalized == entry.rstrip("/") or normalized.startswith(entry if entry.endswith("/") else entry + "/"):
                return True
        elif normalized == entry:
            return True
    return False


def check(root: Path, commit: str) -> dict:
    empty = {"ok": True, "findings": [], "trailer": None, "files": 0, "changed_lines": 0,
             "commit": commit, "error": None}
    if not commit:
        return {**empty, "ok": False, "error": "--commit 不能为空"}
    try:
        admission = load_admission(root)
        message = commit_message(root, commit)
        files, changed_lines = commit_numstat(root, commit)
    except ValueError as error:
        return {**empty, "ok": False, "error": str(error)}

    findings: list[str] = []
    match = RE_TRAILER.search(message)
    trailer_reason = (match.group(1).strip() if match else "")
    if not match:
        findings.append("缺 `Lightweight-Channel: <理由>` trailer（轻量通道必须留痕）")
    elif not trailer_reason:
        findings.append("trailer 理由为空（`Lightweight-Channel:` 后必须写理由）")

    paths_cfg = [str(item) for item in (admission.get("paths") or [])]
    exclude_cfg = [str(item) for item in (admission.get("exclude") or [])]
    max_files = int(admission.get("max_files") or 0)
    max_lines = int(admission.get("max_changed_lines") or 0)

    for path in files:
        behavior = (path.startswith(BEHAVIOR_PREFIXES)
                    or any(path.endswith(suffix) for suffix in BEHAVIOR_SUFFIXES))
        if behavior:
            findings.append(f"行为契约面改动不得走轻量通道：{path}（含 norms/ / cli/ / deploy/ 或 SKILL.md）")
        if not _in(paths_cfg, path, prefix=True):
            findings.append(f"触碰路径不在轻量白名单：{path}")
        if _in(exclude_cfg, path, prefix=True):
            findings.append(f"触碰路径属排除面（台账 / 事件流由单写者提交）：{path}")

    if files and max_files and len(files) > max_files:
        findings.append(f"文件数 {len(files)} 超出阈值 {max_files}")
    if max_lines and changed_lines > max_lines:
        findings.append(f"行数 {changed_lines} 超出阈值 {max_lines}")

    return {
        "ok": not findings,
        "findings": findings,
        "trailer": trailer_reason or None,
        "files": len(files),
        "changed_lines": changed_lines,
        "commit": commit,
        "error": None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="轻量通道守卫（硬判）")
    parser.add_argument("--root", default=".", help="仓库根（缺省当前目录）")
    parser.add_argument("--commit", default="HEAD", help="被测提交（缺省 HEAD）")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args(argv)

    result = check(Path(args.root), args.commit)

    if args.format == "text":
        if result["error"]:
            print(f"[lightweight-channel] {result['error']}")
            return 2
        if result["ok"]:
            print(f"轻量通道四项通过：files={result['files']} lines={result['changed_lines']} trailer={result['trailer']}")
            return 0
        print("轻量通道不合规：")
        for item in result["findings"]:
            print(f"  - {item}")
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["error"]:
        return 2
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
