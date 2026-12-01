#!/usr/bin/env python3
"""按预注册顺序跑主矩阵：A-01、B-01、B-02、A-02、A-03、B-03。

已存在 meta.json 的 run 默认跳过，便于中断后续跑；单 run 失败不阻塞后续。
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402

ORDER = [
    ("A", 1, "A-01"),
    ("B", 1, "B-01"),
    ("B", 2, "B-02"),
    ("A", 2, "A-02"),
    ("A", 3, "A-03"),
    ("B", 3, "B-03"),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description="按预注册顺序跑主矩阵")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--patch", default=None)
    parser.add_argument("--turn-timeout", type=int, default=driver.DEFAULT_TURN_TIMEOUT)
    parser.add_argument("--start-at", type=int, default=0, help="从第几个 run 开始（0-based）")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    bench_root = Path(args.bench_root)
    if args.dry_run:
        for index, (arm, rep, run_id) in enumerate(ORDER, 1):
            exists = (bench_root / "runs" / run_id / "meta.json").is_file()
            suffix = "（已完成，将跳过）" if exists else ""
            print(f"[{index}/{len(ORDER)}] {run_id} arm={arm} rep={rep} {suffix}")
        return 0
    failures = []
    for index, (arm, rep, run_id) in enumerate(ORDER[args.start_at:], start=args.start_at + 1):
        meta_path = bench_root / "runs" / run_id / "meta.json"
        if meta_path.is_file():
            print(f"[{index}/{len(ORDER)}] {run_id} 已有 meta，跳过")
            continue
        argv_run = [
            "--arm", arm,
            "--rep", str(rep),
            "--run-id", run_id,
            "--bench-root", str(bench_root),
            "--turn-timeout", str(args.turn_timeout),
        ]
        if args.patch:
            argv_run.extend(["--patch", args.patch])
        print(f"[{index}/{len(ORDER)}] {run_id} 开始（arm={arm} rep={rep}）", flush=True)
        try:
            rc = driver.main(argv_run)
        except SystemExit as exc:
            rc = int(exc.code or 0)
        except Exception as exc:  # noqa: BLE001
            print(f"[{index}/{len(ORDER)}] {run_id} 异常：{exc}", flush=True)
            rc = 1
        status = "OK" if rc == 0 else "FAILED"
        print(f"[{index}/{len(ORDER)}] {run_id} {status}", flush=True)
        if rc != 0:
            failures.append(run_id)

    completed = [run_id for _, _, run_id in ORDER if (bench_root / "runs" / run_id / "meta.json").is_file()]
    print(json.dumps({"completed": completed, "failures": failures}, ensure_ascii=False))
    return 0 if len(completed) == len(ORDER) and not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
