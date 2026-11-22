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

SAFETY = ROOT / "skills/_shared/references/safety-redlines.md"
RECLAIM = ROOT / "skills/_shared/references/reclaim-contract.md"
DISCARD = ROOT / "skills/and-feature-discard/references/discard-standards.md"


def test_safety_criterion_one_generator_exception():
    """F-64：判据① 增工具生成忽略物例外（白名单 + 三条前提 + 反例不入）。"""
    text = SAFETY.read_text(encoding="utf-8")
    assert "判据① 例外" in text and "工具生成忽略物" in text
    whitelist_line = next(ln for ln in text.splitlines() if "目录形态白名单" in ln)
    allowed_part = whitelist_line.split("内的文件")[0]
    for allowed in ("node_modules/", "__pycache__/", ".pytest_cache/", ".ruff_cache/", ".mypy_cache/"):
        assert allowed in allowed_part, allowed
    for denied in ("temp/", "runs/", "build/", "dist/"):
        assert denied not in allowed_part, denied
    assert "git check-ignore" in text and "git ls-files" in text
    assert "`git clean -x`" in text  # 旧禁令仍在（例外不放松清理手段）


def test_reclaim_tier_requires_restorable_and_tree_exit():
    """F-38：乙档定义加「可还原」前置；判据树③ 增逐对象授权出口。"""
    text = RECLAIM.read_text(encoding="utf-8")
    assert "已合并载体残留（**且判据① 全部满足**" in text
    assert "含不可还原内容者不适用本档" in text and "path=authorized" in text
    tree = text[text.index("## 五、判据树"):]
    assert "逐对象授权" in tree and "通道 3" in tree
    assert "保留 + 记原因（先还原，[禁止] force）" in tree
    dtext = DISCARD.read_text(encoding="utf-8")
    assert "乙档 = 已合并且内容可还原" in dtext
    assert "含不可还原未跟踪 / 忽略件者不适用乙档" in dtext
    assert "降为**逐对象授权**" in dtext


def test_discard_drill_section_closed_sets():
    """F-65 / 9.2：演练判据固定四态 + path / proof 闭集，且执行归准入后 discard。"""
    dtext = DISCARD.read_text(encoding="utf-8")
    assert "## 九、通道分流演练" in dtext
    drill = dtext[dtext.index("## 九、通道分流演练"):]
    for state in ("已回收", "已不存在", "不应删（附因）", "失败"):
        assert state in drill, state
    for value in ("clean", "whitelist", "authorized", "same-path-equal", "blob-reachable", "null"):
        assert value in drill, value
    assert "reclaim-contract.md` §三" in drill
    assert "真实删除归准入后的本 skill" in drill
    assert "各 ≥1" in drill


# ---- closeout-evidence-chain：T2 序列隔离 + 节号唯一（D3）-----------------------------


def test_admit_t2_sequence_has_env_isolation():
    """T2 §8.3 序列在 unit 之前要求环境隔离（down + 竞争环境标注）。"""
    text = ADMIT.read_text(encoding="utf-8")
    sequence = text.split("### 8.3 序列", 1)[1].split("###", 1)[0]
    assert "环境隔离" in sequence
    assert "`down`" in sequence
    assert "竞争环境" in sequence


def test_admit_section_numbers_unique():
    """同文件不得出现重号小节（F-63 / F-101 顺手修）。"""
    _, heads = _headings(ADMIT)
    numbered = [h for h in heads if re.match(r"^8\.\d", h)]
    assert len(numbered) == len(set(numbered)), f"重号小节：{numbered}"


# ---- closeout-evidence-chain：准出前置新增三门 + static 批次（D1/D2/D4）----------------


def test_qualify_gates_include_evidence_chain_items():
    """准出前置表含 C 表 / 报告体例 / 收证集合三门，且点名两个检查器。"""
    text = QUALIFY.read_text(encoding="utf-8")
    gates = text.split("## 三、前置门禁", 1)[1].split("## 四", 1)[0]
    for label in ("C 表闭集", "报告体例", "收证集合相等"):
        assert label in gates, label
    assert "check_lifecycle_object_list.py" in gates
    assert "check_report_schema.py" in gates


def test_qualify_static_batch_reclaim():
    """§7.1 明文含 static / checks 批次收证义务。"""
    text = QUALIFY.read_text(encoding="utf-8")
    section = text.split("### 7.1", 1)[1].split("## 八", 1)[0]
    assert "static" in section and "checks" in section

def test_qualify_gate_copy_sync_result():
    """准出前置含「副本同步结果」门并点名 checker（change make-copy-sync-visible D2）。"""
    text = QUALIFY.read_text(encoding="utf-8")
    gates = text.split("## 三、前置门禁", 1)[1].split("## 四", 1)[0]
    assert "副本同步结果" in gates
    assert "check_skill_copy_sync.py" in gates