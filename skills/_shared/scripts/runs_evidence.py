#!/usr/bin/env python3
"""runs_evidence —— runs 留档件按龄外置（F-142）

按证据根保留 `latest/` + 最近 `--keep` 个 run 目；更早的 **git 跟踪** run 目
确定性压入 `~/.aindops/evidence/<namespace>/runs/<root-key>-<ts>.zip`，逐件
`sha256` / bytes 写入同根 `runs/manifest.jsonl`，随后 `git rm -r`。

边界：F-137 的 `runs/archive.zip` 与已有 manifest 不动；不借 raw 通道，
不写 `dev-notes/raw/manifest.jsonl`；不重写历史。

用法：
    python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3 [--dry-run]
    python skills/_shared/scripts/runs_evidence.py verify --repo .
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _namespace(repo):
    p = Path(repo) / "deploy" / "project.yaml"
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("namespace:"):
                v = line.split(":", 1)[1].strip().strip("'\"")
                if v:
                    return v
    except OSError:
        pass
    return "aindops"


def _git_files(repo):
    out = _git(repo, "ls-files", "--", "dev-notes")
    if out.returncode != 0:
        raise SystemExit("git ls-files 失败：" + (out.stderr or "").strip())
    return [p for p in (out.stdout or "").splitlines() if p]


def _collect(repo):
    """返回 {root: {run_dir: [paths]}}（只跟踪面；跳过 archive.zip / manifest.jsonl）。"""
    byroot = {}
    for path in _git_files(repo):
        if "/runs/" not in path:
            continue
        idx = path.find("/runs/")
        root = path[:idx]
        rest = path[idx + len("/runs/"):]
        seg = rest.split("/")[0] if rest else ""
        if not seg or seg in ("archive.zip", "manifest.jsonl") or "/" not in rest:
            continue
        byroot.setdefault(root, {}).setdefault(seg, []).append(path)
    return byroot


def _root_key(root):
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", root.replace("/", "__")).strip("-")[:120] or "root"


def _manifest_path(root):
    return Path(root) / "runs" / "manifest.jsonl"


def _manifest_rows(root):
    p = _manifest_path(root)
    rows = []
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue
    return rows


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _atomic_zip(target, entries):
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for rel, data in entries:
            zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 5, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, data)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None:
            tmp.unlink(missing_ok=True)
            raise SystemExit("zip 自校验失败：" + str(target))
    os.replace(tmp, target)


def externalize(repo, keep=3, evidence_root=None, namespace=None, dry_run=False):
    repo = Path(repo)
    namespace = namespace or _namespace(repo)
    evidence = Path(evidence_root or (Path.home() / ".aindops" / "evidence")) / namespace / "runs"
    byroot = _collect(repo)
    stats = {"roots": 0, "kept": 0, "to_externalize": 0, "existing_archives": 0,
             "zips": 0, "manifest_rows": 0, "duplicates": 0}
    ts = datetime.now(timezone.utc).astimezone().strftime("%Y%m%d-%H%M%S")
    for root, dirs in sorted(byroot.items()):
        stats["roots"] += 1
        names = sorted(dirs)
        keep_names = names[-keep:] if keep else []
        arch = names[:-keep] if keep else names
        stats["kept"] += len(keep_names)
        if (Path(root) / "runs" / "archive.zip").is_file():
            stats["existing_archives"] += 1
        if not arch:
            continue
        existing = {r.get("path") for r in _manifest_rows(repo / root)}
        arch = [n for n in arch if not any(p in existing for p in dirs[n])]
        stats["duplicates"] += sum(1 for n in names[:-keep] if any(p in existing for p in dirs[n]))
        if not arch:
            continue
        stats["to_externalize"] += len(arch)
        entries = []
        for n in arch:
            for p in sorted(dirs[n]):
                data = (repo / p).read_bytes()
                entries.append((p, data))
        if dry_run:
            continue
        zip_name = f"{_root_key(root)}-{ts}.zip"
        target = evidence / zip_name
        _atomic_zip(target, entries)
        stats["zips"] += 1
        manifest = _manifest_path(repo / root)
        manifest.parent.mkdir(parents=True, exist_ok=True)
        with manifest.open("a", encoding="utf-8") as fh:
            for rel, data in entries:
                fh.write(json.dumps({
                    "path": rel,
                    "sha256": _sha256_bytes(data),
                    "bytes": len(data),
                    "archive": f"{namespace}/runs/{zip_name}",
                    "root": root,
                    "round": rel.split("/runs/")[1].split("/")[0],
                    "ts": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
                }, ensure_ascii=False) + "\n")
                stats["manifest_rows"] += 1
        rm = _git(repo, "rm", "-r", "--quiet", *[f"{root}/runs/{n}" for n in arch])
        if rm.returncode != 0:
            raise SystemExit("git rm 失败：" + (rm.stderr or "").strip())
    return stats


def verify(repo, evidence_root=None, namespace=None):
    repo = Path(repo)
    namespace = namespace or _namespace(repo)
    evidence = Path(evidence_root or (Path.home() / ".aindops" / "evidence")) / namespace / "runs"
    roots = files = ok = failures = 0
    manifests = sorted(Path(repo).glob("dev-notes/**/runs/manifest.jsonl"))
    for manifest in manifests:
        root = str(manifest.parent.parent)
        rows = _manifest_rows(root)
        if not rows:
            continue
        roots += 1
        for row in rows:
            files += 1
            archive = Path(evidence_root or (Path.home() / ".aindops" / "evidence")) / row.get("archive", "")
            try:
                with zipfile.ZipFile(archive) as z:
                    data = z.read(row["path"])
            except (OSError, KeyError, zipfile.BadZipFile):
                failures += 1
                print("MISSING", row.get("path"), file=sys.stderr)
                continue
            if len(data) != int(row.get("bytes", -1)) or _sha256_bytes(data) != row.get("sha256"):
                failures += 1
                print("MISMATCH", row.get("path"), file=sys.stderr)
            else:
                ok += 1
    print(json.dumps({"roots": roots, "files": files, "ok": ok, "failures": failures},
                     ensure_ascii=False, indent=2))
    return 1 if failures else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="runs 留档件按龄外置（archive.zip 不动）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("externalize", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--repo", default=".")
        p.add_argument("--evidence-root", default=None)
        p.add_argument("--namespace", default=None)
        if name == "externalize":
            p.add_argument("--keep", type=int, default=3)
            p.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "externalize":
        if a.keep < 0:
            print("runs_evidence：--keep 必须 >= 0", file=sys.stderr)
            return 2
        stats = externalize(a.repo, keep=a.keep, evidence_root=a.evidence_root,
                            namespace=a.namespace, dry_run=a.dry_run)
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        return 0
    return verify(a.repo, evidence_root=a.evidence_root, namespace=a.namespace)


if __name__ == "__main__":
    sys.exit(main())
