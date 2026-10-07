#!/usr/bin/env python3
"""规范体系确定性一致性检查器（规范体系自带）

归属：本脚本是「规范体系自带的一致性校验脚本」，供 and-norm-audit Step 1 与收口套件
      按绝对路径调用。其位置由根 AGENTS.md §六 的一行声明**唯一指定**（单一权威）。
      物理落点 `skills/_shared/tests/` 与既有守卫 `check_*.py` 同类（独立脚本、收口可跑）。

治理约束：**每条检查必引一条规范依据**（见下方 CHECKS 映射表），不得存在只活在脚本里的
隐性规则。旧 `.githooks/check-spec-consistency.sh` 的 #15「skills 不得硬编码 AGENTS 文件名」
因现有 norms 无对应条款，**未**纳入（待规则裁决）。

用法:
    python3 check_norms.py <规范体系根目录> [--format json|text]

输出 JSON 字段名英文，问题描述值中文。exit: 存在 error -> 1，否则 0。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---- 检查 ↔ 规范依据 映射（治理约束：每条检查必引规范条款；本表即覆盖清单）----
CHECKS = [
    ("norm-layer-membership", "① 层归属双向一致", "根 AGENTS.md §六.1 层归属单一权威"),
    ("norm-ref-exists", "② 规范引用目标存在", "根 AGENTS.md §六.4 引用格式"),
    ("norm-anchor-resolves", "② 章节锚可解析", "根 AGENTS.md §六.4 引用格式"),
    ("norm-chapter-number", "④ 章号连续性", "④ 内部一致性（审计通用项口径，见 and-norm-audit references/audit-dimensions.md）"),
    ("norm-metadata", "⑥ 元数据齐全且不重复", "根 AGENTS.md §六.2 元数据标准"),
    ("norm-bold-modal", "⑦ 无加粗承担模态", "根 AGENTS.md §六.3 模态标记统一"),
    ("norm-shall-must", "⑦ 散文无 SHALL/MUST", "根 AGENTS.md §六.3 模态标记统一"),
    ("norm-en-emphasis", "⑦ 无中英夹杂强调词", "语言政策 §四 禁止中英文夹杂"),
    ("norm-platform-hint", "⑤ 环境示例平台提示（advisory）", "根 AGENTS.md §六.6 规范事实纪律"),
]

CN_DIGITS = {"一": "1", "二": "2", "三": "3", "四": "4", "五": "5",
             "六": "6", "七": "7", "八": "8", "九": "9", "十": "10"}

RE_FENCE = re.compile(r"^\s*```")
RE_CN_HEADING = re.compile(r"^#{2,4}\s*([一二三四五六七八九十]+)、")
RE_NUM_HEADING = re.compile(r"^#{2,4}\s*(\d+(?:\.\d+)*)\b")
RE_SEC6_ITEM = re.compile(r"^(\d+)\.\s+\*\*", re.M)
RE_LAYER_REF = re.compile(r"\.\/norms\/AGENTS-[a-z-]+\.md|\.\/AGENTS\.md")
RE_NORM_REF = re.compile(r"(?:\.\.\/AGENTS\.md|\.\/AGENTS\.md|\.\/norms\/AGENTS-[a-z-]+\.md)")
RE_MD_REF = re.compile(r"[\w./-]+\.md")
RE_ANCHOR = re.compile(r"§\s*([0-9]+(?:\.[0-9]+)*|[一二三四五六七八九十]+(?:\.[0-9]+)*)")
# 加粗承担模态：加粗片段**以模态词开头**（`**必须**`、`**禁止使用 X**`）。
# §六.3 明示「未使用标记的普通陈述不属本条范围」——句中含模态词的整句加粗（如
# `**新增元规则必须先归族**`）与 `**[必须] ...**`（方括号承担模态）均不命中。
RE_BOLD_MODAL = re.compile(r"\*\*\s*(必须|禁止|推荐|应该|应当|不得)")
RE_SHALL_MUST = re.compile(r"\b(SHALL NOT|SHALL|MUST NOT|MUST)\b")
RE_EN_EMPHASIS = re.compile(r"\b(CRITICAL|IMPORTANT|WARNING)\b")
RE_HEREDOC = re.compile(r"<<\s*'EOF'")
RE_PLATFORM_NOTE = re.compile(r"(Unix|PowerShell|Windows|平台)")

# SHALL/MUST 豁免文件：语言政策的 RFC2119 翻译对照表（被翻译对象）
SHALL_MUST_EXEMPT_FILES = {"AGENTS-language.md"}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def iter_lines(text: str):
    """迭代 (行号, 行内容, 是否位于 fenced code block 内)。围栏定界行本身标为 fenced。"""
    infence = False
    for i, line in enumerate(text.splitlines(), 1):
        if RE_FENCE.match(line):
            yield i, line, True
            infence = not infence
            continue
        yield i, line, infence


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(root)).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def norm_files(root: Path):
    files = [root / "AGENTS.md"]
    nd = root / "norms"
    if nd.is_dir():
        files += sorted(nd.glob("AGENTS-*.md"))
    return [p for p in files if p.is_file()]


def section(text: str, start_marker: str, end_marker: str | None) -> str:
    idx = text.find(start_marker)
    if idx < 0:
        return ""
    body = text[idx + len(start_marker):]
    if end_marker is not None:
        j = body.find(end_marker)
        if j >= 0:
            body = body[:j]
    return body


def norm_num(raw: str) -> str:
    """§锚归一：中文数字前缀转阿拉伯，保留点分。"""
    parts = raw.split(".")
    head = parts[0]
    if head in CN_DIGITS:
        head = CN_DIGITS[head]
    else:
        head = head
    return ".".join([head] + parts[1:])


def heading_index(path: Path):
    """文件章节号集合：## 中文序号 / ### 阿拉伯点分 / 根 AGENTS.md §六 编号列表。"""
    keys = set()
    if not path.is_file():
        return keys
    text = read_text(path)
    for _, line, infence in iter_lines(text):
        if infence:
            continue
        m = RE_CN_HEADING.match(line)
        if m:
            keys.add(norm_num(m.group(1)))
            continue
        m = RE_NUM_HEADING.match(line)
        if m:
            keys.add(m.group(1))
    if path.name == "AGENTS.md":
        body = section(text, "## 六、", None)
        for m in RE_SEC6_ITEM.finditer(body):
            keys.add("6." + m.group(1))
    return keys


def resolve_ref(root: Path, base_dir: Path, ref: str) -> Path:
    """规范引用路径归一：./norms/X 与 ../AGENTS.md 均按规范体系根解析（对齐审计口径）。"""
    r = ref.strip("`").lstrip("./")
    return (root / r).resolve()


def check_layer_membership(root: Path, findings):
    doc = root / "AGENTS.md"
    if not doc.is_file():
        add(findings, "norm-layer-membership", doc, root, 1,
            "根 AGENTS.md 不存在，无法校验层归属", "error")
        return
    sec2 = section(read_text(doc), "## 二、", "## 三、")
    if not sec2:
        add(findings, "norm-layer-membership", doc, root, 1,
            "无法定位 §二 层归属表（缺少「## 二、」小节）", "error")
        return
    declared = set(RE_LAYER_REF.findall(sec2))
    present = {"./AGENTS.md"} | {"./norms/" + p.name for p in norm_files(root) if p.name != "AGENTS.md"}
    for p in sorted(present - declared):
        add(findings, "norm-layer-membership", doc, root, 1,
            f"目录成员未在 §二 声明：{p}", "error")
    for p in sorted(declared - present):
        add(findings, "norm-layer-membership", doc, root, 1,
            f"§二 声明但目录不存在：{p}", "error")


def check_ref_exists(root: Path, files, findings):
    for f in files:
        text = read_text(f)
        for n, line, infence in iter_lines(text):
            if infence:
                continue
            for ref in RE_NORM_REF.findall(line):
                if ref.endswith("AGENTS-x.md"):
                    continue  # 元规则里的占位符
                target = resolve_ref(root, f.parent, ref)
                if not target.is_file():
                    add(findings, "norm-ref-exists", f, root, n,
                        f"引用不存在的规范文件：{ref}", "error")


def check_anchor_resolves(root: Path, files, findings):
    cache = {}

    def keys_for(path: Path):
        if path not in cache:
            cache[path] = heading_index(path)
        return cache[path]

    for f in files:
        text = read_text(f)
        for n, line, infence in iter_lines(text):
            if infence:
                continue
            for m in RE_ANCHOR.finditer(line):
                key = norm_num(m.group(1))
                sent_start = line.rfind("。", 0, m.start()) + 1
                head = line[sent_start:m.start()]
                refs = RE_MD_REF.findall(head)
                # 候选目标：同句最近 .md 引用（无则本文件）+ 根 AGENTS.md（§六 家族兜底）。
                # 锚点为「目标存在」判定，任一候选含该章节号即通过。
                cands = []
                if refs:
                    cands.append((root / refs[-1].lstrip("./")).resolve())
                else:
                    cands.append(f)
                cands.append(root / "AGENTS.md")
                if any(c.is_file() and key in keys_for(c) for c in cands):
                    continue
                loc = cands[0]
                add(findings, "norm-anchor-resolves", f, root, n,
                    f"章节锚 §{m.group(1)} 在 {rel(root, loc)} 中不存在", "error")


def check_chapter_number(root: Path, files, findings):
    for f in files:
        chapter = None
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            m = RE_CN_HEADING.match(line)
            if m:
                chapter = CN_DIGITS.get(m.group(1), None)
                continue
            m = re.match(r"^###\s*(\d+)\.", line)
            if m and chapter is not None and m.group(1) != chapter:
                add(findings, "norm-chapter-number", f, root, n,
                    f"子节号 {m.group(1)} 与所属章 {chapter} 不符", "error")


def check_metadata(root: Path, files, findings):
    for f in files:
        text = read_text(f)
        upd = len(re.findall(r"^\*\*最后更新\*\*\s*[:：]", text, re.M))
        ver = len(re.findall(r"^\*\*版本\*\*\s*[:：]", text, re.M))
        ok_upd = upd == 1 and re.search(r"^\*\*最后更新\*\*\s*[:：]\s*\d{4}-\d{2}-\d{2}\s*$", text, re.M)
        ok_ver = ver == 1 and re.search(r"^\*\*版本\*\*\s*[:：]\s*\d+\.\d+\s*$", text, re.M)
        if not ok_upd or not ok_ver:
            add(findings, "norm-metadata", f, root, 1,
                f"元数据不合规（最后更新={upd}，版本={ver}）", "error")


def check_bold_modal(root: Path, files, findings):
    for f in files:
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            for m in RE_BOLD_MODAL.finditer(line):
                add(findings, "norm-bold-modal", f, root, n,
                    f"加粗承担模态：{m.group(0).strip()}", "error")


def check_shall_must(root: Path, files, findings):
    for f in files:
        if f.name in SHALL_MUST_EXEMPT_FILES:
            continue
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            stripped = re.sub(r"`[^`]*`", "", line)  # 反引号 token 提及豁免
            m = RE_SHALL_MUST.search(stripped)
            if m:
                add(findings, "norm-shall-must", f, root, n,
                    f"散文出现 {m.group(1)}，应改用 [必须]/[禁止]/[推荐]", "error")


def check_en_emphasis(root: Path, files, findings):
    for f in files:
        for n, line, infence in iter_lines(read_text(f)):
            if infence:
                continue
            m = RE_EN_EMPHASIS.search(line)
            if m:
                add(findings, "norm-en-emphasis", f, root, n,
                    f"中英夹杂强调词：{m.group(1)}", "error")


def check_platform_hint(root: Path, files, findings):
    for f in files:
        text = read_text(f)
        if not RE_HEREDOC.search(text):
            continue
        if RE_PLATFORM_NOTE.search(text):
            continue
        add(findings, "norm-platform-hint", f, root, 1,
            "存在 heredoc 示例但未见平台标注（advisory）", "warning")


_MAPPED = {c[0] for c in CHECKS}


def add(findings, check_id, path: Path, root: Path, line: int, issue: str, severity: str):
    if check_id not in _MAPPED:
        findings.append({
            "rule": check_id, "dim": "未映射", "clause": "",
            "file": rel(root, path), "line": line,
            "issue": f"检查未在 CHECKS 映射表登记（治理约束违规）：{check_id}",
            "severity": "error",
        })
        return
    clause = dict((c[0], c[2]) for c in CHECKS)[check_id]
    dim = dict((c[0], c[1]) for c in CHECKS)[check_id]
    findings.append({
        "rule": check_id,
        "dim": dim,
        "clause": clause,
        "file": rel(root, path),
        "line": line,
        "issue": issue,
        "severity": severity,
    })


def main() -> int:
    ap = argparse.ArgumentParser(description="规范体系确定性一致性检查器")
    ap.add_argument("norm_root", help="规范体系根目录（含根 AGENTS.md）")
    ap.add_argument("--format", choices=["json", "text"], default="json")
    args = ap.parse_args()

    root = Path(args.norm_root).resolve()
    findings = []
    files = norm_files(root)

    assert len({c[0] for c in CHECKS}) == len(CHECKS), "CHECKS 映射表存在重复登记"

    check_layer_membership(root, findings)
    check_ref_exists(root, files, findings)
    check_anchor_resolves(root, files, findings)
    check_chapter_number(root, files, findings)
    check_metadata(root, files, findings)
    check_bold_modal(root, files, findings)
    check_shall_must(root, files, findings)
    check_en_emphasis(root, files, findings)
    check_platform_hint(root, files, findings)

    errors = sum(1 for x in findings if x["severity"] == "error")
    warnings = sum(1 for x in findings if x["severity"] == "warning")
    result = {
        "normRoot": str(root),
        "checks": [{"rule": c[0], "dim": c[1], "clause": c[2]} for c in CHECKS],
        "findings": findings,
        "summary": {"errors": errors, "warnings": warnings},
    }

    if args.format == "text":
        for x in findings:
            print(f"  [{x['severity']}] {x['file']}:{x['line']}: {x['issue']}  ({x['clause']})")
        print(f"规范一致性：errors={errors} warnings={warnings}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
