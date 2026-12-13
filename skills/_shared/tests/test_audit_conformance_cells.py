#!/usr/bin/env python3
"""审计矩阵三维度守卫（change add-audit-conformance-dimension + add-meta-rule-content-boundary）。

判据（AGENTS-audit.md §三 v2.2 维度模型 + §六.11 登记簿迁出）：
① 迁移完整性——既有 29 格编号（N1–N8 / D1–D3 / I1–I4 / U1–U3 / C1–C11 无 C8 / BC1）
   与新增 X1–X7 在登记簿（references/cells.md）三维度段中恰出现一次，且各归其维；
   norm 侧无行表残留、登记簿指针在场；
② 口径一致——§3.1 维度闭集（树模型 / 符合性 / 规范体系自洽）与 SKILL.md 点名清单一致；
③ 引擎存在——登记簿引擎列引用的 .py 脚本在仓内存在；
④ 列闭集——登记簿行表列头恰为「编号 / 锚 / 引擎 / 状态」；
⑤ 报告纪律单权威——`dev-notes/analysis` 在 AGENTS-audit.md 零命中；
⑥ §六.11 立法在场——AGENTS.md 含「11. 规范与能力的内容边界」且单一权威家族行含 §六.11。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import repo_root  # noqa: E402

REPO = repo_root.resolve(Path(__file__).resolve().parents[1])
NORM = REPO / "norms" / "core" / "AGENTS-audit.md"
SKILL = REPO / "skills" / "aind-project-audit" / "SKILL.md"
CELLS = REPO / "skills" / "aind-project-audit" / "references" / "cells.md"
CONSTITUTION = REPO / "AGENTS.md"

EXISTING_IDS = (
    {f"N{i}" for i in range(1, 9)}
    | {f"D{i}" for i in range(1, 4)}
    | {f"I{i}" for i in range(1, 5)}
    | {f"U{i}" for i in range(1, 4)}
    | {"C1", "C2", "C3", "C4", "C5", "C6", "C7", "C9", "C10", "C11", "BC1"}
)
NEW_IDS = {f"X{i}" for i in range(1, 8)}
REQUIRED = EXISTING_IDS | NEW_IDS

DIM1_MARK = "## 维度①"
DIM2_MARK = "## 维度②"
DIM3_MARK = "## 维度③"
DIM_NAMES = ["树模型", "符合性", "规范体系自洽"]
ROW_ID = re.compile(r"^\|\s*((?:N|D|I|U|C|X)\d+|BC1)\s*\|", re.MULTILINE)
PY_TOKEN = re.compile(r"([A-Za-z_\-]+\.py)")
ENGINE_ROOTS = ("skills/_shared/tests", "skills/aind-project-audit/scripts")
COL_HEADER = "| 编号 | 锚 | 引擎 | 状态 |"


def _cells_sections(text: str):
    """按登记簿维度小节切三段；缺任一小节即断言失败（登记簿未建 = 红）。"""
    marks = [text.find(m) for m in (DIM1_MARK, DIM2_MARK, DIM3_MARK)]
    assert all(m >= 0 for m in marks), (
        "cells.md 缺三维度小节（## 维度①/②/③）——登记簿未迁出"
    )
    return text[marks[0]:marks[1]], text[marks[1]:marks[2]], text[marks[2]:]


def _ids(block: str) -> set:
    return set(ROW_ID.findall(block))


def _norm_text() -> str:
    assert NORM.is_file(), f"规范文件缺失：{NORM}"
    return NORM.read_text(encoding="utf-8")


def _cells_text() -> str:
    assert CELLS.is_file(), f"登记簿缺失：{CELLS}"
    return CELLS.read_text(encoding="utf-8")


def test_migration_complete_and_dimension_membership():
    """① 29 格 + X1–X7 在登记簿恰出现一次且各归其维；norm 无行表残留、指针在场。"""
    cells = _cells_text()
    d1, d2, d3 = _cells_sections(cells)
    all_ids = _ids(d1) | _ids(d2) | _ids(d3)
    assert REQUIRED <= all_ids, f"缺格：{sorted(REQUIRED - all_ids)}"
    counts = {}
    for m in ROW_ID.finditer(cells):
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    over = {k: v for k, v in counts.items() if v > 1}
    assert not over, f"重号格（应恰出现一次）：{over}"
    missing1 = {"C4", "BC1"} - _ids(d1)
    assert not missing1, f"维度①缺行：{sorted(missing1)}"
    stray_in_1 = _ids(d1) - {"C4", "BC1"}
    assert not stray_in_1, f"维度①出现非本维行：{sorted(stray_in_1)}"
    need3 = {f"N{i}" for i in range(1, 9)} | {"C3", "C5", "C7", "C11"}
    missing3 = need3 - _ids(d3)
    assert not missing3, f"维度③缺行：{sorted(missing3)}"
    need2 = (
        {f"D{i}" for i in range(1, 4)}
        | {f"I{i}" for i in range(1, 5)}
        | {f"U{i}" for i in range(1, 4)}
        | {"C1", "C2", "C6", "C9", "C10"}
        | NEW_IDS
    )
    missing2 = need2 - _ids(d2)
    assert not missing2, f"维度②缺行：{sorted(missing2)}"
    # norm 侧：行表迁出（零残留）+ 登记簿指针在场
    norm = _norm_text()
    residue = ROW_ID.findall(norm)
    assert not residue, f"AGENTS-audit.md 仍有行表残留：{sorted(set(residue))}"
    assert "references/cells.md" in norm, "AGENTS-audit.md 缺登记簿指针（§3.2）"


def test_dimension_closed_set_matches_skill():
    """② §3.1 维度闭集与 SKILL.md 点名清单一致。"""
    text = _norm_text()
    m = re.search(r"维度闭集[：:]\s*(.+)", text)
    assert m, "AGENTS-audit.md 缺「维度闭集」声明行"
    names = [n.strip() for n in re.split(r"[、/]", m.group(1)) if n.strip()]
    assert names == DIM_NAMES, f"维度闭集异常：{names}"
    skill = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    absent = [n for n in names if n not in skill]
    assert not absent, f"SKILL.md 点名清单缺维度名：{absent}"


def test_engine_scripts_exist():
    """③ 登记簿引擎列引用的 .py 脚本在仓内存在。"""
    cells = _cells_text()
    d1, d2, d3 = _cells_sections(cells)
    missing = []
    for name in PY_TOKEN.findall(d1 + d2 + d3):
        if not any((REPO / root / name).is_file() for root in ENGINE_ROOTS):
            missing.append(name)
    assert not missing, f"引擎脚本不存在：{missing}"


def test_registry_columns_slim():
    """④ 登记簿行表列头恰为四列（防列膨胀回潮，design D11）。"""
    cells = _cells_text()
    d1, d2, d3 = _cells_sections(cells)
    for name, block in (("维度①", d1), ("维度②", d2), ("维度③", d3)):
        headers = [ln.strip() for ln in block.splitlines() if ln.lstrip().startswith("| 编号")]
        assert headers, f"{name} 无行表列头"
        bad = [h for h in headers if h != COL_HEADER]
        assert not bad, f"{name} 列头偏离登记簿四列：{bad}"


def test_report_discipline_single_authority():
    """⑤ 报告落点唯一权威在 run-standards：AGENTS-audit.md 零命中（design D12）。"""
    text = _norm_text()
    assert "dev-notes/analysis" not in text, "报告落点仍留在 norm（唯一权威 = audit-run-standards §五）"


def test_meta_rule_eleven_legislated():
    """⑥ AGENTS.md §六.11 宿主内容边界已立法并归族（design D10）。"""
    assert CONSTITUTION.is_file(), f"宪法缺失：{CONSTITUTION}"
    text = CONSTITUTION.read_text(encoding="utf-8")
    assert "11. **规范与能力的内容边界**" in text, "AGENTS.md §六.11 未立法"
    family = [ln for ln in text.splitlines() if ln.startswith("| 单一权威")]
    assert family and "§六.11" in family[0], "§六.11 未归族（单一权威家族行缺）"
