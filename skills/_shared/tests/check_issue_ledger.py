#!/usr/bin/env python3
"""check_issue_ledger —— 问题台账结构校验（`dev-notes/issues.md`，纯标准库）

判据（schema / 状态闭集 / 领域与优先级闭集来自台账文件头，单一权威）：
  - 编号 `F-<n>` 唯一（跨开放表与已关闭索引）；
  - 开放表状态 ∈ {待修, 已派发(<change>), 暂缓}；`暂缓` 的去向 [必须] 含「复议触发点」；
  - `已派发` 行去向 [必须] 含三段承接 `承接: <迭代>/<worktree>/<branch>`（存量 `承接: 历史…` 豁免；判据 ledger-standards §八）
  - 开放表领域 ∈ {入口, skill, 规范, 环境, 回收}；优先级 ∈ {P0, P1, P2}；
  - 开放表评分列 [必须] 为原子记法 `总分 [D1,D2,D3,D4,D5]`；P0 行状态 ∈ {待修, 已派发(<change>)}，`P0 + 暂缓` 非法（判据 §六 F-34 裁决）；
  - 已关闭项不得出现在开放表；已关闭索引 [必须] 有非空关闭依据与 `YYYY-MM-DD` 关闭日；
  - 两节表格列数固定（开放 9 列 / 关闭 4 列）。

用法:
    python check_issue_ledger.py [path]     # 缺省 dev-notes/issues.md
退出码: 0 通过；1 有 findings；2 文件缺失 / 节缺失。
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ledger"))
import ledger as _ledger_engine  # noqa: E402  # render 单一实现（投影 ≡ render 对拍，design D6）

DOMAINS = {"入口", "skill", "规范", "环境", "回收"}
PRIORITIES = {"P0", "P1", "P2"}
# 「已拒绝(<change 或 理由>)」入状态闭集（change ledger-query-dispatch §4.2）：
# reject 事件在投影中直接入索引段，此处扩元覆盖迁移解析与状态透传的兼容面
OPEN_STATUS = re.compile(r"^(待修|已派发\([^)]+\)|暂缓|已拒绝\([^)]+\))$")
SCORE_RE = re.compile(r"^\d{1,3} \[\d,\d,\d,\d,\d\]$")
ID_RE = re.compile(r"^F-\d{2,}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

OPEN_HEADER = ["编号", "领域", "问题", "证据（短指针）", "影响", "评分", "优先级", "状态", "去向"]
CLOSED_HEADER = ["编号", "一句话", "关闭依据（change / commit）", "关闭日"]

CARRIER_PLACEHOLDERS = {"待建迭代", "待定", "-", ""}
LEGACY_CARRIER_PREFIX = "历史"


def carrier_problems(disposition: str) -> list[str]:
    """承接记录判据（与 `scripts/ledger/ledger.py` 的 `parse_carrier` 同判据）。

    `承接: <迭代>/<worktree>/<branch>` 三段 [必须] 非空、迭代段不得为占位值；
    `承接: 历史…` 为存量豁免，零 problems。
    """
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
    """断表检测（change ledger-write-chain D3）：表体开始后出现空行、之后又有表行即断。

    表与表之间的空行合法，但同一开放 / 索引节只有一张表；该节内「表行 → 空行 → 表行」
    即视为插入时带入了前导 / 尾随空行，返回断点行号（1-based，相对节内）。
    """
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


def _render_mismatch(path: Path, text: str) -> str | None:
    """投影 ≡ render(events) 全量对拍（change ledger-event-store design D6）。

    事件流未建（迁移前过渡期）跳过；建成后 md 是只读投影，与 render 复算
    逐字节不一致即红（手改投影 / 事件与投影漂移都会在此暴露）。
    """
    root = path.parent.parent
    events_dir = root / "dev-notes" / "ledger" / "events"
    if not (events_dir.is_dir() and any(events_dir.glob("events-*.jsonl"))):
        return None
    expected = _ledger_engine.render_ledger(root, "F")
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
    findings = []
    if not path.is_file():
        return [f"台账缺失：{path}"], 2
    text = path.read_text(encoding="utf-8")
    if "## 开放问题" not in text or "## 已关闭（索引）" not in text:
        return ["台账缺「## 开放问题」或「## 已关闭（索引）」节"], 2
    root = path.parent.parent
    evidence_enforced = _ledger_engine.evidence_enforcement_ids(root, "F")
    open_sec, closed_sec = text.split("## 开放问题", 1)[1].split("## 已关闭（索引）", 1)
    for label, section in (("开放问题", open_sec), ("已关闭（索引）", closed_sec)):
        for line_no in _broken_table(section):
            findings.append(
                f"{label}表断表（节内第 {line_no} 行前有空行）：表行插入 [禁止] 带前导 / 尾随空行"
            )
    open_rows = _rows(open_sec)
    closed_rows = _rows(closed_sec)
    seen = {}
    open_ids = set()

    for cells in open_rows:
        if len(cells) != len(OPEN_HEADER):
            findings.append(f"开放表列数 {len(cells)} ≠ {len(OPEN_HEADER)}：{cells[0] if cells else '?'}")
            continue
        iid, domain, problem, evidence, impact, score, priority, status, disposition = cells
        if not ID_RE.match(iid):
            findings.append(f"编号非法：{iid}")
        if iid in seen:
            findings.append(f"编号重复：{iid}")
        seen[iid] = "open"
        open_ids.add(iid)
        if domain not in DOMAINS:
            findings.append(f"{iid} 领域非法：{domain}")
        if priority not in PRIORITIES:
            findings.append(f"{iid} 优先级非法：{priority}")
        if not SCORE_RE.match(score):
            findings.append(f"{iid} 评分列非法：{score}")
        if priority == "P0" and status == "暂缓":
            findings.append(f"{iid} P0 与暂缓互斥")
        if not OPEN_STATUS.match(status):
            findings.append(f"{iid} 状态非法：{status}")
        if status.startswith("已派发"):
            if not disposition:
                findings.append(f"{iid} 已派发但去向为空")
            else:
                for problem in carrier_problems(disposition):
                    findings.append(f"{iid} {problem}")
        if status == "暂缓" and "复议触发点" not in disposition:
            findings.append(f"{iid} 暂缓但去向缺复议触发点")
        if not problem or not evidence or not impact:
            findings.append(f"{iid} 问题 / 证据 / 影响不得为空")
        if iid in evidence_enforced and not _ledger_engine.evidence_pointer_ok(evidence):
            findings.append(f"{iid} 证据列缺可定位锚（至少一个 `path:line` / commit）")

    for cells in closed_rows:
        if len(cells) != len(CLOSED_HEADER):
            findings.append(f"已关闭索引列数 {len(cells)} ≠ {len(CLOSED_HEADER)}：{cells[0] if cells else '?'}")
            continue
        iid, title, basis, date = cells
        if not ID_RE.match(iid):
            findings.append(f"已关闭编号非法：{iid}")
        if iid in seen:
            findings.append(f"编号重复：{iid}")
        seen[iid] = "closed"
        if iid in open_ids:
            findings.append(f"{iid} 同时出现在开放表与已关闭索引")
        if not title or not basis:
            findings.append(f"{iid} 一句话 / 关闭依据不得为空")
        if not DATE_RE.match(date):
            findings.append(f"{iid} 关闭日非法：{date}")

    mismatch = _render_mismatch(path, text)
    if mismatch:
        findings.append(mismatch)

    return findings, (1 if findings else 0)


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else Path("dev-notes/issues.md")
    if path.is_dir():
        path = path / "dev-notes" / "issues.md"
    findings, rc = check(path)
    for f in findings:
        print(f"[issue-ledger] {f}")
    if rc == 0:
        print("[issue-ledger] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
