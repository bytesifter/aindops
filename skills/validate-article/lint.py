#!/usr/bin/env python3
"""validate-article L1 格式合规检查器（规范性维度）

确定性检查 markdown 技术文章的格式合规性。规则源自：
  - AGENTS-docs.md §1.4 格式要点
  - CSDN 社区内容创作规范 §7 审核红线（标题党 / 排版混乱）
纯标准库实现，无外部依赖。

用法:
    python lint.py <file.md>                  # 检查，输出 JSON
    python lint.py <file.md> --fix            # 修复安全项（删水平分割线）
    python lint.py <file.md> --format text    # 文本格式输出

输出 JSON 字段名英文，问题描述值中文（遵循 D8 语言策略）。
"""

import sys
import json
import re
import argparse
from pathlib import Path

DIMENSION = "规范性"  # 对应 CSDN 四维评分的「规范性」维度

# ── 标题党词表（源自 CSDN 社区创作规范 §7.1）──────────────────────────
# 仅作用于 H1 标题，命中即报 warning（标题党是审核红线，但词表匹配有误伤风险，故 warning）
CLICKBAIT_WORDS = [
    # 夸张式
    "震惊", "惊爆", "传疯", "吓掉半条命", "重磅", "要命", "就在刚刚",
    "世界之最", "最高级", "最佳", "最烂", "根治", "立竿见影",
    # 范围夸大
    "全网", "99%", "全网都在",
    # 悬念式
    "竟然是", "内幕", "揭秘", "真相是", "没想到", "结果却",
    # 强迫式
    "不看后悔", "胆小慎入", "不得不看", "一定要看", "绝对要收藏", "别怪我没提醒",
]

# ── 正则 ────────────────────────────────────────────────────────────
RE_HEADING = re.compile(r"^(#{1,6})\s+\S")
RE_FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})\s*(\S*)")  # 围栏 + 可选语言
RE_THEMATIC = re.compile(r"^( {0,3})([-*_])\s*(\2\s*){2,}\s*$")  # 水平分割线候选
RE_SETEXT = re.compile(r"^( {0,3})(=+|-+)\s*$")  # setext 标题下划线
RE_H1 = re.compile(r"^#\s+(.+?)\s*$")
RE_KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.md$")
# CJK 与 ASCII 标点（用于「无标点」检测）
PUNCT = set("、，。！？；：,.!?;:\"'（）()【】[]《》\"\"''…—")


def make_finding(rule, issue, line=None, severity="error", fixable=False):
    """构造一条检查结果。"""
    return {
        "dimension": DIMENSION,
        "rule": rule,
        "severity": severity,
        "issue": issue,
        "line": line,
        "fixable": fixable,
    }


def check_filename_and_encoding(path: Path, raw: bytes):
    """3.4 文件名 kebab-case + UTF-8 / LF 换行检测。"""
    findings = []
    name = path.name
    if not RE_KEBAB.match(name):
        findings.append(make_finding(
            "filename-kebab-case",
            f"文件名「{name}」非 kebab-case（应为小写字母/数字/连字符）",
            line=1, severity="warning",
        ))
    # 编码
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(make_finding(
            "encoding-utf8", "文件非 UTF-8 编码", line=1,
        ))
        text = raw.decode("utf-8", errors="replace")
    # 换行符
    if b"\r\n" in raw or b"\r" in raw:
        findings.append(make_finding(
            "line-ending-lf", "换行符非 LF（含 CRLF/CR）", line=1,
            severity="warning",
        ))
    return findings, text


def parse_front_matter(lines):
    """返回 front matter 结束行号（0-based，不含），无则返回 0。"""
    if not lines or lines[0].strip() != "---":
        return 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return i + 1
    return 0  # 只有开头 --- 没有闭合，按无 front matter 处理


def check_body(text: str):
    """3.1/3.2/3.3/3.5/3.6 正文检查：分割线、标题跳级、代码块语言、标题党、排版。"""
    findings = []
    lines = text.split("\n")
    fm_end = parse_front_matter(lines)

    in_fence = False
    fence_char = None
    prev_heading_level = None

    # 排版统计
    blank_count = 0

    for i, line in enumerate(lines):
        lineno = i + 1
        stripped = line.strip()
        prev_imm = lines[i - 1].strip() if i > 0 else ""  # 紧邻上一行（setext 判定用）

        # ── front matter 区间内不检查 ──
        if i < fm_end:
            continue

        # ── 围栏代码块跟踪 ──
        m_fence = RE_FENCE.match(line)
        if m_fence and not in_fence:
            in_fence = True
            fence_char = m_fence.group(2)[0]
            lang = m_fence.group(3)
            # 3.3 代码块必须标注语言
            if not lang:
                findings.append(make_finding(
                    "codeblock-language",
                    "代码块未标注语言类型",
                    line=lineno, severity="warning",
                ))
            continue
        if in_fence:
            # 闭合围栏：同行同字符、3+ 个
            if m_fence and m_fence.group(2)[0] == fence_char:
                in_fence = False
                fence_char = None
            continue

        # ── 代码块外 ──
        # 3.1 水平分割线（thematic break）
        m_theme = RE_THEMATIC.match(line)
        if m_theme:
            char = m_theme.group(2)
            is_setext = False
            # setext：- 或 = 必须紧贴在段落文本行正下方（中间不能有空行）
            if char in "-=" and prev_imm and not RE_HEADING.match(prev_imm) \
                    and not RE_THEMATIC.match(prev_imm) and not RE_FENCE.match(prev_imm):
                is_setext = True
            if not is_setext:
                findings.append(make_finding(
                    "no-horizontal-rule",
                    f"第 {lineno} 行使用水平分割线「{stripped}」，禁止用作内容分隔",
                    line=lineno, fixable=True,
                ))
            continue

        # 3.2 标题层级跳级
        m_head = RE_HEADING.match(line)
        if m_head:
            level = len(m_head.group(1))
            if prev_heading_level is not None and level > prev_heading_level + 1:
                findings.append(make_finding(
                    "heading-level-skip",
                    f"标题跳级：从 H{prev_heading_level} 直接到 H{level}",
                    line=lineno, severity="warning",
                ))
            prev_heading_level = level
            # 3.5 标题党（仅查 H1）
            if level == 1:
                title = m_head.group(0)
                hit = next((w for w in CLICKBAIT_WORDS if w in title), None)
                if hit:
                    findings.append(make_finding(
                        "clickbait-title",
                        f"标题疑似标题党（命中「{hit}」），违反 CSDN 审核红线",
                        line=lineno, severity="warning",
                    ))
            continue

        # ── 排版统计 ──
        if stripped == "":
            blank_count += 1

    # 3.6 排版混乱（无段落分隔）
    body_len = len(text)
    if body_len > 300 and blank_count == 0:
        findings.append(make_finding(
            "layout-no-paragraphs",
            "全文无空行分段，疑似排版混乱",
            line=1, severity="warning",
        ))
    return findings


def apply_fix(text: str):
    """3.7 --fix：删除水平分割线（仅 ---//***/___ 分隔线，保留 setext 与代码块内）。返回新文本与删除条数。"""
    lines = text.split("\n")
    fm_end = parse_front_matter(lines)
    in_fence = False
    fence_char = None
    out = []
    removed = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        prev_imm = lines[i - 1].strip() if i > 0 else ""
        if i < fm_end:
            out.append(line)
            continue
        m_fence = RE_FENCE.match(line)
        if m_fence and not in_fence:
            in_fence = True
            fence_char = m_fence.group(2)[0]
            out.append(line)
            continue
        if in_fence:
            if m_fence and m_fence.group(2)[0] == fence_char:
                in_fence = False
            out.append(line)
            continue
        m_theme = RE_THEMATIC.match(line)
        if m_theme:
            char = m_theme.group(2)
            is_setext = (char in "-=" and prev_imm
                         and not RE_HEADING.match(prev_imm)
                         and not RE_THEMATIC.match(prev_imm)
                         and not RE_FENCE.match(prev_imm))
            if is_setext:
                out.append(line)
            else:
                removed += 1  # 删除该分割线（连同其行）
            continue
        out.append(line)
    # 修正「长段落无标点」检测里的段首行号（重算一遍以定位）——此处仅清理多余空行
    new_text = "\n".join(out)
    # 合并连续 3+ 空行为 2 个
    new_text = re.sub(r"\n{4,}", "\n\n\n", new_text)
    return new_text, removed


def locate_paragraph_lines(text):
    """重做段落定位，返回 (段首行号, 段文本) 列表，供无标点检测精确定位。

    仅收集散文段落行，跳过表格(|)、列表(-/*/数字.)、引用(>)、标题、分割线、代码块。
    """
    lines = text.split("\n")
    fm_end = parse_front_matter(lines)
    in_fence = False
    fence_char = None
    paras = []
    buf = []
    buf_start = None
    is_table_list_quote = lambda s: (
        s.startswith("|") or re.match(r"^\s*([-*+]|\d+\.)\s", s) or s.startswith(">")
    )
    for i, line in enumerate(lines):
        lineno = i + 1
        if i < fm_end:
            continue
        m_fence = RE_FENCE.match(line)
        if m_fence and not in_fence:
            in_fence = True
            fence_char = m_fence.group(2)[0]
            continue
        if in_fence:
            if m_fence and m_fence.group(2)[0] == fence_char:
                in_fence = False
            continue
        s = line.strip()
        if not s or RE_HEADING.match(line) or RE_THEMATIC.match(line) or is_table_list_quote(s):
            if buf:
                paras.append((buf_start, buf))
                buf = []
            continue
        if not buf:
            buf_start = lineno
        buf.append(s)
    if buf:
        paras.append((buf_start, buf))
    return paras


def main():
    ap = argparse.ArgumentParser(description="L1 格式合规检查（规范性维度）")
    ap.add_argument("file", help="待校验的 markdown 文件")
    ap.add_argument("--fix", action="store_true", help="修复安全项（删水平分割线）")
    ap.add_argument("--format", choices=["json", "text"], default="json")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.is_file():
        print(json.dumps({"error": f"文件不存在: {args.file}"}, ensure_ascii=False))
        sys.exit(2)

    raw = path.read_bytes()
    findings, text = check_filename_and_encoding(path, raw)
    findings.extend(check_body(text))

    fixed_notes = []
    if args.fix:
        new_text, removed = apply_fix(text)
        if removed:
            path.write_text(new_text, encoding="utf-8")
            fixed_notes.append(f"no-horizontal-rule: 已删除 {removed} 处水平分割线")
        # 修复后重新检查（分割线应已清除）
        findings = [f for f in findings if f["rule"] != "no-horizontal-rule"]

    # 无标点段落的精确定位（check_body 不再做此检测，统一由此处产出）
    paras = locate_paragraph_lines(text)
    for start, plines in paras:
        joined = "".join(plines)
        if len(joined) >= 60 and not any(c in PUNCT for c in joined):
            findings.append(make_finding(
                "layout-no-punctuation",
                f"第 {start} 行起的段落较长且无明显标点，疑似排版混乱",
                line=start, severity="warning",
            ))

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    result = {
        "file": str(path),
        "dimension": DIMENSION,
        "findings": findings,
        "fixed": fixed_notes,
        "summary": {"errors": errors, "warnings": warnings},
    }

    if args.format == "text":
        print(f"文件: {path}")
        print(f"维度: {DIMENSION}  错误 {errors}  警告 {warnings}")
        for f in findings:
            loc = f"第 {f['line']} 行" if f["line"] else "—"
            print(f"  [{f['severity']}] {loc} {f['rule']}: {f['issue']}")
        for n in fixed_notes:
            print(f"  [fixed] {n}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
