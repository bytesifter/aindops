"""5.2 真实 append 演练：写一条临时事件 -> 验证「事件 + 投影」一致 -> 删除事件行并复原。

不产生提交、不改动其它未提交改动；只动 events 文件与两本投影。
"""
import json
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(".").resolve()
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))
import ledger  # noqa: E402

TS = datetime.now(timezone(timedelta(hours=8))).replace(microsecond=0).isoformat()
EVENT = {
    "ts": TS, "actor": "and-workitem-dispatch", "type": "register", "ledger": "F",
    "id": "F-999", "stage": "pre-dispatch",
    "payload": {
        "编号": "F-999", "领域": "skill", "问题": "5.2 演练临时事件（不应入库）",
        "证据（短指针）": "演练", "影响": "演练", "评分": "10 [1,1,1,1,1]",
        "优先级": "P2", "状态": "待修", "去向": "演练",
    },
}

tmp = ROOT / ".agents" / "tmp" / "drill-event.json"
tmp.parent.mkdir(parents=True, exist_ok=True)
tmp.write_text(json.dumps(EVENT, ensure_ascii=False, indent=2), encoding="utf-8")

result = ledger.append_event(ROOT, EVENT)
print("append_status=", result["status"], "ok=", result["ok"])
if result["status"] != "appended":
    print("演练中止：事件未追加")
    sys.exit(1)

rendered = ledger.render_to_files(ROOT)
print("render_ok=", rendered["ok"], "findings=", len(rendered["findings"]))
issues = (ROOT / "dev-notes" / "issues.md").read_text(encoding="utf-8")
expected = ledger.render_ledger(ROOT, "F")
print("投影含临时行=", "F-999" in issues)
print("投影与 render 逐字一致=", issues == expected)

# 复原：删除本次事件行（只删最后一行且内容匹配）
event_file = Path(result["event_file"])
lines = event_file.read_text(encoding="utf-8").splitlines()
target = json.dumps(EVENT, ensure_ascii=False, sort_keys=True)
if lines and json.loads(lines[-1]) == json.loads(target):
    event_file.write_text("\n".join(lines[:-1]) + ("\n" if lines[:-1] else ""), encoding="utf-8")
    print("事件行已删除=True")
else:
    print("事件行已删除=False（末行不是本次事件，未删）")
    sys.exit(2)

rendered2 = ledger.render_to_files(ROOT)
issues2 = (ROOT / "dev-notes" / "issues.md").read_text(encoding="utf-8")
print("复原后 render_ok=", rendered2["ok"], "投影含临时行=", "F-999" in issues2)
print("复原后与 render 一致=", issues2 == ledger.render_ledger(ROOT, "F"))
tmp.unlink(missing_ok=True)
