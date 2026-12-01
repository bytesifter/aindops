#!/usr/bin/env python3
"""raw_evidence.py —— raw 原始件外置（唯一入口，纯标准库）

契约：`skills/_shared/references/raw-evidence-contract.md`（change repo-volume-budget，
D-26 裁决 B1）。外置 = zip 落外置根 + 解压回读 sha256 对拍 + manifest 追加；
任一失配 [禁止] 删原文件。

用法:
    python raw_evidence.py externalize --root <仓库根> --files <file1,file2,…>
                          [--round <轮次标识>] [--evidence-root <外置根>]
    python raw_evidence.py verify --root <仓库根> [--evidence-root <外置根>]
退出码: 0 成功；1 有 findings；2 参数 / 读取失败。
"""

import argparse
import hashlib
import json
import os
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

MANIFEST = Path("dev-notes") / "raw" / "manifest.jsonl"


def _default_evidence_root() -> Path:
    """外置根缺省：~/.aindops/evidence 优先；旧根 ~/.andops/evidence 兼容回退（更名过渡期，stderr 记因）。"""
    home = Path.home()
    nu = home / ".aindops" / "evidence"
    if nu.is_dir():
        return nu
    legacy = home / ".andops" / "evidence"
    if legacy.is_dir():
        print(
            "[raw-evidence] 外置根 ~/.andops 已更名 ~/.aindops（本版兼容读旧根；请迁移目录后使用新根）",
            file=sys.stderr,
        )
        return legacy
    return nu


DEFAULT_EVIDENCE_ROOT = _default_evidence_root()


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_manifest(root: Path) -> list[dict]:
    path = root / MANIFEST
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def _manifest_find(rows: list[dict], path: str, round_id: str) -> dict | None:
    return next((r for r in rows if r.get("path") == path and r.get("round") == round_id), None)


def _append_manifest(root: Path, row: dict) -> None:
    path = root / MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def externalize(root: Path, files: list[Path], *, round_id: str, evidence_root: Path) -> dict:
    """外置逐件：zip → 解压回读对拍 → manifest 追加。任一失配即停（整批不删原文件）。"""
    findings: list[str] = []
    rows = _load_manifest(root)
    archive_rel = f"{round_id}/raw.zip"
    archive_path = evidence_root / archive_rel
    appended: list[dict] = []
    skipped: list[str] = []
    for source in files:
        source = Path(source)
        rel = source.relative_to(root).as_posix()
        if not source.is_file():
            findings.append(f"{rel}: 源件不存在")
            continue
        if _manifest_find(rows, rel, round_id) is not None:
            skipped.append(rel)
            continue
        original = source.read_bytes()
        digest = _sha256(original)
        # zip 外置（单件一包内聚合，逐件独立条目）
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive_path, "a", compression=zipfile.ZIP_DEFLATED) as zf:
            if rel in zf.namelist():
                findings.append(f"{rel}: 外置包内已存在同名条目（round 复用？）")
                continue
            zf.writestr(rel, original)
        # 守恒：解压回读哈希对拍
        with zipfile.ZipFile(archive_path) as zf:
            roundtrip = zf.read(rel)
        if _sha256(roundtrip) != digest:
            findings.append(f"{rel}: 解压回读哈希失配（{digest[:8]}≠{_sha256(roundtrip)[:8]}）——[禁止] 删原文件")
            continue
        row = {
            "path": rel,
            "sha256": digest,
            "bytes": len(original),
            "archive": archive_rel,
            "round": round_id,
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        _append_manifest(root, row)
        rows.append(row)
        appended.append(row)
    return {
        "ok": not findings,
        "findings": findings,
        "appended": appended,
        "skipped_duplicate": skipped,
        "archive": str(archive_path) if archive_path.exists() else None,
    }


def verify(root: Path, evidence_root: Path) -> dict:
    """manifest 全量对账：外置件存在 + 哈希可复核。返回缺失 / 失配清单。"""
    rows = _load_manifest(root)
    findings: list[str] = []
    checked = 0
    for row in rows:
        archive = evidence_root / str(row.get("archive") or "")
        if not archive.is_file():
            findings.append(f"{row['path']}: 外置包缺失（{row['archive']}）")
            continue
        try:
            with zipfile.ZipFile(archive) as zf:
                roundtrip = zf.read(str(row["path"]))
        except (KeyError, zipfile.BadZipFile) as error:
            findings.append(f"{row['path']}: 外置包读不出原件（{error}）")
            continue
        if _sha256(roundtrip) != row.get("sha256"):
            findings.append(f"{row['path']}: 哈希失配（外置件被改动？）")
            continue
        checked += 1
    return {"ok": not findings, "findings": findings, "checked": checked, "manifest_rows": len(rows)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="raw 证据外置工具（契约 raw-evidence-contract.md）")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ex = sub.add_parser("externalize", help="外置 raw 原始件：zip + 守恒对拍 + manifest 追加")
    p_ex.add_argument("--root", default=".", help="仓库根")
    p_ex.add_argument("--files", required=True, help="待外置文件（逗号分隔，仓库根相对或绝对）")
    p_ex.add_argument("--round", required=True, help="采集轮次标识（如迭代名）")
    p_ex.add_argument("--evidence-root", default=None, help="外置根（缺省 ~/.aindops/evidence；旧根兼容回退）")

    p_vf = sub.add_parser("verify", help="manifest 全量对账：外置件存在 + 哈希复核")
    p_vf.add_argument("--root", default=".", help="仓库根")
    p_vf.add_argument("--evidence-root", default=None, help="外置根（缺省 ~/.aindops/evidence；旧根兼容回退）")

    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    evidence_root = Path(args.evidence_root).resolve() if getattr(args, "evidence_root", None) else DEFAULT_EVIDENCE_ROOT
    evidence_root = evidence_root / "andops"

    if args.command == "externalize":
        files = [Path(f.strip()) for f in args.files.split(",") if f.strip()]
        result = externalize(root, files, round_id=args.round, evidence_root=evidence_root)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if args.command == "verify":
        result = verify(root, evidence_root)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
