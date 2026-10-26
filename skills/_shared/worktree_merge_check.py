#!/usr/bin/env python3
"""worktree_merge_check —— 合并门禁检查（G3 测试完整性判定，单一权威，纯标准库）

对「合并 feature→master」施加门禁判定：在 feature worktree 侧读取 change 的
测试计划（`dev-notes/test-plans/<feature>/`）声明与测试证据
（`dev-notes/test-reports/<feature>/latest/<层>/`），按「计划承诺 → 证据兑现」
逐层判定（G3 测试完整性）。

证据形状（与 `AGENTS-test.md` §3.2 一致）：
    latest/<层>/<应用>/summary.json     单元 / 系统内（每个应用一份）
    latest/e2e/summary.json             端到端（整个项目一份）

判定口径（与 `and-feature-admit/references/integration-standards.md` §三 G3 一致）：
  - change 任务完整性（`task_completeness`）：**只报数，不据此阻断**（未完成任务交人判）
  - change 任务完整性**三态**（`completeness_verdict`，供 `and-feature-qualify` 前置门禁）：
    `total == 0`（tasks.md 缺失/为空）-> `undecidable`（[禁止] 表达为 complete）；
    `incomplete > 0` -> `incomplete`；否则 `complete`。
  - 档位 1（无代码实现任务）：跳过 G3，不阻断（D1）
  - 档位 2（含代码实现任务）：
      - 测试计划缺失 -> 视为声明全部三层需要，缺失即阻断（D3 从严）
      - 计划声明「需要该层」：该层全部证据 `status=pass` 且代码指纹一致 -> 通过；
        证据缺失 / 记 `not_executed` / 指纹不一致（过期）/ `status=fail` -> 阻断
      - 计划声明「不需要该层」：证据缺失 -> 通过（按需豁免）

本模块只做**确定性判定**（文件存在性 + JSON 字段 + 代码指纹）；
语义性检查（技术方案内容完整、文档豁免有效性、OCR）由 `and-feature-admit` AI 门禁层补充（D7）。

用法:
    python worktree_merge_check.py --dir <feature worktree> --change <name>

输入:
    --dir <dir>        feature worktree 根目录（读 dev-notes/test-plans 与 test-reports）
    --change <name>    change 名（feature 目录名 = change 名）

输出: JSON（stdout）—— { allowed, tier, reasons[], per_layer: {...} }
    allowed=false 表示门禁未过，调用方 [必须] 停下报告 reasons，不执行合并。
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


LAYERS = ("unit", "systest", "e2e")

# 每层在测试计划文本中的识别关键词（中文为主，兼容英文与旧称）
LAYER_KEYWORDS = {
    "unit": ["单元", "unit"],
    "systest": ["系统内", "systest", "集成", "integration"],
    "e2e": ["端到端", "e2e"],
}

# 证据状态严重度：用于同层多应用时取最坏结果
_SEVERITY = {"pass": 0, "not_executed": 1, "stale": 2, "fail": 3}

# 证据目录中不计入代码指纹的部分（证据自身入库不得使证据失效）
FINGERPRINT_EXCLUDES = ("dev-notes/test-reports/",)

_UNSET = object()


def normalize(p: str) -> str:
    """路径归一化：统一为正斜杠（与 inventory/gate 口径一致）。"""
    if not p:
        return p
    return p.replace("\\", "/").rstrip("/")


def code_fingerprint(dirpath, excludes=FINGERPRINT_EXCLUDES):
    """被测代码的树指纹：`git ls-tree -r HEAD` 剔除证据目录后取 sha256。

    绑代码树而非 commit：证据本身要入库，绑 commit 会因「提交证据产生新 commit
    而使证据失效」形成自指死锁。剔除 `dev-notes/test-reports/` 后，改任一字即变、
    只提交证据不变。

    返回 64 位十六进制串；目录不是 git 仓库或 HEAD 不存在时返回 None（由判定层阻断）。
    """
    try:
        proc = subprocess.run(
            ["git", "-C", str(dirpath), "ls-tree", "-r", "--full-tree", "HEAD"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    excludes = tuple(excludes or ())
    lines = []
    for line in proc.stdout.splitlines():
        path = line.split("\t", 1)[1] if "\t" in line else ""
        if any(path == e.rstrip("/") or path.startswith(e) for e in excludes):
            continue
        lines.append(line)
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def plan_text_of(dirpath: Path, feature=None) -> str:
    """读取测试计划文本。

    给定 `feature` 时只读 `<dir>/dev-notes/test-plans/<feature>/`——计划属于单个
    feature，全仓收集会让任一 feature 的计划改写其他 feature 的判定。
    """
    plan_dir = Path(dirpath) / "dev-notes" / "test-plans"
    if feature:
        plan_dir = plan_dir / feature
    if not plan_dir.is_dir():
        return ""
    parts = []
    for p in sorted(plan_dir.rglob("*.md")):
        try:
            parts.append(p.read_text(encoding="utf-8-sig", errors="replace"))
        except OSError:
            continue
    return "\n".join(parts)


def extract_declared_layers(plan_text: str) -> set:
    """从测试计划文本提取声明需要验证的测试层（关键词命中即声明）。

    计划未提及某层 = 未声明需要（按需豁免口径，D2）。计划缺失（空文本）
    由调用方按 D3 从严处理，不在此兜底。
    """
    declared = set()
    if not plan_text:
        return declared
    for layer, kws in LAYER_KEYWORDS.items():
        if any(kw in plan_text for kw in kws):
            declared.add(layer)
    return declared


def _evidence_files(layer_dir: Path, layer: str):
    """单层证据文件：端到端固定一份，其余按应用子目录收集。"""
    if layer == "e2e":
        f = layer_dir / "summary.json"
        return [f] if f.is_file() else []
    return sorted(layer_dir.glob("*/summary.json"))


def _evidence_result(path: Path, expected_fingerprint):
    """单份证据判定：返回 (status, reason)；status ∈ pass/fail/not_executed/stale。"""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
    except (OSError, ValueError):
        return "fail", "证据无法解析（summary.json 缺失或不是合法 JSON）"
    if not isinstance(data, dict):
        return "fail", "证据格式无效（顶层不是对象）"

    status = data.get("status")
    if status not in ("pass", "fail", "not_executed"):
        return "fail", f"证据 status 非法（{status!r}）"

    counts = data.get("counts")
    counts = counts if isinstance(counts, dict) else {}

    def n(key):
        try:
            return int(counts.get(key) or 0)
        except (TypeError, ValueError):
            return 0

    if n("invalid_skips") > 0:
        return "fail", f"跳过未写理由（{n('invalid_skips')} 条），视同失败"

    if status == "fail":
        return "fail", f"证据状态 fail（失败 {n('failures')} / 错误 {n('errors')}）"

    if status == "not_executed":
        why = data.get("reason") or "未给出原因"
        return "not_executed", f"证据状态 not_executed（{why}）"

    # status == pass：计数与结论矛盾时不放行
    if n("failures") > 0 or n("errors") > 0:
        return "fail", f"证据自称 pass 但计数矛盾（失败 {n('failures')} / 错误 {n('errors')}）"

    if expected_fingerprint is None:
        return "stale", "无法计算被测代码指纹（目录不是 git 仓库），无法判定证据是否对应当前代码"
    fp = data.get("code_fingerprint")
    if not fp:
        return "stale", "证据未记录代码指纹，视同未执行"
    if fp != expected_fingerprint:
        return "stale", "代码指纹与当前代码不一致（证据已过期，视同未执行）"
    return "pass", None


def layer_status(evidence_root: Path, layer: str, expected_fingerprint):
    """单层判定：返回 (status, reasons)。

    计划声明需要的层：无证据 -> missing；有证据则取最坏状态（任一应用非 pass 即阻断）。
    """
    layer_dir = Path(evidence_root) / layer
    files = _evidence_files(layer_dir, layer)
    if not files:
        return "missing", [f"{layer} 证据缺失（计划承诺未兑现）"]

    worst = "pass"
    reasons = []
    for path in files:
        status, reason = _evidence_result(path, expected_fingerprint)
        if status != "pass":
            label = layer if layer == "e2e" else f"{layer}/{path.parent.name}"
            reasons.append(f"{label}：{reason}")
        if _SEVERITY[status] > _SEVERITY[worst]:
            worst = status
    return worst, reasons


def task_completeness(change_dir):
    """change 任务完整性：读 change 目录下 `tasks.md`，统计 done/total。

    计数全部任务行（`- [x]` / `- [ ]`）。返回 `{total, done, incomplete}`。
    供 and-feature-qualify 前置门禁与 and-feature-admit 判定**读取**（只报数，不阻断；是否阻断由 SKILL 层人判）。
    """
    tasks_file = Path(change_dir) / "tasks.md"
    if not tasks_file.is_file():
        return {"total": 0, "done": 0, "incomplete": 0}
    try:
        text = tasks_file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return {"total": 0, "done": 0, "incomplete": 0}
    total = done = 0
    for line in text.splitlines():
        head = line.strip()[:5].lower()
        if head in ("- [x]", "- [ ]"):
            total += 1
            if head == "- [x]":
                done += 1
    return {"total": total, "done": done, "incomplete": total - done}


def completeness_verdict(change_dir):
    """change 完整性三态判定（供 `and-feature-qualify` 前置门禁消费）。

    在 `task_completeness` 的报数之上补 `verdict` / `reason`（**增量字段**，报数不变）：
      - `total == 0`（tasks.md 缺失或为空）-> `undecidable`：任务数不可信，
        [禁止] 表达为 complete（否则「零集恒真」会静默绕过门禁）；
      - `incomplete > 0` -> `incomplete`（列出未完成，交人判）；
      - 否则 -> `complete`。
    """
    tc = task_completeness(change_dir)
    if tc["total"] <= 0:
        return {
            **tc,
            "verdict": "undecidable",
            "reason": "tasks.md 缺失或为空，任务数不可信（total 0）",
        }
    if tc["incomplete"] > 0:
        return {
            **tc,
            "verdict": "incomplete",
            "reason": f"存在未完成任务（{tc['incomplete']}/{tc['total']}）",
        }
    return {**tc, "verdict": "complete", "reason": "全部任务完成"}


def judge(dirpath, feature, has_code_tasks, change_dir=None, expected_fingerprint=_UNSET):
    """门禁判定：change 任务完整性（档位 1）+ G3 测试完整性（档位 2）。

    `change_dir` 给定时附带任务完整性**报数**（`task_completeness`；不据此阻断）。
    `expected_fingerprint` 给定时直接用于证据比对（测试注入）；默认按
    `code_fingerprint(dirpath)` 计算当前代码树指纹。
    """
    dirpath = Path(dirpath)
    evidence_root = dirpath / "dev-notes" / "test-reports" / feature / "latest"

    reasons = []

    # change 任务完整性：只报数（`task_completeness`），不据此阻断——未完成任务交人判
    # （apply 没做完=停 / archive 阶段=放行；见 change compound-verdict-gates）
    task_comp = None
    if change_dir is not None:
        task_comp = task_completeness(change_dir)

    # 档位 1：无代码实现任务，跳过 G3（D1）
    if not has_code_tasks:
        return {
            "allowed": len(reasons) == 0,
            "tier": 1,
            "reasons": reasons,
            "per_layer": {},
            "task_completeness": task_comp,
        }

    if expected_fingerprint is _UNSET:
        expected_fingerprint = code_fingerprint(dirpath)

    plan_text = plan_text_of(dirpath, feature)
    # 档位 2：测试计划缺失 -> 视为声明全部层需要（D3 从严）
    declared = extract_declared_layers(plan_text) if plan_text else set(LAYERS)
    plan_missing = not plan_text

    per_layer = {}
    for layer in LAYERS:
        if layer not in declared:
            per_layer[layer] = "skipped"
            continue
        status, layer_reasons = layer_status(evidence_root, layer, expected_fingerprint)
        per_layer[layer] = status
        reasons.extend(layer_reasons)

    if plan_missing:
        reasons.append("测试计划缺失，无法确认验证范围（默认需全部测试层）")

    return {
        "allowed": len(reasons) == 0,
        "tier": 2,
        "reasons": reasons,
        "per_layer": per_layer,
        "task_completeness": task_comp,
    }


def has_code_tasks(change_dir: Path) -> bool:
    """change 是否含「代码实现」类任务：读 tasks.md，任务描述含「实现」关键词。

    tasks 三类任务归类按 `AGENTS-openspec.md` §二（实现 -> 代码实现）。
    任务文本含「实现」即视为有代码实现任务（档位 2 判据，D1）。
    统计全部任务行（含已勾选 [x]——complete change 任务均已勾选），
    只看任务是否属「代码实现」类，不看完成状态。
    """
    tasks_file = Path(change_dir) / "tasks.md"
    if not tasks_file.is_file():
        return False
    try:
        # utf-8-sig：容忍 Windows 工具写入的 BOM（Set-Content -Encoding utf8 带 BOM）
        text = tasks_file.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return False
    for line in text.splitlines():
        line = line.strip()
        # 任务行：- [x] / - [X] / - [ ] 开头（勾选与否都统计，只看是否含「实现」）
        head = line[:5].lower()
        if head not in ("- [x]", "- [ ]"):
            continue
        if "实现" in line:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description="合并门禁检查（G3 测试完整性判定）")
    ap.add_argument("--dir", required=True, help="feature worktree 根目录")
    ap.add_argument("--change", required=True, help="change 名（test-plans/test-reports 的 feature 目录名）")
    ap.add_argument("--changes-dir", default="openspec/changes",
                    help="openspec changes 目录相对路径（定位 change tasks.md，默认 openspec/changes）")
    ap.add_argument("--completeness-only", action="store_true",
                    help="只输出 change 任务完整性三态判定（complete/incomplete/undecidable，供 and-feature-qualify 前置门禁消费）")
    a = ap.parse_args()

    dirpath = Path(a.dir)
    change_dir = dirpath / a.changes_dir / a.change
    if a.completeness_only:
        print(json.dumps(completeness_verdict(change_dir), ensure_ascii=False, indent=2))
        return 0
    result = judge(a.dir, a.change, has_code_tasks(change_dir), change_dir=change_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
