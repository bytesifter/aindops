# -*- coding: utf-8 -*-
"""check_anchor_resolves 锚归属单测（F-210 线）。

三形态：同句 .md 引用命中 / 裸自指（本文件兜底，含同句有其他 .md 引用的回归形态）
/ 双候选皆失（报错列全部候选目标）。
"""

import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

import check_norms  # noqa: E402

import pytest  # noqa: E402


@pytest.fixture()
def norm_root(tmp_path):
    root = tmp_path
    (root / "AGENTS.md").write_text(
        "# 根\n\n## 六、体系元规则\n\n### 六.4 引用格式\n", encoding="utf-8")
    core = root / "norms" / "core"
    core.mkdir(parents=True)
    # 回归形态：同句先出现 `AGENTS.md` / `README.md` 引用，随后裸 §1.2（本文件持有）
    (core / "x.md").write_text(
        "# X\n\n## 1.2 目标\n\n"
        "扫描范围为 `norms/` 与根件（`AGENTS.md` / `README.md`）。排除见 §1.2。\n",
        encoding="utf-8")
    (core / "a.md").write_text("# A\n\n## 1.2 引用目标\n", encoding="utf-8")
    return root


def test_same_sentence_md_ref_hits(norm_root):
    a = norm_root / "norms" / "core" / "a.md"
    (a).write_text("# A\n\n## 1.2 引用目标\n\n见 `./norms/core/x.md` §1.2。\n",
                   encoding="utf-8")
    findings = []
    check_norms.check_anchor_resolves(norm_root, [a], findings)
    assert findings == []


def test_bare_self_anchor_hits_via_this_file(norm_root):
    """裸自指（同句无 .md）→ 本文件兜底命中。"""
    x = norm_root / "norms" / "core" / "x.md"
    (x).write_text("# X\n\n## 1.2 目标\n\n排除面见 §1.2。\n", encoding="utf-8")
    findings = []
    check_norms.check_anchor_resolves(norm_root, [x], findings)
    assert findings == []


def test_bare_self_anchor_hits_despite_other_md_in_sentence(norm_root):
    """回归形态（F-210 线）：同句有其他 .md 引用，§锚属本文件 → 仍命中。"""
    findings = []
    check_norms.check_anchor_resolves(
        norm_root, [norm_root / "norms" / "core" / "x.md"], findings)
    assert findings == []


def test_double_miss_reports_all_candidates(norm_root):
    """双候选皆失 → 报错且信息列全部候选目标（本文件 + 根 AGENTS.md）。"""
    x = norm_root / "norms" / "core" / "x.md"
    (x).write_text("# X\n\n见 §9.9。\n", encoding="utf-8")
    findings = []
    check_norms.check_anchor_resolves(norm_root, [x], findings)
    assert findings, "期望报错未出现"
    issue = findings[0]["issue"]
    assert "§9.9" in issue
    assert "norms/core/x.md" in issue and "AGENTS.md" in issue
    assert "均不存在" in issue
