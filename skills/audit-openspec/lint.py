#!/usr/bin/env python3
"""audit-openspec L1 上游引用完整性检查器

确定性检查 openspec change 的 proposal.md 是否沿细化链引用三层上游：
  ① 愿景/路线图（roadmap + 任务 ID）
  ② 架构文档（docs/*-architecture.md 对应章节）
  ③ 技术方案（docs/technical/<topic>/，升级类必须）

判定原则：以 **实际存在的上游文件锚点** 为准——proposal 中引用的路径必须是
仓库中真实存在的对应文件，而非仅概念性提及（如只出现「架构文档」「docs/*-architecture.md」
通配符或 `<topic>` 占位符不算引用，它们是规范描述而非锚点）。

规则源自：openspec/changes/add-doc-lifecycle-flow 的 specs：
  - openspec-upstream-audit：proposal 引用完整性、缺失层显式标注
  - doc-lifecycle-flow：细化链、技术方案为升级类必须层
纯标准库实现，无外部依赖。

用法:
    python lint.py <change-dir>                  # 检查，输出 JSON
    python lint.py <change-dir> --format text    # 文本格式输出

输入 <change-dir> 为 change 根目录（须含 proposal.md）。输出 JSON 字段名英文，问题描述值中文。
"""

import sys
import json
import re
import argparse
from pathlib import Path

# 上游锚点路径提取：docs/ 或 roadmap 下的 .md 路径（去掉通配符/占位符后须存在）
RE_PATH = re.compile(r"(?:docs|roadmap)[\w./-]*\.md")

# 缺失层显式声明（须是 change 对自身的声明，而非规范描述）
ABSENT_PATTERNS = [
    r"本(?:change|变更).{0,16}(?:不存在|缺位|无(?:对应)?(?:愿景|架构|技术方案))",
    r"(?:愿景层|架构层|技术方案层).{0,8}不存在",
]


def make_finding(layer, label, issue, severity="error"):
    """构造一条检查结果。"""
    return {
        "layer": layer,
        "rule": f"upstream-{layer}-ref",
        "severity": severity,
        "issue": issue,
    }


def find_proposal(change_dir: Path):
    """定位 proposal.md（change 根目录）。"""
    candidates = [change_dir / "proposal.md"]
    for c in candidates:
        if c.is_file():
            return c
    return None


def find_repo_root(proposal: Path):
    """从 proposal 路径反推仓库根：openspec/changes/<name>/proposal.md 的 parents[3]。"""
    return proposal.parents[3]


def classify_anchor(anchor: str):
    """按路径特征归类上游层。"""
    if "roadmap" in anchor.lower():
        return "vision"
    if "architecture" in anchor.lower():
        return "architecture"
    if "technical" in anchor.lower():
        return "technical"
    return None


def collect_anchors(text: str, repo_root: Path):
    """收集 proposal 中引用的、且仓库中真实存在的上游文件锚点。"""
    anchors = []
    seen = set()
    for m in RE_PATH.finditer(text):
        p = m.group(0).strip(".,;:，。；：")
        if "*" in p or "<" in p or ">" in p:
            continue
        full = repo_root / p
        if full.is_file() and p not in seen:
            seen.add(p)
            anchors.append(p)
    return anchors


def check_proposal(text: str, repo_root: Path):
    """逐层检查三层上游锚点 + 缺失层声明。"""
    anchors = collect_anchors(text, repo_root)
    anchored_layers = {classify_anchor(a) for a in anchors} - {None}

    findings = []
    layers = [
        ("vision", "愿景层"),
        ("architecture", "架构层"),
        ("technical", "技术方案层"),
    ]
    for layer, label in layers:
        if layer in anchored_layers:
            ref = next(a for a in anchors if classify_anchor(a) == layer)
            findings.append(make_finding(
                layer, label,
                f"{label}已引用上游锚点「{ref}」",
                severity="ok",
            ))
            continue
        absent_declared = any(re.search(p, text, re.I) for p in ABSENT_PATTERNS)
        if absent_declared:
            findings.append(make_finding(
                layer, label,
                f"{label}引用缺失，但 proposal 已显式声明缺位（声明缺位但已说明）",
                severity="warning",
            ))
        else:
            findings.append(make_finding(
                layer, label,
                f"{label}引用缺失，且未声明该层不存在——判存在性缺失",
            ))
    return findings, anchors


def main():
    ap = argparse.ArgumentParser(description="L1 上游引用完整性检查（存在性维度）")
    ap.add_argument("change_dir", help="待审计的 openspec change 目录（须含 proposal.md）")
    ap.add_argument("--format", choices=["json", "text"], default="json")
    args = ap.parse_args()

    path = Path(args.change_dir)
    proposal = find_proposal(path)
    if proposal is None:
        result = {
            "error": f"未找到 proposal.md（在 {path}）",
            "summary": {"errors": 1, "warnings": 0},
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(2)

    repo_root = find_repo_root(proposal)
    text = proposal.read_text(encoding="utf-8")
    findings, anchors = check_proposal(text, repo_root)

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    result = {
        "file": str(proposal),
        "repo_root": str(repo_root),
        "anchors": anchors,
        "findings": findings,
        "summary": {"errors": errors, "warnings": warnings},
    }

    if args.format == "text":
        print(f"proposal: {proposal}")
        print(f"锚点: {anchors or '无'}")
        print(f"错误 {errors}  警告 {warnings}")
        for f in findings:
            print(f"  [{f['severity']}] {f['layer']}: {f['issue']}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
