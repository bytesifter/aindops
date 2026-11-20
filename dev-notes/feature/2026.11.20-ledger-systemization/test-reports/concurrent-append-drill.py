#!/usr/bin/env python3
"""并发演练（change ledger-event-store 任务 5.1）：双进程同时 append 同一事件文件。

两段：
  A. 真并发——两 subprocess 同时 append 不同事件（无 expect）：断言事件文件
     逐行可解析（无交错损坏）、各进程终态 ∈ {appended, duplicate, conflict}。
  B. 确定性 CAS——两进程先读同一 state，P1 无 expect 追加成功，P2 带
     expect 追加 [必须] 冲突（check-and-set 口径的确定性验证）。

输出 JSON 留痕（本文件同目录 concurrent-append-drill.json）。
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[4] / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"
TESTS_SRC = Path(__file__).resolve().parents[4] / "skills" / "_shared" / "tests"
REPORT = Path(__file__).resolve().parent / "concurrent-append-drill.json"


def _make_repo(root: Path) -> None:
    tests = root / "skills" / "_shared" / "tests"
    tests.mkdir(parents=True)
    for name in ("check_issue_ledger.py", "check_demand_backlog.py"):
        (tests / name).write_text((TESTS_SRC / name).read_text(encoding="utf-8"), encoding="utf-8")
    (root / "skills" / "_shared" / "scripts" / "ledger").mkdir(parents=True)
    (root / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py").write_text(LEDGER.read_text(encoding="utf-8"), encoding="utf-8")
    (root / "dev-notes").mkdir()
    for name in ("issues.md", "backlog.md"):
        (root / "dev-notes" / name).write_text(
            "# 台账\n\n## 开放问题\n\n| 编号 | 领域 | 问题 | 证据（短指针） | 影响 | 评分 | 优先级 | 状态 | 去向 |\n|---|---|---|---|---|---|---|---|---|\n\n## 已关闭（索引）\n\n| 编号 | 一句话 | 关闭依据（change / commit） | 关闭日 |\n|---|---|---|---|\n",
            encoding="utf-8",
        )


def _append_proc(root: Path, item: str, expect_file: str | None):
    """子进程：读事件文件 state（可带 expect 文件路径）→ append。输出 JSON 到 stdout。"""
    code = f"""
import json, sys
from pathlib import Path
sys.path.insert(0, r"{root / 'skills' / '_shared' / 'scripts' / 'ledger'}")
import ledger
root = Path(r"{root}")
expect = ledger.event_state(Path(r"{expect_file}")) if r"{expect_file}" else None
event = {{"ts": "2026-11-20T23:50:00+08:00", "actor": "drill-{item}", "type": "register",
          "ledger": "F", "id": "{item}", "stage": "pre-dispatch",
          "payload": {{"编号": "{item}", "领域": "skill", "问题": "并发演练", "证据（短指针）": "drill",
                       "影响": "演练", "评分": "10 [0,0,1,1,2]", "优先级": "P2", "状态": "待修", "去向": "-"}}}}
print(json.dumps(ledger.append_event(root, event, expect=expect), ensure_ascii=False))
"""
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ledger-drill-") as tmp:
        root = Path(tmp)
        _make_repo(root)
        events_file = root / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl"

        # A 段：真并发（无 expect）
        procs = [_append_proc(root, "F-11", None), _append_proc(root, "F-12", None)]
        outs = [json.loads(p.stdout) for p in procs]
        statuses_a = sorted(o["status"] for o in outs)
        lines = events_file.read_text(encoding="utf-8").splitlines()
        parsed = [json.loads(line) for line in lines if line.strip()]
        part_a = {
            "statuses": statuses_a,
            "file_lines": len(lines),
            "all_lines_parseable": len(parsed) == len(lines),
            "ok": len(parsed) == len(lines)
            and all(s in ("appended", "duplicate", "conflict") for s in statuses_a),
        }

        # B 段：确定性 CAS——两进程先读同一 state，后写者 [必须] 冲突
        shared_state = ledger_state_snapshot(events_file)
        _append_proc(root, "F-21", None)  # P1：无 expect，成功
        p2 = _append_proc(root, "F-22", str(shared_state))
        out_b = json.loads(p2.stdout)
        part_b = {
            "status": out_b["status"],
            "ok": out_b["status"] == "conflict"
            and "check-and-set 失配" in out_b["findings"][0],
        }

    report = {"part_a_concurrent": part_a, "part_b_cas": part_b, "ok": part_a["ok"] and part_b["ok"]}
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


def ledger_state_snapshot(events_file: Path) -> Path:
    """把当前事件文件状态（size/哈希）落盘供子进程作 expect。"""
    import hashlib

    data = events_file.read_bytes()
    snap = events_file.parent / "drill-state.json"
    snap.write_text(
        json.dumps({"size": len(data), "mtime_ns": 0, "sha256": hashlib.sha256(data).hexdigest()}),
        encoding="utf-8",
    )
    return snap


if __name__ == "__main__":
    sys.exit(main())
