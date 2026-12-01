#!/usr/bin/env python3
"""[ns] `ns` 归一规则的可执行校验（规则正文见 norms/flow/AGENTS-deploy.md §四）。

判据：
  1. 对本仓**真实分支名**套用规则，产出 [必须] 是合法 DNS-1123 名（`[a-z0-9-]`、不以 `-` 起止、≤63）；
  2. 同一项目前缀下，不同分支 [必须] 归一到不同 `ns`（含超长分支：截断处不得撞名）；
  3. 形态：`feature/align-x` → `feature-align-x`（保留 `feature-` 段）；
     超长（>63）→ 前 54 位 + `-` + 8 位哈希（哈希取自归一前原串）。
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NS_MAX = 63
NS_KEEP = 54
HASH_LEN = 8
VALID = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")


def normalize_ns(raw: str) -> str:
    s = raw.lower()
    s = re.sub(r"[^a-z0-9-]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if len(s) > NS_MAX:
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:HASH_LEN]
        s = s[:NS_KEEP].strip("-") + "-" + digest
    return s


def branches() -> list[str]:
    out = subprocess.run(
        ["git", "-C", str(ROOT), "for-each-ref", "--format=%(refname:short)", "refs/heads", "refs/remotes"],
        capture_output=True, text=True, check=False,
    )
    names = []
    for line in out.stdout.splitlines():
        n = line.strip()
        if not n or n.endswith("/HEAD"):
            continue
        n = re.sub(r"^origin/", "", n)
        names.append(n)
    return sorted(set(names))


def main() -> int:
    fails = []

    # (3) 形态
    if normalize_ns("feature/align-x") != "feature-align-x":
        fails.append(f"形态不符：feature/align-x -> {normalize_ns('feature/align-x')}")
    long_raw = "feature/" + "a" * 80
    long_ns = normalize_ns(long_raw)
    if len(long_ns) != NS_MAX or not re.fullmatch(r"[a-z0-9-]{%d}-[0-9a-f]{%d}" % (NS_KEEP, HASH_LEN), long_ns):
        fails.append(f"超长形态不符（len={len(long_ns)}）：{long_ns}")

    # (2) 超长不得撞名：共享前 80 字符、尾部不同的两支
    a_raw = "feature/" + "b" * 76 + "-one"
    b_raw = "feature/" + "b" * 76 + "-two"
    if normalize_ns(a_raw) == normalize_ns(b_raw):
        fails.append("超长撞名：尾部不同的两支归一到同一 ns")

    # (1)+(2) 真实分支名
    names = branches()
    if not names:
        print("[ns] 未取到分支名（git 不可用或无分支）")
        return 1
    for prefix in ("aindops", "opencode-plan-mate"):
        seen: dict[str, str] = {}
        for br in names:
            ns = normalize_ns(f"{prefix}-{br}")
            if len(ns) > NS_MAX or not VALID.fullmatch(ns):
                fails.append(f"非法 ns（{len(ns)}）：{prefix} + {br} -> {ns}")
            if ns in seen:
                fails.append(f"ns 撞名：{ns}（{seen[ns]} 与 {br}）")
            seen[ns] = br

    for f in fails:
        print(f"[ns] {f}")
    print(f"[ns] ns 归一校验：{len(fails)} 处不符（{len(names)} 分支 × 2 前缀）")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
