#!/usr/bin/env python3
"""验证流水线契约检查器单测（pytest）。

TDD 顺序：先让契约结构 / 步骤覆盖为绿，skill 侧与引用声明为红；随后在
qualify / admit / 规范 / 引用声明任务中逐项转绿。
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_verification_pipeline as c  # noqa: E402

CHECK = Path(__file__).resolve().parent / "check_verification_pipeline.py"


def test_contract_structure():
    assert c.check_contract() == []


def test_qualify_cites_contract():
    for path in (c.QUALIFY_STD, c.QUALIFY_SKILL):
        assert "verification-pipeline.md" in c.read(path), f"{path} 未引用契约"


def test_qualify_no_build_before_unit():
    assert not c.contains_ordered(c.read(c.QUALIFY_STD), c.QUALIFY_OLD_ORDER)


def test_admit_cites_contract():
    for path in (c.ADMIT_STD, c.ADMIT_SKILL):
        assert "verification-pipeline.md" in c.read(path), f"{path} 未引用契约"


def test_admit_no_old_order():
    text = c.read(c.ADMIT_STD)
    for old in c.ADMIT_OLD_ORDER:
        assert old not in text, f"admit 仍保留旧顺序句：{old}"


def test_admit_profile_renamed():
    text = c.read(c.ADMIT_STD)
    assert c.ADMIT_PROFILE_HEADER not in text
    assert "unit-only" in text
    assert c.ADMIT_PROFILE_NOTE not in text
    assert c.ADMIT_SKILL_SMOKE not in c.read(c.ADMIT_SKILL)


def test_deploy_layers_covered():
    assert c.check_deploy_layers() == []


def test_deploy_order_clause_removed():
    assert c.check_deploy_order() == []


def test_norm_refs_resolve_and_declared():
    assert c.check_norm_refs() == []


def test_pair_anchor_refs_compound_line_boundary():
    # 复合行（两次发难的触发形态，design D1）：norm 引用锚照常认领，非 norms 路径后的锚不再被误绑
    line = (
        "判据见 `./norms/core/AGENTS-docs.md` §1.8「迭代三件套齐备与对齐」：机械面由 "
        "`../_shared/worktree_merge_check.py` 判定；报告落点见 `references/verify-standards.md` §八。"
    )
    assert c.pair_anchor_refs(line) == [
        ("./norms/core/AGENTS-docs.md", "1.8"),
        (None, "八"),
    ]


def test_pair_anchor_refs_simple_line_unchanged():
    # 单引用行：认领行为与旧语义一致（design D4）
    line = "齐备与对齐判据唯一权威：`./norms/core/AGENTS-docs.md` §1.8。"
    assert c.pair_anchor_refs(line) == [("./norms/core/AGENTS-docs.md", "1.8")]


def test_pair_anchor_refs_nearest_ref_wins():
    # 多引用行：各锚取最近认领者（旧语义保留）
    line = "证据判据 `./norms/flow/AGENTS-test-flow.md` §1.2；部署判据 `./norms/flow/AGENTS-deploy.md` §九。"
    assert c.pair_anchor_refs(line) == [
        ("./norms/flow/AGENTS-test-flow.md", "1.2"),
        ("./norms/flow/AGENTS-deploy.md", "九"),
    ]


def test_pair_anchor_refs_anchor_before_any_token_unclaimed():
    # 锚点先于一切路径 token：无认领者，跳过（旧语义保留）
    line = "§1.8 的判据见 `./norms/core/AGENTS-docs.md`。"
    assert c.pair_anchor_refs(line) == [(None, "1.8")]


def test_pair_anchor_refs_non_norm_path_alone_unclaimed():
    # 非 norms 路径单独成行：锚不在判据⑤校验范围，返回 None（design D1）
    line = "报告落点见 `references/verify-standards.md` §八。"
    assert c.pair_anchor_refs(line) == [(None, "八")]


def test_pair_anchor_refs_claimed_missing_anchor_returns_ref():
    # 真阳性保留（design D4）：认领成功即返回 ref，walker 照旧校验锚存在性（缺失仍产出 hit）
    line = "判据 `./norms/core/AGENTS-docs.md` §9.9。"
    assert c.pair_anchor_refs(line) == [("./norms/core/AGENTS-docs.md", "9.9")]


def test_checker_exit_zero():
    proc = subprocess.run(
        [sys.executable, str(CHECK)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, f"检查器非零退出：\n{proc.stdout}\n{proc.stderr}"
