#!/usr/bin/env python3
"""report.py —— 报告 envelope / 结构渲染与校验（纯标准库）

契约权威：`references/report-contract.md`（本脚本只做机械渲染与结构校验，不做判断）。
schema：`templates/reports/<type>.md`（结构声明，供流程与 validator 引用）。

用法：
    python report.py render <report.json> [out.md]
    python report.py validate <report.json> [schema.json]
    python report.py append-check <old.md> <new.md>

退出码：0 成功 / 通过；1 校验失败；2 输入缺失或解析失败。
"""

import json
import sys
from pathlib import Path

ENVELOPE_FIELDS = (
    "time",
    "app",
    "entry",
    "entry_fingerprint",
    "profile",
    "standard_version",
    "audience_faces",
    "status",
    "subject",
)
STATUS_VALUES = {"draft", "complete", "partial", "not_executed"}
# 执行指纹四字段（判据 `references/report-contract.md` §三；缺映射能力记 `N/A（<原因>）`）
FINGERPRINT_FIELDS = ("branch", "worktree", "host", "session")


def render(report: dict) -> str:
    """把 report dict 渲染为 Markdown。

    report = {
      "title": "...",                       # 可选；缺省用 "报告 <subject>"
      "envelope": {<ENVELOPE_FIELDS>: "..."},
      "sections": [{"heading": "...", "body": "..."}],
      "tables": [{"heading": "...", "columns": [...], "rows": [[...]]}]
    }
    """
    envelope = report.get("envelope") or {}
    title = report.get("title") or f"报告 {envelope.get('subject', '')}".strip()
    lines = [f"# {title}", ""]

    for key in ENVELOPE_FIELDS:
        if key in envelope:
            value = envelope[key]
            if key == "entry_fingerprint" and isinstance(value, dict):
                value = " / ".join(str(value.get(k, "—")) for k in FINGERPRINT_FIELDS)
            lines.append(f"- {key}：{value}")
    lines.append("")

    for section in report.get("sections") or []:
        heading = section.get("heading") or ""
        lines.append(f"## {heading}")
        lines.append("")
        body = section.get("body") or ""
        if isinstance(body, list):
            lines.extend(str(item) for item in body)
        else:
            lines.append(str(body))
        lines.append("")

    for table in report.get("tables") or []:
        lines.append(f"## {table.get('heading') or ''}")
        lines.append("")
        columns = table.get("columns") or []
        lines.append("| " + " | ".join(str(c) for c in columns) + " |")
        lines.append("|" + "|".join("---" for _ in columns) + "|")
        for row in table.get("rows") or []:
            lines.append("| " + " | ".join(str(c) for c in row) + " |")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def validate(report: dict, schema: dict | None = None) -> list[str]:
    """校验 envelope / sections / tables；返回 findings（空 = 通过）。"""
    findings: list[str] = []
    if not isinstance(report, dict):
        return ["报告不是对象"]

    envelope = report.get("envelope")
    if not isinstance(envelope, dict):
        findings.append("缺 envelope")
    else:
        for key in ENVELOPE_FIELDS:
            if key not in envelope or str(envelope[key]).strip() == "":
                findings.append(f"envelope 缺字段：{key}")
        status = envelope.get("status")
        if status not in STATUS_VALUES:
            findings.append(f"envelope.status 非法：{status}")
        fingerprint = envelope.get("entry_fingerprint")
        if fingerprint is not None:
            if not isinstance(fingerprint, dict):
                findings.append("envelope.entry_fingerprint 须为对象（branch / worktree / host / session）")
            else:
                for key in FINGERPRINT_FIELDS:
                    if key not in fingerprint or str(fingerprint[key]).strip() == "":
                        findings.append(f"envelope.entry_fingerprint 缺字段或空值：{key}")

    sections = report.get("sections")
    if not isinstance(sections, list) or not sections:
        findings.append("缺 sections 或为空")
    else:
        for index, section in enumerate(sections):
            if not isinstance(section, dict) or not section.get("heading"):
                findings.append(f"sections[{index}] 缺 heading")

    tables = report.get("tables") or []
    if not isinstance(tables, list):
        findings.append("tables 不是数组")
    else:
        for index, table in enumerate(tables):
            if not isinstance(table, dict):
                findings.append(f"tables[{index}] 不是对象")
                continue
            columns = table.get("columns")
            rows = table.get("rows") or []
            if not isinstance(columns, list) or not columns:
                findings.append(f"tables[{index}] 缺 columns")
                continue
            if not isinstance(rows, list):
                findings.append(f"tables[{index}] rows 不是数组")
                continue
            for row_index, row in enumerate(rows):
                if not isinstance(row, list) or len(row) != len(columns):
                    findings.append(
                        f"tables[{index}].rows[{row_index}] 列数 {len(row) if isinstance(row, list) else '?'} ≠ {len(columns)}"
                      )
    if schema:
        required = schema.get("required_sections") or []
        present = {s.get("heading") for s in (sections or []) if isinstance(s, dict)}
        for heading in required:
            if heading not in present:
                findings.append(f"缺必填小节：{heading}")
    return findings


def ensure_append_only(previous: str, next_text: str) -> bool:
    """T2 只追加：next_text 必须以 previous 为前缀。"""
    return next_text.startswith(previous)


def _load_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("用法：report.py render|validate|append-check ...", file=sys.stderr)
        return 2
    command = argv[1]

    if command == "render":
        if len(argv) < 3:
            return 2
        try:
            report = _load_json(argv[2])
        except (OSError, json.JSONDecodeError) as error:
            print(f"读取失败：{error}", file=sys.stderr)
            return 2
        text = render(report)
        if len(argv) >= 4:
            Path(argv[3]).write_text(text, encoding="utf-8")
        else:
            print(text, end="")
        return 0

    if command == "validate":
        if len(argv) < 3:
            return 2
        try:
            report = _load_json(argv[2])
        except (OSError, json.JSONDecodeError) as error:
            print(f"读取失败：{error}", file=sys.stderr)
            return 2
        schema = _load_json(argv[3]) if len(argv) >= 4 else None
        findings = validate(report, schema)
        for finding in findings:
            print(f"[report] {finding}")
        if not findings:
            print("[report] OK")
        return 1 if findings else 0

    if command == "append-check":
        if len(argv) < 4:
            return 2
        previous = Path(argv[2]).read_text(encoding="utf-8")
        next_text = Path(argv[3]).read_text(encoding="utf-8")
        if ensure_append_only(previous, next_text):
            print("[report] append-only OK")
            return 0
        print("[report] T2 不是追加（改写了已有内容）", file=sys.stderr)
        return 1

    print(f"未知命令：{command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
