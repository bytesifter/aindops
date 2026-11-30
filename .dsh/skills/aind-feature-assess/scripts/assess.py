#!/usr/bin/env python3
"""assess.py —— 准入准出评估器（机械 findings + 建议处置，纯标准库）

只读：调用 `../_shared/worktree_merge_check.py` 取机械事实，合并可选语义 findings，
输出 `findings + recommended_disposition`；[禁止] 输出 `allowed` / 执行 gate。

用法：
    python assess.py --dir <dir> [--ref HEAD] [--branch <ref>] [--iteration <名>]
                     [--profile delivery] [--semantic <findings.json>]

退出码：0 输出成功；2 输入 / 引擎失败。
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

SHARED = Path(__file__).resolve().parents[2] / "_shared"
ENGINE = SHARED / "worktree_merge_check.py"


def run_engine(dirpath: str, ref: str, branch: str | None, iteration: str | None, profile: str) -> dict:
    args = [sys.executable, str(ENGINE), "--dir", dirpath, "--ref", ref, "--profile", profile]
    if branch:
        args += ["--branch", branch]
    if iteration:
        args += ["--iteration", iteration]
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"worktree_merge_check 失败：{result.stderr.strip()}")
    return json.loads(result.stdout)


def findings_from_engine(result: dict) -> list[dict]:
    findings: list[dict] = []

    def add(gate: str, status: str, reason: str, source: str = "worktree_merge_check.py") -> None:
        findings.append({"gate": gate, "status": status, "source": source, "reason": reason})

    if not result.get("allowed", False):
        reasons = result.get("reasons") or []
        add("overall", "fail", "；".join(str(r) for r in reasons) or "引擎 allowed=false")

    docs = result.get("docs_triad") or {}
    for key, value in docs.items():
        if value not in ("ok", "exempt"):
            add(f"docs_triad.{key}", "fail", f"docs_triad={value}")

    binding = result.get("iteration_binding")
    if isinstance(binding, dict):
        if binding.get("ok") is False or binding.get("status") not in (None, "ok"):
            add("iteration_binding", "fail", str(binding.get("reason") or binding.get("status") or "违规"))
    elif isinstance(binding, str) and binding != "ok":
        add("iteration_binding", "fail", f"iteration_binding={binding}")

    completeness = result.get("task_completeness")
    if isinstance(completeness, dict) and (
        completeness.get("incomplete") or completeness.get("status") == "incomplete"
    ):
        add("task_completeness", "needs_human", "存在未完成任务，交人判 apply / archive")

    layers = result.get("per_layer") or {}
    for layer, status in layers.items():
        if isinstance(status, dict):
            status = status.get("status")
        if status not in ("pass", "skipped", "not_needed", "not_applicable"):
            add(f"evidence.{layer}", "fail", f"层证据状态={status}")

    pure_doc = result.get("pure_doc") or {}
    review = pure_doc.get("review")
    if review not in (None, "passed", "not_declared", "declared"):
        add("pure_doc", "fail", f"纯文档复核={review}")

    # 机器取值声明面化信号（advisory，add-machine-pinning-guard design D2/D3）：
    # 机械只透出 warning（条目 ≠ 违规），不入 disposition 闭集（fail/unknown/
    # needs_human）；「将来时指令 vs 过去时事实」合规判定交 AI 语义面
    # （assessment-standards §四 machine_pinning_judgment，判据 §九 三态口径）。
    mp = result.get("machine_pinning") or {}
    for item in mp.get("items") or []:
        add("machine_pinning", "warning",
            f"{item.get('file')}:{item.get('line')} dated={item.get('dated')}"
            "（advisory：条目≠违规，合规判据 AGENTS-deploy.md §九 三态口径）")

    return findings


def disposition(findings: list[dict]) -> str:
    statuses = {item.get("status") for item in findings}
    if "fail" in statuses:
        return "block"
    if "unknown" in statuses or "needs_human" in statuses:
        return "needs_human"
    return "allow"


def merge_semantic(mechanical: list[dict], semantic: list[dict]) -> list[dict]:
    return mechanical + [dict(item) for item in semantic]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="准入准出评估器（只读）")
    parser.add_argument("--dir", required=True)
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--branch", default=None)
    parser.add_argument("--iteration", default=None)
    parser.add_argument("--profile", default="delivery", choices=["delivery", "unit-only", "smoke"])
    parser.add_argument("--semantic", default=None, help="语义 findings JSON 文件")
    args = parser.parse_args(argv)

    try:
        engine = run_engine(args.dir, args.ref, args.branch, args.iteration, args.profile)
    except (OSError, RuntimeError, json.JSONDecodeError) as error:
        print(f"[assess] {error}", file=sys.stderr)
        return 2

    semantic: list[dict] = []
    if args.semantic:
        try:
            semantic = json.loads(Path(args.semantic).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            print(f"[assess] 语义 findings 读取失败：{error}", file=sys.stderr)
            return 2

    findings = merge_semantic(findings_from_engine(engine), semantic)
    print(json.dumps({
        "findings": findings,
        "recommended_disposition": disposition(findings),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
