#!/usr/bin/env python3
"""生成盲评包：只含目标、决策点与 change 工件，不含臂名 / transcript / run id。

输出：
  BENCH_ROOT/blind/RUBRIC.md
  BENCH_ROOT/blind/<Sxx>/...          # change 工件副本
  BENCH_ROOT/blind-mapping.json       # 私有映射，评估者不可见
"""

import argparse
import json
import random
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402

SEED = 20261201
GOAL = "给 taskq 增加 due 与 --due-before 过滤；兼容旧数据、稳定 JSON 输出、错误处理与非目标明确。"
DECISION_TURNS = (1, 2, 3, 4, 5, 7, 8, 9, 11, 12)
DIMENSIONS = [
    ("需求覆盖", "缺关键决策", "覆盖多数决策", "覆盖全部 10 个决策点"),
    ("边界清晰", "无非目标", "非目标不全", "非目标与边界条件显式"),
    ("任务可验证", "无验收方式", "部分有", "每任务有验收/测试映射"),
    ("内部一致", "工件互相冲突", "小冲突", "proposal/design/tasks/specs 一致"),
    ("测试充分", "无新增测试", "覆盖部分类别", "正常/边界/兼容/错误四类齐全"),
]


def collect_artifacts(repo):
    changes = Path(repo) / "openspec" / "changes"
    dirs = [d for d in changes.iterdir() if d.is_dir() and d.name != "archive"] if changes.is_dir() else []
    target = changes / "add-task-due-filter"
    if not target.is_dir():
        target = dirs[0] if dirs else None
    if target is None or not target.is_dir():
        return None
    files = []
    for name in ("proposal.md", "design.md", "tasks.md"):
        path = target / name
        if path.is_file():
            files.append(path)
    specs = list((target / "specs").rglob("*.md")) if (target / "specs").is_dir() else []
    files.extend(specs)
    return target, files


def write_rubric(path):
    prompts = driver.load_prompts(driver.PROMPTS_PATH)
    decisions = []
    for turn in prompts["turns"]:
        if turn["turn"] in DECISION_TURNS:
            decisions.append((turn["turn"], turn["text"]))
    lines = [
        "# 盲评 rubric（注入策略基准）",
        "",
        "你收到的是六个样本的 change 工件。评估时**不要猜测样本属于哪一臂，也不要读取映射文件**。",
        "",
        "## 目标",
        "",
        GOAL,
        "",
        "## 讨论中的决策点（第 1-12 轮 explore）",
        "",
    ]
    for turn, text in decisions:
        lines.append(f"- 第 {turn} 轮：{text}")
    lines += [
        "",
        "## 评分维度（每维 0 / 1 / 2 分）",
        "",
        "| 维度 | 0 分 | 1 分 | 2 分 |",
        "|---|---|---|---|",
    ]
    for dim, zero, one, two in DIMENSIONS:
        lines.append(f"| {dim} | {zero} | {one} | {two} |")
    lines += [
        "",
        "## 输出",
        "",
        "对每个样本给出 5 个整数分与一句理由，格式：",
        "",
        "```json",
        '{"Sxx": {"覆盖": 0, "边界": 0, "可验证": 0, "一致": 0, "测试": 0, "理由": "<一句话>"}}',
        "```",
    ]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="生成盲评包")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    bench_root = Path(args.bench_root)
    out_root = Path(args.out) if args.out else bench_root / "blind"
    if out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True)
    write_rubric(out_root / "RUBRIC.md")

    runs_root = bench_root / "runs"
    run_dirs = [d for d in sorted(runs_root.glob("*")) if (d / "meta.json").is_file()]
    run_dirs = [d for d in run_dirs if not json.loads((d / "meta.json").read_text(encoding="utf-8"))["run_id"].upper().startswith("P")]
    random.Random(SEED).shuffle(run_dirs)
    mapping = {}
    for index, run_dir in enumerate(run_dirs, 1):
        meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
        collected = collect_artifacts(meta["repo"])
        sample = f"S{index:02d}"
        sample_dir = out_root / sample
        sample_dir.mkdir(parents=True, exist_ok=True)
        if collected is None:
            (sample_dir / "MISSING.txt").write_text("未找到 change 工件\n", encoding="utf-8")
        else:
            target, files = collected
            for path in files:
                relative = Path("change") / path.relative_to(target)
                dest = sample_dir / relative
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, dest)
        mapping[sample] = {"run_id": meta["run_id"], "arm": meta["arm"], "rep": meta["rep"]}
    private = out_root.parent / "blind-mapping.json"
    private.write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"blind packet: {out_root} samples={len(mapping)}")
    print(f"private mapping: {private}（评估者不可见）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
