#!/usr/bin/env python3
"""check_milestone_ledger —— 里程碑台账结构校验（`dev-notes/milestones.md`，纯标准库）

判据（schema / 状态闭集 / 评分记法 / 承接格式 / 子项解析，单一权威 = 文件头导语 + 本 checker）：
  - 编号 `M-<n>` 唯一（跨开放表与索引）；开放表 10 列（`MILESTONE_OPEN_KEYS`）；
  - 开放状态 ∈ {待立项, 已立项(<change>), 暂缓}；`已立项` 行「去向」[必须] 含三段承接
    `承接: <迭代>/<worktree>/<branch>`（存量 `承接: 历史…` 豁免，判据 ledger-standards §八）；
  - `暂缓` 行「去向」[必须] 含「复议触发点」；
  - 评分列 [必须] 为原子记法 `总分 [D1,D2,D3,D4,D5]`（`norms/flow/AGENTS-priority.md` §七）；
  - 「子项」列逗号分隔，每项 [必须] 可解析：`<F|D|T|M>-<n>` 存在于对应册（或本册），
    未登记候选 [必须] 以 `待登记:` 前缀书写；
  - `已立项` 行「阶段」列不得为空；索引段 5 列且依据 / 日期非空；
  - 两节表格列数固定（开放 10 列 / 索引 5 列）；投影 ≡ render(events) 全量对拍。

用法:
    python check_milestone_ledger.py [path]     # 缺省 dev-notes/milestones.md；给目录则取 <目录>/dev-notes/milestones.md
退出码: 0 通过；1 有 findings；2 文件缺失 / 节缺失。
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ledger"))
import ledger as _ledger_engine  # noqa: E402  # render 单一实现（投影 ≡ render 对拍）

PRIORITIES = {"P0", "P1", "P2"}
OPEN_STATUS = re.compile(r"^(待立项|已立项\([^)]+\)|暂缓)$")
SCORE_RE = re.compile(r"^\d{1,3} \[\d,\d,\d,\d,\d\]$")
ID_RE = re.compile(r"^M-\d{2,}$")
CHILD_RE = re.compile(r"^([FDTM])-\d{2,}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

OPEN_HEADER = ["编号", "里程碑项", "阶段", "子项", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向"]
CLOSED_HEADER = ["编号", "结果", "一句话", "依据（change / 理由）", "日期"]

OPEN_TITLE = "## 开放里程碑项"
CLOSED_TITLE = "## 已交付 / 已拒绝（索引）"

CARRIER_PLACEHOLDERS = {"待建迭代", "待定", "-", ""}
LEGACY_CARRIER_PREFIX = "历史"
CHILD_PENDING_PREFIX = "待登记:"
CHILD_PLACEHOLDERS = {"-", "—", "无", ""}
SIBLING_FILES = {
    "F": Path("dev-notes") / "issues.md",
    "D": Path("dev-notes") / "backlog.md",
    "M": Path("dev-notes") / "milestones.md",
    "T": Path("dev-notes") / "tasks.md",
}


def carrier_problems(disposition: str) -> list[str]:
    """承接记录判据（与 `scripts/ledger/ledger.py` 的 `parse_carrier` 同判据）。"""
    raw = disposition or ""
    index = raw.find("承接:")
    if index < 0:
        return ["缺承接记录（格式：承接: <迭代>/<worktree>/<branch>）"]
    raw = raw[index + len("承接:"):].strip()
    for separator in ("；", ";", "（", " ("):
        if separator in raw:
            raw = raw.split(separator, 1)[0]
    raw = raw.strip()
    if not raw:
        return ["承接为空"]
    if raw.startswith(LEGACY_CARRIER_PREFIX):
        return []
    parts = raw.split("/", 2)
    if len(parts) != 3:
        return [f"承接非三段（{raw}）"]
    iteration, worktree, branch = (part.strip() for part in parts)
    problems = []
    if iteration in CARRIER_PLACEHOLDERS:
        problems.append(f"承接迭代段为占位值（{iteration or '空'}）")
    if not worktree:
        problems.append("承接 worktree 段为空")
    if not branch or not branch.startswith("feature/"):
        problems.append(f"承接 branch 段非法（{branch or '空'}）")
    return problems


def _rows(section: str):
    rows = []
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and cells[0] == "":
            cells = cells[1:]
        if not cells or cells[0] == "编号" or set(cells[0]) <= {"-", " "}:
            continue
        rows.append(cells)
    return rows


def _broken_table(section: str) -> list[int]:
    """断表检测（同 check_issue_ledger）：表行 → 空行 → 表行即断。"""
    hits: list[int] = []
    seen_table = False
    blank_after_table = False
    for index, line in enumerate(section.splitlines(), 1):
        if line.startswith("|"):
            if blank_after_table:
                hits.append(index)
            seen_table = True
            blank_after_table = False
        elif seen_table and not line.strip():
            blank_after_table = True
    return hits


def _known_ids(root: Path) -> dict[str, set[str]]:
    """各册已登记编号全集（开放 + 索引），用于「子项」跨册解析。"""
    known: dict[str, set[str]] = {prefix: set() for prefix in SIBLING_FILES}
    for prefix, rel in SIBLING_FILES.items():
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        known[prefix] = set(re.findall(rf"^\| ({prefix}-\d{{2,}}) \|", text, flags=re.M))
    return known


def _render_mismatch(path: Path, text: str) -> str | None:
    """投影 ≡ render(events) 全量对拍（事件流未建时跳过）。"""
    root = path.parent.parent
    events_dir = root / "dev-notes" / "ledger" / "events"
    if not (events_dir.is_dir() and any(events_dir.glob("events-*.jsonl"))):
        return None
    expected = _ledger_engine.render_ledger(root, "M")
    if expected == text:
        return None
    expected_lines = expected.splitlines()
    actual_lines = text.splitlines()
    for index, (want, got) in enumerate(zip(expected_lines, actual_lines), 1):
        if want != got:
            return f"投影与事件流失配（首差异行 {index}）：md 只读投影 [禁止] 直编，事实走 ledger.py append"
    return (
        f"投影与事件流失配（行数 md={len(actual_lines)} ≠ render={len(expected_lines)}，"
        "前段逐行一致）"
    )


def check(path: Path):
    findings: list[str] = []
    if not path.is_file():
        return [f"台账缺失：{path}"], 2
    text = path.read_text(encoding="utf-8")
    if OPEN_TITLE not in text or CLOSED_TITLE not in text:
        return [f"台账缺「{OPEN_TITLE}」或「{CLOSED_TITLE}」节"], 2
    root = path.parent.parent
    known = _known_ids(root)
    open_sec, closed_sec = text.split(OPEN_TITLE, 1)[1].split(CLOSED_TITLE, 1)
    for label, section in ((OPEN_TITLE, open_sec), (CLOSED_TITLE, closed_sec)):
        for line_no in _broken_table(section):
            findings.append(
                f"{label} 表断表（节内第 {line_no} 行前有空行）：表行插入 [禁止] 带前导 / 尾随空行"
            )
    open_rows = _rows(open_sec)
    closed_rows = _rows(closed_sec)
    seen: dict[str, str] = {}
    open_ids: set[str] = set()

    for cells in open_rows:
        if len(cells) != len(OPEN_HEADER):
            findings.append(f"开放表列数 {len(cells)} ≠ {len(OPEN_HEADER)}：{cells[0] if cells else '?'}")
            continue
        iid, item, phase, children, evidence, impact, score, priority, status, disposition = cells
        if not ID_RE.match(iid):
            findings.append(f"编号非法：{iid}")
        if iid in seen:
            findings.append(f"编号重复：{iid}")
        seen[iid] = "open"
        open_ids.add(iid)
        if priority not in PRIORITIES:
            findings.append(f"{iid} 优先级非法：{priority}")
        if not SCORE_RE.match(score):
            findings.append(f"{iid} 评分列非法：{score}")
        if not OPEN_STATUS.match(status):
            findings.append(f"{iid} 状态非法：{status}")
        if status.startswith("已立项"):
            if not disposition:
                findings.append(f"{iid} 已立项但去向为空")
            else:
                for problem in carrier_problems(disposition):
                    findings.append(f"{iid} {problem}")
            if not phase:
                findings.append(f"{iid} 已立项但阶段列为空")
        if status == "暂缓" and "复议触发点" not in disposition:
            findings.append(f"{iid} 暂缓但去向缺复议触发点")
        if not item or not evidence or not impact:
            findings.append(f"{iid} 里程碑项 / 证据 / 影响不得为空")
        for child in [part.strip() for part in children.split(",") if part.strip()]:
            if child in CHILD_PLACEHOLDERS:
                continue
            if child.startswith(CHILD_PENDING_PREFIX):
                continue
            match = CHILD_RE.match(child)
            if not match:
                findings.append(f"{iid} 子项格式非法：{child}")
                continue
            prefix = match.group(1)
            if child not in known.get(prefix, set()):
                findings.append(f"{iid} 子项不可解析：{child}（未在 {prefix} 册登记，未登记候选请用 {CHILD_PENDING_PREFIX} 前缀）")

    for cells in closed_rows:
        if len(cells) != len(CLOSED_HEADER):
            findings.append(f"索引列数 {len(cells)} ≠ {len(CLOSED_HEADER)}：{cells[0] if cells else '?'}")
            continue
        iid, result, title, basis, date = cells
        if not ID_RE.match(iid):
            findings.append(f"索引编号非法：{iid}")
        if iid in seen:
            findings.append(f"编号重复：{iid}")
        seen[iid] = "closed"
        if iid in open_ids:
            findings.append(f"{iid} 同时出现在开放表与索引")
        if not result or not title or not basis:
            findings.append(f"{iid} 结果 / 一句话 / 依据不得为空")
        if not DATE_RE.match(date):
            findings.append(f"{iid} 日期非法：{date}")

    mismatch = _render_mismatch(path, text)
    if mismatch:
        findings.append(mismatch)
    return findings, (1 if findings else 0)


def main(argv):
    target = Path(argv[1]) if len(argv) > 1 else Path("dev-notes/milestones.md")
    path = target / "dev-notes" / "milestones.md" if target.is_dir() else target
    findings, rc = check(path)
    for finding in findings:
        print(f"[roadmap-ledger] {finding}")
    if rc == 0:
        print("[roadmap-ledger] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
