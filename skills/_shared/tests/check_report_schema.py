#!/usr/bin/env python3
"""报告骨架 ↔ schema 一致性守卫（change closeout-evidence-chain D4）。

把 `templates/reports/<type>.md`（schema 声明）与 `templates/<type>-report.md`（正文骨架）
机械比对，防止「schema 说 7 节、骨架写 8 节且列数不同」这类漂移（F-66）。

用法：
  python skills/_shared/tests/check_report_schema.py                 # 校验 manifest 内全部类型（模板骨架）
  python skills/_shared/tests/check_report_schema.py --type qualify   # 只校验一类
  python skills/_shared/tests/check_report_schema.py --type qualify --report <md>  # 校验实际报告（节结构 + 真实报告体例断言）
  python skills/_shared/tests/check_report_schema.py --type qualify --report <md> --evidence-root <test-reports>/latest
                                                                                    # 另与证据面逐项对拍（F-166；不传则只校语法）

退出码：0 = 一致；1 = 存在 findings（红）。
"""
from __future__ import annotations

import argparse
import json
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


# ---------------- 真实报告体例断言（F-06 / F-166，change closeout-report-conformance D2-D7） ----------------

PROFILE_VALUES = {"delivery", "smoke"}
STEP_VERDICTS = {"执行", "不适用", "阻塞"}
STEPS_TITLE = "验证闭环步骤"

_HEADER_KV_RE = re.compile(r"^\s*-\s*([^：]+)：(.*)$")
_CRITICAL_N_RE = re.compile(r"可复核\s*CRITICAL\s*数\s*[：:]\s*\d+")
_LAYER_TOKEN_RE = re.compile(r"^(unit|systest)/([A-Za-z0-9_.-]+) (\d+) pass$")
_E2E_TOKEN_RE = re.compile(r"^e2e (\d+) case pass$")
_CHECK_TOKEN_RE = re.compile(r"^checks/([A-Za-z0-9_.-]+) rc=(\d+)$")
_EXEMPT_TOKEN_RE = re.compile(r"^(unit|systest|e2e) exempt$")
_EVIDENCE_GRAMMAR = ("`<layer>/<unit> <n> pass` / `e2e <n> case pass` / "
                     "`checks/<name> rc=<n>` / `<layer> exempt`，多 token 以「、」分隔")


def _header_fields(text: str) -> dict[str, str]:
    """报告头部（首个 `## ` 之前）的 `- 键：值` 映射。"""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = _HEADER_KV_RE.match(line)
        if m:
            fields[m.group(1).strip()] = m.group(2).strip()
    return fields


def _section_body(doc: dict, title: str) -> str:
    for k, v in (doc.get("bodies") or {}).items():
        if _norm(k) == _norm(title):
            return "\n".join(v)
    return ""


def _table_data_rows(body: str) -> list[list[str]]:
    """节内第一张表的数据行（跳过表头与分隔行）。"""
    rows: list[list[str]] = []
    for line in body.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):   # 分隔行
            continue
        rows.append(cells)
    return rows[1:] if rows else []


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
    except (OSError, ValueError):
        return None


def _compare_evidence_token(token: str, evidence_root: Path) -> list[str]:
    """证据行 token ↔ 证据面逐项对拍（F-166）：不符即红，报文给期望 / 实际 / 路径。"""
    findings: list[str] = []
    m = _LAYER_TOKEN_RE.match(token)
    if m:
        layer, unit, n = m.group(1), m.group(2), int(m.group(3))
        p = evidence_root / layer / unit / "summary.json"
        data = _read_json(p)
        if data is None:
            return [f"证据面缺 {layer}/{unit}/summary.json：{p}"]
        if str(data.get("status")) != "pass":
            findings.append(f"证据面 {layer}/{unit} 状态非 pass（实际 {data.get('status')}）：{p}")
        actual = (data.get("counts") or {}).get("passed")
        if actual != n:
            findings.append(f"证据计数不符 {layer}/{unit}：期望 passed={n}，实际 {actual}（{p}）")
        return findings
    m = _E2E_TOKEN_RE.match(token)
    if m:
        n = int(m.group(1))
        p = evidence_root / "e2e" / "summary.json"
        data = _read_json(p)
        if data is None:
            return [f"证据面缺 e2e/summary.json：{p}"]
        if str(data.get("status")) != "pass":
            findings.append(f"证据面 e2e 状态非 pass（实际 {data.get('status')}）：{p}")
        actual = (data.get("counts") or {}).get("cases")
        if actual != n:
            findings.append(f"证据计数不符 e2e：期望 cases={n}，实际 {actual}（{p}）")
        return findings
    m = _CHECK_TOKEN_RE.match(token)
    if m:
        name, rc = m.group(1), int(m.group(2))
        p = evidence_root / "checks" / f"{name}.json"
        data = _read_json(p)
        if data is None:
            return [f"证据面缺 checks/{name}.json：{p}"]
        if data.get("rc") != rc:
            findings.append(f"静态检查 rc 不符 checks/{name}：期望 rc={rc}，实际 {data.get('rc')}（{p}）")
        return findings
    return findings


def check_report_body(text: str, doc: dict, schema: dict, report_path: Path | None = None,
                      evidence_root: Path | None = None,
                      report_type: str = "qualify") -> list[str]:
    """真实报告体例断言（仅 `--report` 模式；历史冻结报告不回改，见 report-contract §五/§七）。

    类型分派（F-204）：通用断言对所有类型生效；「验证闭环步骤」表断言由 schema 是否声明
    该节驱动，要点区 `- 证据：` 行断言仅对 qualify 生效。
    """
    findings: list[str] = []
    required = [_norm(s) for s in schema["required"]]
    headings = [_norm(h) for h in doc["headings"]]

    # D2 头部档位（profile）：存在且取值在闭集
    fields = _header_fields(text)
    profile_key = next((k for k in fields if k.startswith("档位")), None)
    if profile_key is None:
        findings.append("头部缺「档位（profile）」行")
    else:
        value = fields[profile_key]
        if value not in PROFILE_VALUES:
            findings.append(f"档位（profile）取值非法：{value!r}（允许 delivery / smoke）")

    # D3 必填节唯一（重复即红；缺失由 check() 报）
    for title in required:
        count = headings.count(title)
        if count > 1:
            findings.append(f"必填节重复：{title}（出现 {count} 次，证据表按节取数不可判定）")

    # D4/D5 步骤表：11 行 + 结局三态 + 步骤 4 可复核 CRITICAL 数
    # 仅 schema 声明「验证闭环步骤」的类型（当前 = qualify）套用本组断言。
    if _norm(STEPS_TITLE) in required:
        steps_body = _section_body(doc, STEPS_TITLE)
        rows = _table_data_rows(steps_body)
        if len(rows) != 11:
            findings.append(f"步骤表行数不符：期望 11 行，实际 {len(rows)} 行（[禁止] 删行）")
        for idx, row in enumerate(rows, 1):
            if not row or not row[0].startswith(f"{idx}."):
                findings.append(f"步骤表第 {idx} 行序号不符：{row[0] if row else '<空>'}")
            verdict = row[1] if len(row) > 1 else ""
            if verdict not in STEP_VERDICTS:
                findings.append(f"步骤 {idx} 结局非法：{verdict!r}（允许 执行 / 不适用 / 阻塞）")
        if rows:
            step4 = rows[3] if len(rows) > 3 else []
            step4_text = " | ".join(step4)
            if not _CRITICAL_N_RE.search(step4_text):
                findings.append("步骤 4 行缺「可复核 CRITICAL 数：<数字>」")
            if len(step4) > 1 and step4[1] == "执行" and report_path is not None:
                if not (Path(report_path).parent / "consistency-report.md").is_file():
                    findings.append("步骤 4 为「执行」但同目录缺 consistency-report.md")

    # D6/D7 要点证据行：固定语法（C 形态）+ `--evidence-root` 对拍
    # qualify 专有产物语法；其他报告类型没有对应证据面（F-204）。
    if report_type == "qualify":
        evidence_body = _section_body(doc, "要点")
        evidence_line = next((ln for ln in evidence_body.splitlines() if ln.strip().startswith("- 证据：")), None)
        if evidence_line is None:
            findings.append("要点区缺「- 证据：」行")
        else:
            raw = evidence_line.split("：", 1)[1].strip()
            tokens = [t.strip() for t in re.split(r"[、,]", raw) if t.strip()]
            if not tokens:
                findings.append("要点证据行为空")
            for token in tokens:
                if not any(r.match(token) for r in (_LAYER_TOKEN_RE, _E2E_TOKEN_RE,
                                                    _CHECK_TOKEN_RE, _EXEMPT_TOKEN_RE)):
                    findings.append(f"证据行语法不符：{token!r}（固定语法 = {_EVIDENCE_GRAMMAR}）")
                elif evidence_root is not None:
                    findings.extend(_compare_evidence_token(token, Path(evidence_root)))
    return findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="报告骨架 ↔ schema 一致性守卫")
    ap.add_argument("--type", default="qualify", help="报告类型（缺省 qualify）")
    ap.add_argument("--report", default=None, help="待校验的实际报告 markdown（缺省校验模板骨架）")
    ap.add_argument("--evidence-root", default=None,
                    help="证据面根目录（<test-reports>/latest）；给定则证据行与 summary.json / checks 逐项对拍（F-166）")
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
            text = doc_path.read_text(encoding="utf-8", errors="replace")
            doc = parse_markdown(doc_path)
            body_findings = check(schema, doc, require_all=False, require_nonempty=True)
            body_findings += check_report_body(
                text, doc, schema, doc_path,
                Path(a.evidence_root) if a.evidence_root else None,
                type_name)
            findings.extend(f"{type_name}: {f}" for f in body_findings)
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
