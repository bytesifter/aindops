#!/usr/bin/env python3
"""两份收口标准「只含编排」一致性断言（change refactor-closeout-standards 2.4）。

守的纪律（`norms/AGENTS-skill.md` §四）：skill 标准 [禁止] 复述规范正文，只写编排与指针。

断言：
  C1 两份标准各有五类编排章（入口 / 步骤 / 停止 / 报告 / profile）
  C2 判据正文特征 0 命中：四态账四词齐全、三件套字段清单连排、G3 逐层表行
  C3 关键指针存在且**可达**（路径存在 + `§x.y` / `§汉字` 锚在目标文件命中）
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
QUALIFY = ROOT / "skills/and-feature-qualify/references/verify-standards.md"
ADMIT = ROOT / "skills/and-feature-admit/references/integration-standards.md"

STANDARDS = {"qualify": QUALIFY, "admit": ADMIT}

# C1：五类编排章（按概念匹配标题，允许变体）
REQUIRED_CONCEPTS = {
    "入口": ("执行入口", "入口"),
    "步骤": ("闭环", "步骤", "序列", "合并"),
    "停止": ("停止纪律", "停止"),
    "报告": ("报告要求", "报告"),
    "档位": ("档位", "profile"),
}

# C2：判据正文的强特征（出现即视为复述）
FORBIDDEN_PATTERNS = (
    # 四态账四词同时出现 = 复述 reclaim-contract §三
    ("四态账四词", r"已回收.{0,200}已不存在.{0,200}不应删"),
    # 三件套四字段清单连排 = 复述 AGENTS-docs §1.8 字段清单
    ("三件套字段清单", r"requirements\.md.{0,80}design\.md.{0,80}test-plan\.md"),
    # G3 逐层表行（证据状态 × stance 表）
    ("G3 逐层表", r"证据齐备且.{0,60}carrier 与声明一致"),
)

ANCHOR_RE = re.compile(r"`((?:\.\./)+[A-Za-z0-9_./-]+\.md)`\s*(§([A-Za-z0-9.]+|\S+?))?")
JOINED_ANCHOR_RE = re.compile(r"`((?:\.\./)+[A-Za-z0-9_./-]+\.md)`\s*§([0-9.]+|[\u4e00-\u9fff]+)")


def _headings(path):
    text = path.read_text(encoding="utf-8")
    return text, [ln.lstrip("# ").strip() for ln in text.splitlines() if ln.startswith("#")]


def test_two_standards_have_orchestration_chapters():
    for name, path in STANDARDS.items():
        text, heads = _headings(path)
        for concept, patterns in REQUIRED_CONCEPTS.items():
            hit = any(any(p in h for p in patterns) for h in heads)
            assert hit, f"{name}: 缺「{concept}」类编排章（标题={heads}）"


def test_two_standards_do_not_restate_rubrics():
    for name, path in STANDARDS.items():
        text = path.read_text(encoding="utf-8")
        for label, pat in FORBIDDEN_PATTERNS:
            assert not re.search(pat, text, re.S), f"{name}: 出现判据正文复述特征「{label}」"


def _anchor_exists(target: Path, anchor: str) -> bool:
    if not target.is_file():
        return False
    for ln in target.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("#"):
            continue
        title = ln.lstrip("# ").strip()
        if anchor.isdigit() or re.fullmatch(r"[0-9.]+", anchor):
            # 数字锚：标题含 `1.8` / `10.1` 形态
            if re.search(re.escape(anchor) + r"[\s、.]", title) or title.startswith(anchor):
                return True
        else:
            # 汉字锚：`二` -> 标题含 `二、`
            if anchor in title:
                return True
    return False


def test_two_standards_pointers_reachable():
    checked = 0
    for name, path in STANDARDS.items():
        text = path.read_text(encoding="utf-8")
        for m in JOINED_ANCHOR_RE.finditer(text):
            rel, anchor = m.group(1), m.group(2)
            target = (path.parent / rel).resolve()
            assert target.is_file(), f"{name}: 指针路径不存在 {rel}"
            assert _anchor_exists(target, anchor), f"{name}: {rel.name} 缺锚 §{anchor}"
            checked += 1
    assert checked >= 8, f"可达指针命中过少（{checked}），疑似指针写法漂移"
