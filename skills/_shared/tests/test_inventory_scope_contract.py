#!/usr/bin/env python3
"""盘点消费侧口径分工守卫（pytest）。

契约权威：`references/inventory-contract.md`「范围过滤与分片输出」§消费侧分工
（change `scope-aind-shard-inventory-output` D7）：

- 扫描型（`aind-worktree-audit`）：L0 采集 [禁止] 传过滤参数，全量发现能力不变；
- 处置型自跑方（`aind-env-tidy` / `aind-env-inspect`）：收窄盘点 [必须] 记 `inventory_scope`；
- 处置型消费方（`aind-feature-discard`）：候选报告带 `inventory_scope` 时 [必须] 沿用其遗漏口径。
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills"

REQUIRED_PHRASES = {
    "aind-worktree-audit": ["[禁止] 传过滤参数"],
    "aind-env-tidy": ["inventory_scope"],
    "aind-env-inspect": ["inventory_scope"],
    "aind-feature-discard": ["inventory_scope"],
}


def _body(skill: str) -> str:
    return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")


def test_consumer_scope_obligations_present():
    missing = []
    for skill, needles in REQUIRED_PHRASES.items():
        body = _body(skill)
        for needle in needles:
            if needle not in body:
                missing.append(f"{skill} 缺「{needle}」")
    assert not missing, "；".join(missing)


def test_audit_l0_collection_has_no_filter_args():
    """扫描型 L0 采集命令 [禁止] 带过滤参数（全量发现红线）。"""
    body = _body("aind-worktree-audit")
    l0 = re.search(r"\*\*L0 采集\*\*（脚本）：(.+)", body)
    assert l0, "aind-worktree-audit 未找到 L0 采集脚本行"
    assert not re.search(r"--only|--item|--since", l0.group(1)), \
        "L0 采集命令带过滤参数（[禁止]：扫描型须全量）"


def test_scoped_inventory_records_scope_alongside_source():
    """处置型自跑收窄时，`inventory_scope` 与 `inventory_source=` 同段记（遗漏口径可复核）。"""
    for skill in ("aind-env-tidy", "aind-env-inspect"):
        body = _body(skill)
        idx_scope = body.find("inventory_scope")
        idx_source = body.find("inventory_source=")
        assert idx_scope > 0 and idx_source > 0, f"{skill} 缺 inventory_scope / inventory_source 记法"
        assert abs(idx_scope - idx_source) < 1200, f"{skill} 两处记法相距过远（应同段）"
