#!/usr/bin/env python3
"""ledger.py —— 工作项台账评分与登记计划（纯标准库）

评分判据：`norms/AGENTS-priority.md` §四-§六；记法：§七。本脚本只做机械计算与查重，
不做判断、不写台账（写动作由 and-workitem-ledger 的 AI 执行）。
"""

import argparse
import json
import sys
from pathlib import Path

WEIGHTS = {"impact": 30, "frequency": 25, "irreversibility": 20, "leverage": 15, "cost": 10}
FLOORS = {"impact_blocking": 65, "irreversibility_max": 60}
BANDS = {"p0_min": 68, "p1_min": 50}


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="台账评分 / 登记计划")
    sub = parser.add_subparsers(dest="command", required=True)

    p_score = sub.add_parser("score", help="按五维标签算总分与档位")
    for key in WEIGHTS:
        p_score.add_argument(f"--{key}", type=int, required=True)

    p_plan = sub.add_parser("plan", help="按证据查重生成登记计划")
    p_plan.add_argument("pending", help="待登记 JSON（数组）")
    p_plan.add_argument("ledger", help="目标台账")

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

    return 2


if __name__ == "__main__":
    sys.exit(main())
