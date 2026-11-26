#!/usr/bin/env python3
"""报告骨架 ↔ schema 一致性守卫（change closeout-evidence-chain D4）。

把 `templates/reports/<type>.md`（schema 声明）与 `templates/<type>-report.md`（正文骨架）
机械比对，防止「schema 说 7 节、骨架写 8 节且列数不同」这类漂移（F-66）。

用法：
  python skills/_shared/tests/check_report_schema.py                 # 校验 manifest 内全部类型（模板骨架）
  python skills/_shared/tests/check_report_schema.py --type qualify   # 只校验一类
  python skills/_shared/tests/check_report_schema.py --type qualify --report <md>  # 校验实际报告（必填节存在且有序）

退出码：0 = 一致；1 = 存在 findings（红）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SHARED = Path(__file__).resolve().parents[1]
if str(SHARED) not in sys.path:
    sys.path.insert(0, str(SHARED))
import dev_notes_layout  # noqa: E402

SCHEMA_DIR = ROOT / "skills" / "_shared" / "templates" / "reports"
TEMPLATE_DIR = ROOT / "skills" / "_shared" / "templates"

SECTION_RE = re.compile(r"^\s*(\d+)\.\s+(.+?)\s*$")
OPTIONAL_RE = re.compile(r"^\s*-\s+(.+?)(\s*（optional）)?\s*$")
TABLE_RE = re.compile(r"^\s*-\s+(.+?)：`([^`]+)`\s*$")
H2_RE = re.compile(r"^##\s+(.+?)\s*$")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def _section_has_content(body: str) -> bool:
    """必填节非空判据：去掉 HTML 注释 / 标题 / 表格分隔行 / 模板占位后仍有实义行。"""
    text = COMMENT_RE.sub("", body)
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if set(s) <= set("|-: "):
            continue
        if dev_notes_layout.is_placeholder_line(s):
            continue
        return True
    return False


def _fence_text(text: str) -> str:
    """取骨架文件里 ```markdown fence 的内容（没有 fence 时用全文）。"""
    m = re.search(r"```markdown\n(.*?)\n```", text, re.S)
    return m.group(1) if m else text


def parse_schema(path: Path) -> dict:
    """解析 schema：required / optional 节标题 + 表列名。"""
    text = path.read_text(encoding="utf-8")
    required: list[str] = []
    optional: list[str] = []
    tables: dict[str, list[str]] = {}
    section = ""
    for line in text.splitlines():
        head = line.strip()
        if head.startswith("## "):
            section = head.lstrip("# ").strip()
            continue
        if section.startswith("sections（必填"):
            m = SECTION_RE.match(line)
            if m:
                required.append(m.group(2).strip())
        elif section.startswith("sections（可选"):
            m = OPTIONAL_RE.match(line)
            if m and m.group(1).strip().startswith("- "):
                optional.append(m.group(1).strip()[2:].strip())
            elif m and m.group(1).strip():
                optional.append(m.group(1).strip())
        elif section.startswith("tables"):
            m = TABLE_RE.match(line)
            if m:
                cols = [c.strip() for c in m.group(2).split("|")]
                tables[m.group(1).strip()] = cols
    return {"required": required, "optional": optional, "tables": tables}


def parse_markdown(path: Path) -> dict:
    """解析骨架 / 实际报告：H2 标题序列 + 各表列名 + 各节正文（用于非空判据）。"""
    text = _fence_text(path.read_text(encoding="utf-8"))
    headings: list[str] = []
    tables: list[list[str]] = []
    bodies: dict[str, list[str]] = {}
    in_table = False
    current: str | None = None
    for line in text.splitlines():
        m = H2_RE.match(line)
        if m:
            current = m.group(1).strip()
            headings.append(current)
            bodies[current] = []
            in_table = False
            continue
        if current is not None:
            bodies[current].append(line)
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                tables.append(cells)
                in_table = True
        else:
            in_table = False
    return {"headings": headings, "tables": tables, "bodies": bodies}


def _norm(title: str) -> str:
    """标题归一：去掉可选标记与括号修饰（全角 / 半角），便于比对。"""
    return re.sub(r"（optional）|\(optional\)|（[^）]*）|\([^)]*\)", "", title).strip()


def check(schema: dict, doc: dict, *, require_all: bool, require_nonempty: bool = False) -> list[str]:
    findings: list[str] = []
    headings = [_norm(h) for h in doc["headings"]]
    required = [_norm(s) for s in schema["required"]]
    for title in required:
        if title not in headings:
            findings.append(f"缺必填小节：{title}")
    present = [h for h in headings if h in required]
    if len(present) != len(required) or present != required:
        findings.append(f"必填小节顺序不符：期望 {required}，实际 {present}")
    if require_nonempty:
        bodies = doc.get("bodies") or {}
        for title, body in bodies.items():
            if _norm(title) not in required:
                continue
            if not _section_has_content("\n".join(body)):
                findings.append(f"必填小节为空：{title}")
    if require_all:
        doc_cols = [[_norm(c) for c in row] for row in doc["tables"]]
        for name, cols in schema["tables"].items():
            norm_cols = [_norm(c) for c in cols]
            if norm_cols not in doc_cols:
                findings.append(f"表「{name}」列名不一致：期望 {norm_cols}，实际 {doc_cols}")
    return findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="报告骨架 ↔ schema 一致性守卫")
    ap.add_argument("--type", default="qualify", help="报告类型（缺省 qualify）")
    ap.add_argument("--report", default=None, help="待校验的实际报告 markdown（缺省校验模板骨架）")
    ap.add_argument("--all", action="store_true", help="校验 manifest 内全部类型（模板骨架）")
    a = ap.parse_args(argv)

    types = sorted(p.stem for p in SCHEMA_DIR.glob("*.md")) if a.all else [a.type]
    findings: list[str] = []
    for type_name in types:
        schema_path = SCHEMA_DIR / f"{type_name}.md"
        if not schema_path.is_file():
            findings.append(f"schema 不存在：{schema_path}")
            continue
        schema = parse_schema(schema_path)
        if a.report:
            doc_path = Path(a.report)
            if not doc_path.is_file():
                findings.append(f"报告不存在：{doc_path}")
                continue
            findings.extend(f"{type_name}: {f}" for f in check(schema, parse_markdown(doc_path),
                                                              require_all=False, require_nonempty=True))
        else:
            tpl = TEMPLATE_DIR / f"{type_name}-report.md"
            if not tpl.is_file():
                continue  # 该类型无正文骨架，不校验
            findings.extend(f"{type_name}: {f}" for f in check(schema, parse_markdown(tpl),
                                                              require_all=True))
    if findings:
        print("[report-schema] 不一致：")
        for f in findings:
            print(f"  - {f}")
        if a.all:
            print("[report-schema] 提示：--all 覆盖的存量类型可能仍有历史漂移；本 change 只保证 qualify 一致。")
        return 1
    print(f"[report-schema] OK（{len(types)} 类）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
