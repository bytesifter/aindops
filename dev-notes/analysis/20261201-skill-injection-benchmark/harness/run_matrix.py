#!/usr/bin/env python3
"""按预注册顺序跑主矩阵：A-01、B-01、B-02、A-02、A-03、B-03。

已存在 meta.json 的 run 默认跳过，便于中断后续跑；单 run 失败不阻塞后续。
`--include` 可按 base run id 过滤子集（最小复跑用，如 A-01,B-01）。
"""

import argparse
import ctypes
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


ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


def keep_awake():
    """Windows：矩阵运行期间阻止系统休眠（夜间休眠会让 provider 请求超时）。"""
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
    except Exception:  # noqa: BLE001 - 非 Windows / 无权限时静默
        pass


def allow_sleep():
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
    except Exception:  # noqa: BLE001
        pass


def main(argv=None):
    parser = argparse.ArgumentParser(description="按预注册顺序跑主矩阵")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--patch", default=None)
    parser.add_argument("--turn-timeout", type=int, default=driver.DEFAULT_TURN_TIMEOUT)
    parser.add_argument("--start-at", type=int, default=0, help="从第几个 run 开始（0-based）")
    parser.add_argument("--run-id-suffix", default="", help="复跑时追加到 run id 的后缀，如 b")
    parser.add_argument("--data-dir", default=None, help="manifest 输出目录（复跑时与主矩阵隔离）")
    parser.add_argument(
        "--include",
        default="",
        help="按 base run id 过滤，逗号分隔，如 A-01,B-01（最小复跑只跑子集时用）",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    order = ORDER
    if args.include:
        wanted = {token.strip() for token in args.include.split(",") if token.strip()}
        known = {base_id for _, _, base_id in ORDER}
        unknown = sorted(wanted - known)
        if unknown:
            parser.error(f"--include 含未知 run id: {unknown}（可选 {sorted(known)}）")
        order = [item for item in ORDER if item[2] in wanted]

    bench_root = Path(args.bench_root)
    if args.dry_run:
        for index, (arm, rep, base_id) in enumerate(order, 1):
            run_id = base_id + args.run_id_suffix
            exists = (bench_root / "runs" / run_id / "meta.json").is_file()
            suffix = "（已完成，将跳过）" if exists else ""
            print(f"[{index}/{len(order)}] {run_id} arm={arm} rep={rep} {suffix}")
        return 0
    failures = []
    keep_awake()
    try:
        for index, (arm, rep, base_id) in enumerate(order[args.start_at:], start=args.start_at + 1):
            run_id = base_id + args.run_id_suffix
            meta_path = bench_root / "runs" / run_id / "meta.json"
            if meta_path.is_file():
                print(f"[{index}/{len(order)}] {run_id} 已有 meta，跳过")
                continue
            argv_run = [
                "--arm", arm,
                "--rep", str(rep),
                "--run-id", run_id,
                "--bench-root", str(bench_root),
                "--turn-timeout", str(args.turn_timeout),
            ]
            if args.data_dir:
                argv_run.extend(["--data-dir", str(args.data_dir)])
            if args.patch:
                argv_run.extend(["--patch", args.patch])
            print(f"[{index}/{len(order)}] {run_id} 开始（arm={arm} rep={rep}）", flush=True)
            try:
                rc = driver.main(argv_run)
            except SystemExit as exc:
                rc = int(exc.code or 0)
            except Exception as exc:  # noqa: BLE001
                print(f"[{index}/{len(order)}] {run_id} 异常：{exc}", flush=True)
                rc = 1
            status = "OK" if rc == 0 else "FAILED"
            print(f"[{index}/{len(order)}] {run_id} {status}", flush=True)
            if rc != 0:
                failures.append(run_id)
    finally:
        allow_sleep()

    completed = [
        base_id + args.run_id_suffix
        for _, _, base_id in order
        if (bench_root / "runs" / (base_id + args.run_id_suffix) / "meta.json").is_file()
    ]
    print(json.dumps({"completed": completed, "failures": failures}, ensure_ascii=False))
    return 0 if len(completed) == len(order) and not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
