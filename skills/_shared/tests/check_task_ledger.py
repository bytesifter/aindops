#!/usr/bin/env python3
"""check_task_ledger —— 任务台账结构校验（`dev-notes/tasks.md`，纯标准库）

判据（schema / 状态闭集 / 无评分列 / 关联解析，单一权威 = 文件头导语 + 本 checker）：
  - 编号 `T-<n>` 唯一（跨开放表与索引）；开放表 6 列（`TASK_OPEN_KEYS`）；
  - 开放状态 ∈ {待办, 进行中}；终态入索引段（结果 ∈ {已转, 已完成, 已拒绝}，依据 / 日期非空）；
  - 本册 [禁止] 出现评分列（T 不参与定级；6 列断言即覆盖）；
  - 「关联」列可空，非空时每项 [必须] 可解析：`<F|D|T|M>-<n>` 存在于对应册，未登记候选以
    `待登记:` 前缀书写；
  - 两节表格列数固定（开放 6 列 / 索引 5 列）；投影 ≡ render(events) 全量对拍。

用法:
    python check_task_ledger.py [path]     # 缺省 dev-notes/tasks.md；给目录则取 <目录>/dev-notes/tasks.md
退出码: 0 通过；1 有 findings；2 文件缺失 / 节缺失。
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ledger"))
import ledger as _ledger_engine  # noqa: E402  # render 单一实现（投影 ≡ render 对拍）

OPEN_STATUS = re.compile(r"^(待办|进行中)$")
ID_RE = re.compile(r"^T-\d{2,}$")
LINK_RE = re.compile(r"^([FDMT])-\d{2,}$")
RESULT_SET = {"已转", "已完成", "已拒绝"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

OPEN_HEADER = ["编号", "任务", "关联", "证据（短指针）", "状态", "去向"]
CLOSED_HEADER = ["编号", "结果", "一句话", "依据（change / 理由）", "日期"]

OPEN_TITLE = "## 开放任务"
CLOSED_TITLE = "## 已完成 / 已转出（索引）"

LINK_PENDING_PREFIX = "待登记:"
LINK_PLACEHOLDERS = {"-", "—", "无", ""}
SIBLING_FILES = {
    "F": Path("dev-notes") / "issues.md",
    "D": Path("dev-notes") / "backlog.md",
    "M": Path("dev-notes") / "milestones.md",
    "T": Path("dev-notes") / "tasks.md",
}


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
    known: dict[str, set[str]] = {prefix: set() for prefix in SIBLING_FILES}
    for prefix, rel in SIBLING_FILES.items():
        path = root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        known[prefix] = set(re.findall(rf"^\| ({prefix}-\d{{2,}}) \|", text, flags=re.M))
    return known


def _render_mismatch(path: Path, text: str) -> str | None:
    root = path.parent.parent
    events_dir = root / "dev-notes" / "ledger" / "events"
    if not (events_dir.is_dir() and any(events_dir.glob("events-*.jsonl"))):
        return None
    expected = _ledger_engine.render_ledger(root, "T")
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
        iid, task, links, evidence, status, disposition = cells
        if not ID_RE.match(iid):
            findings.append(f"编号非法：{iid}")
        if iid in seen:
            findings.append(f"编号重复：{iid}")
        seen[iid] = "open"
        open_ids.add(iid)
        if not OPEN_STATUS.match(status):
            findings.append(f"{iid} 状态非法：{status}（开放表只允许 待办 / 进行中）")
        if not task or not evidence:
            findings.append(f"{iid} 任务 / 证据不得为空")
        for link in [part.strip() for part in links.split(",") if part.strip()]:
            if link in LINK_PLACEHOLDERS:
                continue
            if link.startswith(LINK_PENDING_PREFIX):
                continue
            match = LINK_RE.match(link)
            if not match:
                findings.append(f"{iid} 关联格式非法：{link}")
                continue
            prefix = match.group(1)
            if link not in known.get(prefix, set()):
                findings.append(f"{iid} 关联不可解析：{link}（未在 {prefix} 册登记，未登记候选请用 {LINK_PENDING_PREFIX} 前缀）")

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
        if result not in RESULT_SET:
            findings.append(f"{iid} 结果非法：{result}（闭集 已转 / 已完成 / 已拒绝）")
        if not title or not basis:
            findings.append(f"{iid} 一句话 / 依据不得为空")
        if not DATE_RE.match(date):
            findings.append(f"{iid} 日期非法：{date}")

    mismatch = _render_mismatch(path, text)
    if mismatch:
        findings.append(mismatch)
    return findings, (1 if findings else 0)


def main(argv):
    target = Path(argv[1]) if len(argv) > 1 else Path("dev-notes/tasks.md")
    path = target / "dev-notes" / "tasks.md" if target.is_dir() else target
    findings, rc = check(path)
    for finding in findings:
        print(f"[task-ledger] {finding}")
    if rc == 0:
        print("[task-ledger] OK")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
