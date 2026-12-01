#!/usr/bin/env python3
"""L1 重放：在真实调用骨架上扫描副本数（0-19）× 断裂次数（0-8）。

公式：
  write = n * S
  read  = Σ_call copies_present(call) * S
  full  = write + Σ_break copies_present(break_call) * S
"""

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402


def copy_turns(n):
    """n 份副本在第 1-12 轮 explore 中的注入位置（n=1 落在第 1 轮）。"""
    if n <= 0:
        return []
    if n <= 12:
        return list(range(1, n + 1))
    return [min(12, 1 + (index * 11) // (n - 1)) for index in range(n)]


def break_positions(calls, k):
    if k <= 0 or not calls:
        return []
    size = len(calls)
    indexes = sorted({min(size - 1, max(0, int((j + 1) * size / (k + 1)))) for j in range(k)})
    return [calls[index] for index in indexes]


def run_replay(run_dir, copies_max, breaks_max, default_skill_tokens):
    meta = json.loads((Path(run_dir) / "meta.json").read_text(encoding="utf-8"))
    rows = driver.session_rows(meta["session_log"]) if meta.get("session_log") else []
    turn = 0
    calls = []
    for row in rows:
        kind = row.get("type")
        data = row.get("data") or {}
        if kind == "turn/start":
            turn += 1
        elif kind == "assistant/message":
            usage = data.get("usage") or {}
            calls.append({"turn": turn, "input": int(usage.get("inputTokens") or 0)})
    explore_bytes = [
        len(
            "".join(
                block.get("text", "") for block in (row["data"].get("content") or []) if isinstance(block, dict)
            ).encode("utf-8")
        )
        for row in rows
        if row.get("type") == "user/message"
        and ((row.get("data") or {}).get("source") or {}).get("kind") == "skill-invocation"
        and ((row.get("data") or {}).get("source") or {}).get("name") == "openspec-explore"
    ]
    skill_tokens = (sum(explore_bytes) / len(explore_bytes) / driver.BYTES_PER_TOKEN) if explore_bytes else default_skill_tokens
    records = []
    for n in range(0, copies_max + 1):
        positions = copy_turns(n)
        seen = [sum(1 for position in positions if position <= call["turn"]) for call in calls]
        write = n * skill_tokens
        read = sum(seen) * skill_tokens
        for k in range(0, breaks_max + 1):
            breaks = break_positions(calls, k)
            full = write + sum(seen[calls.index(call)] for call in breaks) * skill_tokens
            records.append(
                {
                    "run_id": meta["run_id"],
                    "arm": meta["arm"],
                    "copies": n,
                    "breaks": k,
                    "calls": len(calls),
                    "skill_tokens": round(skill_tokens, 1),
                    "write_tokens": round(write, 1),
                    "read_tokens": round(read, 1),
                    "full_price_tokens": round(full, 1),
                }
            )
    return records, len(calls), skill_tokens


def main(argv=None):
    parser = argparse.ArgumentParser(description="L1 重放参数扫描")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--data-dir", default=str(driver.DATA_DIR))
    parser.add_argument("--copies-max", type=int, default=19)
    parser.add_argument("--breaks-max", type=int, default=8)
    parser.add_argument("--default-skill-tokens", type=float, default=7232.0)
    parser.add_argument("--check", action="store_true", help="只做 n=0/n=1 公式自检")
    args = parser.parse_args(argv)

    runs_root = Path(args.bench_root) / "runs"
    run_dirs = sorted(runs_root.glob("*")) if runs_root.is_dir() else []
    all_records = []
    checked = []
    for run_dir in run_dirs:
        if not (run_dir / "meta.json").is_file():
            continue
        records, call_count, skill_tokens = run_replay(
            run_dir, args.copies_max, args.breaks_max, args.default_skill_tokens
        )
        all_records.extend(records)
        checked.append((run_dir.name, call_count, skill_tokens))

    if args.check:
        for run_id, call_count, skill_tokens in checked:
            n1_zero = next(
                record for record in all_records
                if record["run_id"] == run_id and record["copies"] == 1 and record["breaks"] == 0
            )
            n0 = next(
                record for record in all_records
                if record["run_id"] == run_id and record["copies"] == 0
            )
            assert n0["write_tokens"] == 0 and n0["read_tokens"] == 0 and n0["full_price_tokens"] == 0
            assert abs(n1_zero["write_tokens"] - skill_tokens) < 0.2
            assert abs(n1_zero["read_tokens"] - skill_tokens * call_count) < 0.2 * call_count
            assert abs(n1_zero["full_price_tokens"] - skill_tokens) < 0.2
        print(f"replay check PASS: {len(checked)} runs, n=0/n=1 公式一致")
        return 0

    data_dir = Path(args.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / "replay.csv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "run_id", "arm", "copies", "breaks", "calls", "skill_tokens",
                "write_tokens", "read_tokens", "full_price_tokens",
            ],
        )
        writer.writeheader()
        for record in all_records:
            writer.writerow(record)
    print(f"replay rows={len(all_records)} -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
