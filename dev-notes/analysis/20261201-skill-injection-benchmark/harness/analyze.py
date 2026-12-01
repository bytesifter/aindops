#!/usr/bin/env python3
"""把 session 日志解析成确定性指标与观测账单（data/runs.csv + runs_summary.csv）。"""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402


def load_meta(run_dir):
    return json.loads((Path(run_dir) / "meta.json").read_text(encoding="utf-8"))


def parse_session(rows, threshold):
    turn = 0
    calls, injections, tools = [], [], []
    for idx, row in enumerate(rows):
        kind = row.get("type")
        data = row.get("data") or {}
        if kind == "turn/start":
            turn += 1
        elif kind == "user/message":
            source = data.get("source") or {}
            if source.get("kind") == "skill-invocation":
                text = "".join(
                    block.get("text", "") for block in (data.get("content") or []) if isinstance(block, dict)
                )
                injections.append(
                    {
                        "turn": turn,
                        "name": source.get("name"),
                        "bytes": len(text.encode("utf-8")),
                        "idx": idx,
                    }
                )
        elif kind == "assistant/message":
            usage = data.get("usage") or {}
            calls.append(
                {
                    "turn": turn,
                    "idx": idx,
                    "input": int(usage.get("inputTokens") or 0),
                    "cache": int(usage.get("cacheReadTokens") or 0),
                    "output": int(usage.get("outputTokens") or 0),
                }
            )
        elif kind == "tool/call":
            tools.append({"turn": turn, "arguments": str(data.get("arguments") or ""), "idx": idx})
    return calls, injections, tools


def analyze_run(run_dir, prompts, threshold):
    meta = load_meta(run_dir)
    rows = driver.session_rows(meta["session_log"]) if meta.get("session_log") else []
    calls, injections, tools = parse_session(rows, threshold)
    stages = {turn["turn"]: turn["stage"] for turn in prompts["turns"]}

    per_turn = {
        turn: {
            "calls": 0,
            "input": 0,
            "cache_read": 0,
            "output": 0,
            "entry_checks": 0,
            "breaks": 0,
            "break_max_input": 0,
            "actual_skill": "",
            "explore_bytes": 0,
        }
        for turn in range(1, 16)
    }
    for call in calls:
        turn = min(max(call["turn"], 1), 15)
        bucket = per_turn[turn]
        bucket["calls"] += 1
        bucket["input"] += call["input"]
        bucket["cache_read"] += call["cache"]
        bucket["output"] += call["output"]
        if call["input"] >= threshold:
            bucket["breaks"] += 1
            bucket["break_max_input"] = max(bucket["break_max_input"], call["input"])
    for tool in tools:
        if any(pattern in tool["arguments"] for pattern in driver.ENTRY_PATTERNS):
            per_turn[min(max(tool["turn"], 1), 15)]["entry_checks"] += 1
    for inj in injections:
        if 1 <= inj["turn"] <= 15:
            bucket = per_turn[inj["turn"]]
            bucket["actual_skill"] = inj["name"] if not bucket["actual_skill"] else bucket["actual_skill"] + "+" + inj["name"]
            if inj["name"] == "openspec-explore":
                bucket["explore_bytes"] += inj["bytes"]

    meta_turns = {item["turn"]: item for item in meta.get("turns", [])}
    rows_out = []
    explore_copies = 0
    for turn in range(1, 16):
        if turn in meta_turns and meta_turns[turn]["stage"] == "explore":
            pass
        if turn in stages and stages[turn] == "explore":
            explore_copies += 1 if any(i["turn"] == turn and i["name"] == "openspec-explore" for i in injections) else 0
        bucket = per_turn[turn]
        meta_turn = meta_turns.get(turn, {})
        rows_out.append(
            {
                "run_id": meta["run_id"],
                "arm": meta["arm"],
                "rep": meta["rep"],
                "turn": turn,
                "stage": stages.get(turn, ""),
                "expected_injection": meta_turn.get("expected_injection") or "",
                "actual_skill": bucket["actual_skill"],
                "calls": bucket["calls"],
                "input": bucket["input"],
                "cache_read": bucket["cache_read"],
                "output": bucket["output"],
                "entry_checks": bucket["entry_checks"],
                "explore_copies": explore_copies,
                "explore_bytes": bucket["explore_bytes"],
                "break": 1 if bucket["breaks"] else 0,
                "breaks": bucket["breaks"],
                "break_max_input": bucket["break_max_input"],
                "dirty": 1 if meta_turn.get("dirty_status") else 0,
                "timed_out": 1 if meta_turn.get("timed_out") else 0,
                "rc": meta_turn.get("rc", ""),
                "duration_s": meta_turn.get("duration_s", ""),
            }
        )

    calls_after = {}
    for inj in injections:
        calls_after[inj["idx"]] = sum(1 for call in calls if call["idx"] > inj["idx"])
    explore = [inj for inj in injections if inj["name"] == "openspec-explore"]
    all_skill = injections
    explore_write = sum(inj["bytes"] for inj in explore) / driver.BYTES_PER_TOKEN
    explore_read = sum(inj["bytes"] * calls_after[inj["idx"]] for inj in explore) / driver.BYTES_PER_TOKEN
    all_write = sum(inj["bytes"] for inj in all_skill) / driver.BYTES_PER_TOKEN
    all_read = sum(inj["bytes"] * calls_after[inj["idx"]] for inj in all_skill) / driver.BYTES_PER_TOKEN
    total_input = sum(call["input"] for call in calls)
    total_cache = sum(call["cache"] for call in calls)
    total_output = sum(call["output"] for call in calls)
    endpoint = meta.get("endpoint") or {}
    validate = endpoint.get("validate") or {}
    tasks = endpoint.get("tasks") or {}
    pytest = endpoint.get("pytest") or {}
    git_info = endpoint.get("git") or {}

    summary = {
        "run_id": meta["run_id"],
        "arm": meta["arm"],
        "rep": meta["rep"],
        "turns": len(meta.get("turns", [])),
        "calls": len(calls),
        "input": total_input,
        "cache_read": total_cache,
        "output": total_output,
        "explore_copies": len(explore),
        "explore_write_tokens": round(explore_write, 1),
        "explore_read_tokens": round(explore_read, 1),
        "all_skill_write_tokens": round(all_write, 1),
        "all_skill_read_tokens": round(all_read, 1),
        "breaks": sum(1 for call in calls if call["input"] >= threshold),
        "break_max_input": max((call["input"] for call in calls), default=0),
        "entry_checks": sum(
            1 for tool in tools if any(pattern in tool["arguments"] for pattern in driver.ENTRY_PATTERNS)
        ),
        "session_id": meta.get("session_id") or "",
        "session_sha256": meta.get("session_sha256") or "",
        "duration_s": meta.get("duration_s", ""),
        "aborted": meta.get("aborted") or "",
        "validate_rc": validate.get("rc", ""),
        "tasks_checked": tasks.get("checked", ""),
        "tasks_unchecked": tasks.get("unchecked", ""),
        "pytest_rc": pytest.get("rc", ""),
        "out_of_scope": ",".join(git_info.get("out_of_scope") or []),
    }
    return rows_out, summary


def write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def main(argv=None):
    parser = argparse.ArgumentParser(description="解析基准 session 日志")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--data-dir", default=str(driver.DATA_DIR))
    parser.add_argument("--prompts", default=str(driver.PROMPTS_PATH))
    parser.add_argument("--break-threshold", type=int, default=driver.BREAK_THRESHOLD)
    parser.add_argument("--include-pilot", action="store_true")
    args = parser.parse_args(argv)

    prompts = driver.load_prompts(args.prompts)
    runs_root = Path(args.bench_root) / "runs"
    run_dirs = sorted(runs_root.glob("*")) if runs_root.is_dir() else []
    turn_rows, summaries = [], []
    for run_dir in run_dirs:
        if not (run_dir / "meta.json").is_file():
            continue
        meta = load_meta(run_dir)
        if not args.include_pilot and str(meta.get("run_id", "")).upper().startswith("P"):
            continue
        rows, summary = analyze_run(run_dir, prompts, args.break_threshold)
        turn_rows.extend(rows)
        summaries.append(summary)

    data_dir = Path(args.data_dir)
    write_csv(
        data_dir / "runs.csv",
        turn_rows,
        [
            "run_id", "arm", "rep", "turn", "stage", "expected_injection", "actual_skill",
            "calls", "input", "cache_read", "output", "entry_checks", "explore_copies",
            "explore_bytes", "break", "breaks", "break_max_input", "dirty", "timed_out",
            "rc", "duration_s",
        ],
    )
    write_csv(
        data_dir / "runs_summary.csv",
        summaries,
        [
            "run_id", "arm", "rep", "turns", "calls", "input", "cache_read", "output",
            "explore_copies", "explore_write_tokens", "explore_read_tokens",
            "all_skill_write_tokens", "all_skill_read_tokens", "breaks", "break_max_input",
            "entry_checks", "session_id", "session_sha256", "duration_s", "aborted",
            "validate_rc", "tasks_checked", "tasks_unchecked", "pytest_rc", "out_of_scope",
        ],
    )
    print(f"runs={len(summaries)} turn_rows={len(turn_rows)}")
    print(f"runs.csv={data_dir / 'runs.csv'}")
    print(f"runs_summary.csv={data_dir / 'runs_summary.csv'}")
    # 自检：主矩阵应为 6 run × 15 轮；A 臂 explore 副本 12、B 臂 1
    if summaries:
        by_arm = {}
        for summary in summaries:
            by_arm.setdefault(summary["arm"], set()).add(summary["explore_copies"])
        print(f"explore_copies by arm={by_arm}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
