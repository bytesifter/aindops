#!/usr/bin/env python3
"""ledger.py —— 工作项台账评分 / 登记计划 / 派发取数（纯标准库）

评分判据：`norms/AGENTS-priority.md` §四-§六；记法：§七。取数上限与保底数值取
`agents-defaults.yaml` 的 `priority` 段（缺省用内置兜底）。本脚本只做机械计算、
查重与目标校验，不做判断、不写台账（写动作由台账 skill（register / grade / close / dispatch）的 AI 执行）。
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

WEIGHTS = {"impact": 30, "frequency": 25, "irreversibility": 20, "leverage": 15, "cost": 10}
FLOORS = {"impact_blocking": 65, "irreversibility_max": 60}
BANDS = {"p0_min": 68, "p1_min": 50}
PICK_N = 3

# 开放表行解析（与 check_issue_ledger / check_demand_backlog 的 _rows 同语义：
# 竖线分列、跳过表头与分隔行）；状态闭集在台账文件头，此处只认前缀。
DISPATCHABLE_PREFIX = ("待修", "待立项")
DISPOSITION_CARRIER = "承接:"


def score(labels: dict, weights: dict | None = None, floors: dict | None = None, bands: dict | None = None) -> dict:
    """labels: {impact, frequency, irreversibility, leverage, cost} 0-5。"""
    weights = weights or WEIGHTS
    floors = floors or FLOORS
    bands = bands or BANDS
    total = sum(weights[key] * labels[key] / 5 for key in weights)
    if labels.get("impact") == 5:
        total = max(total, floors["impact_blocking"])
    if labels.get("irreversibility") == 5:
        total = max(total, floors["irreversibility_max"])
    if total >= bands["p0_min"]:
        band = "P0"
    elif total >= bands["p1_min"]:
        band = "P1"
    else:
        band = "P2"
    return {"total": int(round(total)), "band": band}


def plan_registration(pending: list[dict], ledger_text: str) -> list[dict]:
    """按证据指针查重：证据已出现在台账中 -> exists=true，调用方改更新而非新增。"""
    plan: list[dict] = []
    for item in pending:
        evidence = str(item.get("evidence") or item.get("source") or "")
        plan.append({**item, "exists": bool(evidence) and evidence in ledger_text})
    return plan


def parse_open_rows(ledger_text: str) -> list[dict]:
    """解析台账开放表为行字典（编号/状态/评分总分/去向）。

    同 check_issue_ledger / check_demand_backlog 的行语义：竖线分列、跳过表头与
    分隔行；两本台账列数不同，但倒数三列恒为 评分 / 优先级 / 状态 / 去向 之前
    还有 影响 —— 这里按「首列=编号、含总分记法的列=评分」定位，不依赖列数。
    """
    rows: list[dict] = []
    for line in ledger_text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "":
            cells = cells[1:]
        if not cells or cells[0] == "编号" or set(cells[0]) <= {"-", " "}:
            continue
        if not re.match(r"^[FD]-\d{2,}$", cells[0]):
            continue
        score_cell = next((c for c in cells if re.match(r"^\d{1,3} \[\d,\d,\d,\d,\d\]$", c)), "")
        total = int(score_cell.split(" ")[0]) if score_cell else -1
        rows.append(
            {
                "id": cells[0],
                "total": total,
                "status": cells[-2],
                "disposition": cells[-1],
            }
        )
    return rows


# 承接记录（`承接: <迭代>/<worktree>/<branch>`）：派发锁定的唯一机械锚
CARRIER_MARK = "承接:"
CARRIER_PLACEHOLDERS = {"待建迭代", "待定", "-", ""}
LEGACY_CARRIER_PREFIX = "历史"
CARRIER_IN_FLIGHT_PREFIX = ("已派发", "已立项")


def _carrier_segment(disposition: str) -> str:
    """取「去向」列里 `承接:` 之后的首段（承接后可能跟散文，按 ；/;/( 截断）。"""
    raw = disposition or ""
    index = raw.find(CARRIER_MARK)
    if index < 0:
        return ""
    raw = raw[index + len(CARRIER_MARK):].strip()
    for separator in ("；", ";", "（", " ("):
        if separator in raw:
            raw = raw.split(separator, 1)[0]
    return raw.strip()


def parse_carrier(disposition: str) -> dict:
    """解析承接记录 -> `{iteration, worktree, branch, legacy, problems}`。

    - `承接: 历史…` 是存量豁免：记 `legacy=True`，不产 problems；
    - 其余 [必须] 三段非空，迭代段不得为占位值（`待建迭代` / `待定` / `-`）。
    """
    info = {"iteration": "", "worktree": "", "branch": "", "legacy": False, "problems": []}
    raw = _carrier_segment(disposition)
    if not raw:
        info["problems"].append("缺承接记录")
        return info
    if raw.startswith(LEGACY_CARRIER_PREFIX):
        info["legacy"] = True
        return info
    parts = raw.split("/", 2)
    if len(parts) != 3:
        info["problems"].append(f"承接非三段（{raw}）")
        return info
    iteration, worktree, branch = (part.strip() for part in parts)
    info.update(iteration=iteration, worktree=worktree, branch=branch)
    if iteration in CARRIER_PLACEHOLDERS:
        info["problems"].append(f"迭代段为占位值（{iteration or '空'}）")
    if not worktree:
        info["problems"].append("worktree 段为空")
    if not branch or not branch.startswith("feature/"):
        info["problems"].append(f"branch 段非法（{branch or '空'}）")
    return info


def derive_in_flight(ledger_texts: list[str] | None, *, root: Path | None = None) -> dict:
    """从台账派生在途集：扫 `已派发` / `已立项` 行的承接记录。

    返回 `{ids, carriers, anomalies}`。`root` 给定时校验承接的 worktree 是否还在，
    不在则记 anomaly（「台账说占用、树已不在」），[禁止] 静默当在途。
    worktree 目录按**主工作树**判定（`.git` common dir 的父目录）——从 feature
    worktree 内运行时，`.agents/` 只在主工作树里。
    """
    ids: set[str] = set()
    carriers: list[dict] = []
    anomalies: list[str] = []
    master = _master_root(Path(root)) if root is not None else None
    for text in ledger_texts or []:
        for row in parse_open_rows(text):
            if not row["status"].startswith(CARRIER_IN_FLIGHT_PREFIX):
                continue
            ids.add(row["id"])
            info = parse_carrier(row["disposition"])
            carriers.append({"id": row["id"], **info})
            for problem in info["problems"]:
                anomalies.append(f"{row['id']}: {problem}")
            if master is not None and info["worktree"]:
                tree = master / ".agents" / "worktrees" / info["worktree"]
                if not tree.is_dir():
                    anomalies.append(f"{row['id']}: 承接的 worktree 不存在（{info['worktree']}）")
    return {"ids": ids, "carriers": carriers, "anomalies": anomalies}


def plan_dispatch(
    rows: list[dict],
    *,
    in_flight: set[str] | None = None,
    priority: dict | None = None,
    pick_n: int | None = None,
) -> dict:
    """派发取数：开放集排序 + 逐条弃选理由（机械，判据归调用方确认）。

    rows: parse_open_rows 输出；in_flight: 已被在途迭代承接的编号集；
    priority: {"p0_min", "p1_min"}；pick_n: 推荐批次数（**仅提示，不做截断**）。

    候选 = 全部可派发行按总分降序（全量出表，批次条数由人挑）；
    rejected 只收两类：暂缓未触发复议点 / 在途。
    """
    priority = priority or BANDS
    pick_n = pick_n or PICK_N
    in_flight = in_flight or set()
    rejected: list[dict] = []
    dispatchable = [
        r for r in rows if r["status"].startswith(DISPATCHABLE_PREFIX) and r["id"] not in in_flight
    ]
    dispatchable.sort(key=lambda r: r["total"], reverse=True)
    candidates = [{**row, "reason": ""} for row in dispatchable]
    for row in rows:
        if row["id"] in in_flight:
            rejected.append({**row, "reason": "在途（已被迭代承接，台账待更新）"})
        elif row["status"] == "暂缓":
            rejected.append({**row, "reason": "暂缓未触发复议点"})
    return {"candidates": candidates, "rejected": rejected, "recommended_batch": pick_n}


def _git(root: Path, args: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8"
        )
    except OSError:
        return None
    return proc.stdout if proc.returncode == 0 else None


def _master_root(root: Path) -> Path:
    """把任意 worktree 的根解析到主工作树（`.git` common dir 的父目录）。"""
    common = _git(root, ["rev-parse", "--git-common-dir"])
    if not common or not common.strip():
        return Path(root)
    path = Path(common.strip())
    if not path.is_absolute():
        path = (Path(root) / path).resolve()
    return path.parent if path.name == ".git" else path


def verify_dispatch_targets(
    root: Path,
    feat_dir: str,
    *,
    items: list[str] | None = None,
    require_worktree: bool = False,
    ledger_texts: list[str] | None = None,
) -> dict:
    """dispatch 机械校验（批次口径）：master 自检 + 三名一致 + 条目命中 + 树态。

    三名一致 = worktree 目录名 = `feat_dir`、分支 = `feature/<feat_dir>`（幂等键，
    判据 AGENTS-openspec.md §六）。`items` 给定时逐条断言 kebab 编号且能在给定
    台账文本中命中。返回 `{"ok", "findings", "worktree", "branch", "items"}`。
    """
    findings: list[str] = []
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", feat_dir or ""):
        findings.append(f"feat_dir 非法（须 kebab-case）：{feat_dir}")
    branch = f"feature/{feat_dir}" if not findings else ""
    worktree = root / ".agents" / "worktrees" / feat_dir
    current = _git(root, ["branch", "--show-current"])
    if current is None:
        findings.append("git 不可用或不在仓库内")
    elif current.strip() != "master":
        findings.append(f"dispatch 只能在 master worktree 执行（当前分支：{current.strip()}）")
    checked_items = list(items or [])
    if checked_items and not ledger_texts:
        findings.append("给了 items 但未给台账文本，无法断言条目命中")
    for item in checked_items:
        if not re.match(r"^[FD]-\d{2,}$", item):
            findings.append(f"条目编号非法：{item}")
            continue
        if ledger_texts and not any(item in text for text in ledger_texts):
            findings.append(f"条目在台账中无命中：{item}")
    if require_worktree:
        if not worktree.is_dir():
            findings.append(f"worktree 不存在：{worktree}")
        listed = (_git(root, ["worktree", "list", "--porcelain"]) or "").replace("\\", "/")
        if worktree.as_posix() not in listed:
            findings.append(f"worktree 未注册：{worktree}")
        # git 原生输出形如 `branch refs/heads/feature/<x>`，必须按全 ref 匹配
        if branch and f"branch refs/heads/{branch}" not in listed:
            findings.append(f"分支未绑定该 worktree：{branch}")
    return {
        "ok": not findings,
        "findings": findings,
        "worktree": str(worktree),
        "branch": branch,
        "items": checked_items,
    }


def precommit(root: Path) -> dict:
    """落库前置校验：封装两个 checker，返回 ok / findings（红树 [禁止] 入库）。

    checker 以仓库根相对路径调用（checkers 自带缺省寻址 dev-notes/<台账>）。
    """
    tests = root / "skills" / "_shared" / "tests"
    findings: list[str] = []
    for name in ("check_issue_ledger.py", "check_demand_backlog.py"):
        proc = subprocess.run(
            [sys.executable, str(tests / name), str(root)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(root),
        )
        lines = [l for l in (proc.stdout or "").splitlines() if l.startswith("[")]
        if proc.returncode != 0:
            findings.extend(lines or [f"{name} rc={proc.returncode}"])
    return {"ok": not findings, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="台账评分 / 登记计划")
    sub = parser.add_subparsers(dest="command", required=True)

    p_score = sub.add_parser("score", help="按五维标签算总分与档位")
    for key in WEIGHTS:
        p_score.add_argument(f"--{key}", type=int, required=True)

    p_plan = sub.add_parser("plan", help="按证据查重生成登记计划")
    p_plan.add_argument("pending", help="待登记 JSON（数组）")
    p_plan.add_argument("ledger", help="目标台账")

    p_dp = sub.add_parser("dispatch-plan", help="派发取数：开放集排序 + 弃选理由")
    p_dp.add_argument("ledger", nargs="?", default=None, help="目标台账（单本，向后兼容）")
    p_dp.add_argument(
        "--ledger",
        dest="ledger_extra",
        action="append",
        default=None,
        help="目标台账（可重复；两本台账同跑时用）",
    )
    p_dp.add_argument("--in-flight", default="", help="在途编号清单（逗号分隔或 JSON 数组文件路径；缺省从台账派生）")
    p_dp.add_argument("--root", default=".", help="仓库根（校验承接的 worktree 是否存在）")
    p_dp.add_argument("--pick-n", type=int, default=PICK_N)
    p_dp.add_argument("--p0-min", type=int, default=BANDS["p0_min"])
    p_dp.add_argument("--p1-min", type=int, default=BANDS["p1_min"])

    p_dv = sub.add_parser("dispatch-verify", help="dispatch 机械校验（master / 三名一致 / 条目 / 树）")
    p_dv.add_argument("--feat-dir", dest="feat_dir", default=None, help="批次主题名（worktree / 分支由它派生）")
    p_dv.add_argument("--change", default=None, help="旧名（等价 --feat-dir，向后兼容一轮）")
    p_dv.add_argument("--item", dest="items", action="append", default=None, help="批次内台账编号（可重复）")
    p_dv.add_argument("--ledger", dest="ledger_extra", action="append", default=None, help="台账路径（可重复，用于条目命中断言）")
    p_dv.add_argument("--root", default=".", help="仓库根（master worktree）")
    p_dv.add_argument("--require-worktree", action="store_true", help="终态校验：树已建且已注册")

    p_pc = sub.add_parser("precommit", help="落库前置校验：封装两个台账 checker（红树禁止入库）")
    p_pc.add_argument("--root", default=".", help="仓库根")

    args = parser.parse_args(argv)

    if args.command == "score":
        labels = {key: getattr(args, key) for key in WEIGHTS}
        if any(value < 0 or value > 5 for value in labels.values()):
            print("[ledger] 标签必须在 0-5", file=sys.stderr)
            return 2
        print(json.dumps(score(labels), ensure_ascii=False))
        return 0

    if args.command == "plan":
        try:
            pending = json.loads(Path(args.pending).read_text(encoding="utf-8"))
            ledger_text = Path(args.ledger).read_text(encoding="utf-8")
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 读取失败：{error}", file=sys.stderr)
            return 2
        if not isinstance(pending, list):
            print("[ledger] pending 必须是数组", file=sys.stderr)
            return 2
        print(json.dumps(plan_registration(pending, ledger_text), ensure_ascii=False, indent=2))
        return 0

    if args.command == "dispatch-plan":
        paths = []
        if args.ledger:
            paths.append(args.ledger)
        paths.extend(args.ledger_extra or [])
        if not paths:
            print("[ledger] 未给台账（位置参数或 --ledger）", file=sys.stderr)
            return 2
        texts = []
        for path in paths:
            try:
                texts.append(Path(path).read_text(encoding="utf-8"))
            except OSError as error:
                print(f"[ledger] 读取失败：{path}：{error}", file=sys.stderr)
                return 2
        anomalies: list[str] = []
        try:
            if args.in_flight and Path(args.in_flight).is_file():
                in_flight = set(json.loads(Path(args.in_flight).read_text(encoding="utf-8")))
                in_flight_source = "param"
            elif args.in_flight:
                in_flight = {x.strip() for x in args.in_flight.split(",") if x.strip()}
                in_flight_source = "param"
            else:
                derived = derive_in_flight(texts, root=Path(args.root))
                in_flight = derived["ids"]
                anomalies = derived["anomalies"]
                in_flight_source = "ledger"
        except (OSError, json.JSONDecodeError) as error:
            print(f"[ledger] 读取失败：{error}", file=sys.stderr)
            return 2
        rows: list[dict] = []
        for text in texts:
            rows.extend(parse_open_rows(text))
        result = plan_dispatch(
            rows,
            in_flight=in_flight,
            priority={"p0_min": args.p0_min, "p1_min": args.p1_min},
            pick_n=args.pick_n,
        )
        result.update(
            in_flight=sorted(in_flight),
            in_flight_source=in_flight_source,
            anomalies=anomalies,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "dispatch-verify":
        target = args.feat_dir or args.change
        if not target:
            print("[ledger] 须给 --feat-dir（或旧名 --change）", file=sys.stderr)
            return 2
        ledger_texts = []
        for path in args.ledger_extra or []:
            try:
                ledger_texts.append(Path(path).read_text(encoding="utf-8"))
            except OSError as error:
                print(f"[ledger] 读取失败：{path}：{error}", file=sys.stderr)
                return 2
        result = verify_dispatch_targets(
            Path(args.root),
            target,
            items=args.items,
            require_worktree=args.require_worktree,
            ledger_texts=ledger_texts or None,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    if args.command == "precommit":
        result = precommit(Path(args.root))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
