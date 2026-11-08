#!/usr/bin/env python3
"""迁移映射脚本 v2（D8，一次性使用不入库，留痕本迭代 test-reports/）。

修正 v1 键粒度：键 = 目录级两段（<树>/<名> 或 test-reports/<名>），与探索期 201 键口径一致；
同名 change 跨树是同一迭代的不同树段，映射目标同一迭代目录，不合并键。

输入：本 worktree（master 第一父链）
输出：
  1. iter-migrate-map.tsv  源目录 → 目标目录映射清单（分组标注 claimed / unclaimed / conflicted）
  2. stdout 统计：覆盖 / 零冲突 / 同名跨树一致性复核
"""
import subprocess
import sys
import re
from pathlib import Path

REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
OUT = REPO / "dev-notes/feature/2026.11.08-converge-dev-notes-strata/test-reports/iter-migrate-map.tsv"

def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout.strip()

# ── 1. 盘点当前键全集（目录级 201）────────────────────────────
TREES = ["requirements", "proposals", "test-plans"]
keys = {}   # key = "tree/name" | "test-reports/name" → dict

for tree in TREES:
    base = REPO / "dev-notes/archive" / tree
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        n = sum(1 for _ in d.rglob("*") if _.is_file())
        keys[f"{tree}/{d.name}"] = {"tree": tree, "name": d.name, "files": n, "merges": set()}

tr_base = REPO / "dev-notes/test-reports"
for d in sorted(p for p in tr_base.iterdir() if p.is_dir()):
    if d.name == "master":
        continue
    n = sum(1 for _ in d.rglob("*") if _.is_file())
    keys[f"test-reports/{d.name}"] = {"tree": "test-reports", "name": d.name, "files": n, "merges": set()}

# ── 2. 第一父链 merge 逐个认领（diff 新增文件的**历史路径**）──
merges = []
for line in git("log", "--first-parent", "--merges", "--format=%H|%ad|%s", "--date=short").splitlines():
    h, ad, subj = line.split("|", 2)
    merges.append((h, ad, subj))

HIST_PREFIX = ("dev-notes/proposals/", "dev-notes/requirements/", "dev-notes/test-plans/",
               "dev-notes/test-reports/")
for h, ad, subj in merges:
    for f in git("diff", "--name-only", "--diff-filter=A", f"{h}^1", h).splitlines():
        if not f.startswith(HIST_PREFIX):
            continue
        parts = f.split("/")
        if len(parts) < 4:
            continue
        key = f"{parts[1]}/{parts[2]}"
        if key in keys:
            keys[key]["merges"].add((h[:7], ad, subj))

# ── 3. 判定 + 目标目录 ─────────────────────────────────────────
def feat_dir_from(subj):
    # 英文 Merge branch 'feature/xxx' / 中文「merge: 合入 feature/xxx」「feature/xxx 并入 master」
    m = re.search(r"feature/([A-Za-z0-9._-]+)", subj)
    return m.group(1) if m else ""

rows, unclaimed, conflicted = [], [], []
for key, info in sorted(keys.items()):
    ms = sorted(info["merges"], key=lambda x: x[1])
    if len(ms) == 1:
        h, ad, subj, status, fd = ms[0][0], ms[0][1], ms[0][2], "claimed", feat_dir_from(ms[0][2])
    elif len(ms) == 0:
        h, ad, subj, status, fd = "", "", "", "unclaimed", ""
        unclaimed.append(key)
    else:
        h, ad, subj, status, fd = ms[0][0], ms[-1][1], ";".join(m[2] for m in ms), f"conflicted({len(ms)})", ""
        conflicted.append(key)
    if status == "claimed":
        if info["tree"] == "test-reports":
            target = f"dev-notes/feature/{ad}-{fd}/test-reports/{info['name']}"
        else:
            target = f"dev-notes/feature/{ad}-{fd}/legacy/{info['tree']}/{info['name']}"
        if not fd:
            target = ""
    else:
        target = ""
    rows.append((key, info["name"], info["cur_src"] if "cur_src" in info else
                 (f"dev-notes/test-reports/{info['name']}" if info["tree"] == "test-reports"
                  else f"dev-notes/archive/{info['tree']}/{info['name']}"),
                 status, h, ad, fd, target, info["files"], subj))

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("key\tname\tcur_src\tstatus\tmerge\tmerge_date\tfeat_dir\ttarget\tfiles\tsubject\n")
    for r in rows:
        fh.write("\t".join(str(x) for x in r) + "\n")

# ── 4. 统计 + 同名跨树一致性复核 ──────────────────────────────
claimed = [r for r in rows if r[3] == "claimed"]
claimed_ok = [r for r in claimed if r[7]]
print(f"键全集: {len(keys)}（三树 {len(keys)-98} + 证据 98）—— 期望 201")
print(f"精确认领: {len(claimed)}（其中 target 有效 {len(claimed_ok)}）  "
      f"未认领: {len(unclaimed)}  冲突: {len(conflicted)}")
print(f"feat_dir 提取失败: {len(claimed) - len(claimed_ok)}")

# 同名 change 跨树应认领同一 merge（同一迭代边界）
by_name = {}
for r in claimed_ok:
    by_name.setdefault(r[1], set()).add((r[4], r[5], r[6]))
cross = {n: ms for n, ms in by_name.items() if len(ms) > 1}
print(f"同名跨树认领不一致（冲突异常）: {len(cross)}")
for n, ms in sorted(cross.items())[:8]:
    print(f"  {n}: {sorted(ms)}")

# 同名目录的 merge 认领应覆盖其全部树段（树段缺认领 = 覆盖面缺口）
no_claim_names = {}
for r in rows:
    if r[3] != "claimed":
        no_claim_names.setdefault(r[1], []).append(r[0])
partial = {n: ks for n, ks in no_claim_names.items()
           if n in by_name and len(ks) < len([r for r in rows if r[1] == n])}
print(f"同名部分认领（部分树段有 merge、部分无）: {len(partial)}")
for n, ks in sorted(partial.items())[:8]:
    print(f"  {n}: {ks}")

if unclaimed:
    print(f"未认领键（{len(unclaimed)}）:", ", ".join(unclaimed))
if conflicted:
    print(f"冲突键（{len(conflicted)}）:", ", ".join(conflicted))
print(f"清单: {OUT}")
