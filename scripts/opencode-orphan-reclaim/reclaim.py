#!/usr/bin/env python3
"""reclaim —— OpenCode「孤儿工作树记录 + 空目录」一次性受控补救工具（纯标准库）

背景：OpenCode 创建/管理本地工作树；若外部用 `git worktree remove` 先删，OpenCode 记录
会变成「不可用」——`DELETE /api/worktree` 永久 400、`refresh` 空操作，且记录派生的
loaded location 会锁住目录。本工具执行受控补救。

**机制（实测）**：
  · 目录：服务加载 location 时被锁 → 需 `opencode service stop` 后 `rmdir`；
  · 记录：**OpenCode 自愈**——服务启动/对账时回收「目录已不存在」的记录。
  故本工具 **不碰 DB**、不备份：只需删空目录，记录交给 OpenCode 回收。

三阶段（[必须] 按顺序）：

  plan    （服务在线）盘点并算出「可处置集」—— inventory/classify 判定为
          object_type=orphan_record 且 disposal=purge 者 → 写 plan.json（含 service.json 路径）
  apply   （服务已停 + --yes）门禁＝读 `state/service.json` 的 url 做 TCP 判活（不调 opencode）
          → 只删「空」目录 → 写报告（记录由 OpenCode 回收）
  verify  （服务重启后）等记录对账稳定后复核

判据（由仓库 `skills/_shared/worktree_classify.py` 施加）：目录缺失 或 空 + 非活跃/当前会话落点。
[禁止] 删除非空目录或被会话引用的目录。[禁止] 在服务运行时执行 apply。

**关键**：`opencode api` 会**按需拉起**后台服务，因此 apply **不得**调用任何 opencode 命令
（否则会把服务唤醒、且服务恢复持有目录句柄）。

用法：
  python reclaim.py plan   --repo <andops 检出> [--idle-days 2] [--out plan.json]
  # ... opencode service stop ...（停后 [禁止] 再调任何 opencode 命令）
  python reclaim.py apply  --plan plan.json --yes [--repo <andops 检出>]
  # ... opencode service start ...
  python reclaim.py verify --repo <andops 检出> [--idle-days 2]
"""

import argparse
import datetime
import json
import os
import socket
import subprocess
import sys
import time
from urllib.parse import urlparse

PROJECT_DEFAULT = "338194"  # 仅作 --project 兜底；实际 projectID 由 inventory 按 canonical 解析


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kw)


def opencode_paths():
    """`opencode debug paths` → {key: path}（本地命令；仅 plan 阶段调用一次）。"""
    r = run(["opencode", "debug", "paths"])
    out = {}
    for line in (r.stdout or "").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            out[parts[0]] = parts[-1]
    return out


def service_alive(service_json):
    """OpenCode 服务是否在跑：读 `state/service.json` 的 url 做 TCP 连接判活。

    返回 (alive, info)。[必须] 用本方式而**非**任何 `opencode` 命令——
    `opencode api` 会把服务按需拉起（自噬）。
    """
    try:
        with open(service_json, encoding="utf-8") as f:
            info = json.load(f)
    except (OSError, ValueError):
        return False, None
    u = urlparse(info.get("url", ""))
    if u.hostname and u.port:
        try:
            with socket.create_connection((u.hostname, u.port), timeout=1.5):
                return True, info
        except OSError:
            return False, info
    return False, info


def master_worktree(repo):
    """本仓的 master worktree 目录（inventory 的 --master-dir 必须用 master，才能按 canonical 解析 projectID）。"""
    r = run(["git", "-C", repo, "worktree", "list", "--porcelain"])
    cur = None
    for line in (r.stdout or "").splitlines():
        if line.startswith("worktree "):
            cur = line[len("worktree "):].strip()
        elif line.startswith("branch ") and cur:
            if line[len("branch "):].strip() == "refs/heads/master":
                return cur
    return repo


def compute_purge(repo, idle_days):
    """经仓库 inventory/classify 算出 (projectID, purge[], keep[])。只读。"""
    md = master_worktree(repo)
    inv = run([sys.executable, os.path.join(repo, "skills/_shared/worktree_inventory.py"),
               "--project", PROJECT_DEFAULT, "--master-dir", md, "--json"])
    if inv.returncode != 0:
        raise SystemExit("inventory 失败：\n" + (inv.stderr or inv.stdout)[:800])
    cls = run([sys.executable, os.path.join(repo, "skills/_shared/worktree_classify.py"),
               "--stdin", "--idle-days", str(idle_days)], input=inv.stdout)
    if cls.returncode != 0:
        raise SystemExit("classify 失败：\n" + (cls.stderr or cls.stdout)[:800])
    inv_d = json.loads(inv.stdout)
    objs = json.loads(cls.stdout)["objects"]
    orph = [o for o in objs if o.get("object_type") == "orphan_record"]
    purge = [o["directory"] for o in orph if o.get("disposal") == "purge"]
    keep = [(o["directory"], o.get("reason", "")) for o in orph if o.get("disposal") != "purge"]
    return inv_d["projectID"], purge, keep


def cmd_plan(a):
    pid, purge, keep = compute_purge(a.repo, a.idle_days)
    paths = opencode_paths()
    plan = {"projectID": pid, "purge": purge, "keep": [k[0] for k in keep],
            "service_json": os.path.join(paths.get("state", ""), "service.json"),
            "created": datetime.datetime.now().isoformat(timespec="seconds")}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print(f"projectID : {pid}")
    print(f"purge     : {len(purge)}")
    print(f"keep      : {len(keep)}  {[os.path.basename(k[0]) for k in keep]}")
    print(f"service   : {plan['service_json']}")
    print(f"plan      : {a.out}")


def _is_sharing_violation(exc):
    """Windows 目录被占用（句柄未释放）的判定。"""
    return isinstance(exc, PermissionError) or getattr(exc, "winerror", None) in (5, 32)


def cmd_apply(a):
    """[必须] 在 OpenCode 服务**已停**、且**窗口内不调用任何 opencode 命令**时执行。

    门禁：读 `state/service.json` 的 `url` 做 TCP 连接判活（[禁止] 用 `opencode api`
    判服务——它会把服务按需拉起，自噬）。
    动作：只删「空」目录；**不改 DB**——记录由 OpenCode 在服务启动后自动回收。
    """
    if not a.yes:
        raise SystemExit("apply 是破坏性动作：显式加 --yes 确认")
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    pid, dirs = plan["projectID"], plan["purge"]
    sj = plan.get("service_json")
    if not sj:
        raise SystemExit("plan.json 缺 service_json：请重新 `plan`（新版会在服务在线时捕获）")

    alive, info = service_alive(sj)
    if alive:
        raise SystemExit(
            "OpenCode 服务仍在运行：" + str((info or {}).get("url", "")) +
            "（pid " + str((info or {}).get("pid", "?")) + "）\n"
            "→ 请 `opencode service stop`，且停止后 [禁止] 再调用任何 opencode 命令，再重跑 apply。")

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    removed, skipped, failed = [], [], []
    for d in dirs:
        native = d.replace("/", os.sep)
        if not os.path.isdir(native):
            removed.append(native)              # 目录已不在 → 记录待 OpenCode 回收
            continue
        if os.listdir(native):
            skipped.append(native)              # 非空 → 保守跳过
            continue
        try:
            os.rmdir(native)
            removed.append(native)
        except OSError as e:
            if _is_sharing_violation(e):
                failed.append(native)           # 仍被占用 → 记失败、继续（可重跑）
            else:
                raise
    print(f"dirs removed: {len(removed)} | skipped(non-empty): {len(skipped)} | failed(locked): {len(failed)}")
    if failed:
        print("  失败（服务可能未停干净 / 窗口内调了 opencode）:")
        for d in failed:
            print("   ", os.path.basename(d))

    report_dir = os.path.join(master_worktree(a.repo), "dev-notes", "governance")
    os.makedirs(report_dir, exist_ok=True)
    report = os.path.join(report_dir, f"{ts}-opencode-orphan-reclaim.md")
    with open(report, "w", encoding="utf-8") as f:
        f.write(_render_report(ts, pid, plan, removed, skipped, failed))
    print("report:", report)
    print("note   : 记录由 OpenCode 在服务启动后按「目录不存在」自动回收；改 DB 不是本工具的动作。")


def _render_report(ts, pid, plan, removed, skipped, failed):
    lines = [
        f"# OpenCode 孤儿工作树清理报告 {ts}", "",
        f"- 时间：{datetime.datetime.now().isoformat(timespec='seconds')}",
        f"- 应用：{pid}",
        "- 动作：停 OpenCode 服务 → 只删空目录 → 起服务（**记录由 OpenCode 自动回收**）",
        "- 说明：本工具**不改 DB**；OpenCode 在服务启动/对账时回收「目录已不存在」的记录。", "",
        "## 总览", "",
        f"- 计划可处置（purge）：{len(plan.get('purge', []))}",
        f"- 实删目录：{len(removed)}；跳过（非空）：{len(skipped)}；失败（被占用）：{len(failed)}",
        f"- 保留（keep，被活跃/当前会话落点引用）：{len(plan.get('keep', []))} "
        f"{[os.path.basename(k) for k in plan.get('keep', [])]}", "",
        "## 结果", "",
    ]
    lines += [f"- 已删：{os.path.basename(d)}" for d in removed]
    lines += [f"- 跳过（非空）：{os.path.basename(d)}" for d in skipped]
    lines += [f"- 失败（被占用，可重跑 apply）：{os.path.basename(d)}" for d in failed]
    lines += ["", "## 复验（服务重启后执行）", "",
              "- 运行 `python reclaim.py verify --repo <检出>`（会自动等记录对账稳定）；",
              "  期望：孤儿数下降，`GET /api/worktree` 不再含已删目录。", ""]
    return "\n".join(lines)


def cmd_verify(a):
    """服务启动后复验。OpenCode 回收缺目录记录需要一点时间 → 等数量稳定再报（避免假 done）。"""
    prev, stable = None, 0
    pid = purge = keep = None
    for _ in range(20):
        pid, purge, keep = compute_purge(a.repo, a.idle_days)
        total = len(purge) + len(keep)
        stable = stable + 1 if total == prev else 0
        prev = total
        if stable >= 2:
            break
        time.sleep(1.5)
    print(f"projectID       : {pid}")
    print(f"orphan(purge)   : {len(purge)}")
    print(f"keep            : {len(keep)}  {[os.path.basename(k[0]) for k in keep]}")


def main():
    ap = argparse.ArgumentParser(description="OpenCode 孤儿工作树记录受控补救")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--repo", default="."); p.add_argument("--idle-days", type=int, default=2); p.add_argument("--out", default="plan.json")
    a_ = sub.add_parser("apply"); a_.add_argument("--plan", default="plan.json"); a_.add_argument("--repo", default="."); a_.add_argument("--yes", action="store_true")
    v = sub.add_parser("verify"); v.add_argument("--repo", default="."); v.add_argument("--idle-days", type=int, default=2)
    a = ap.parse_args()
    {"plan": cmd_plan, "apply": cmd_apply, "verify": cmd_verify}[a.cmd](a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
