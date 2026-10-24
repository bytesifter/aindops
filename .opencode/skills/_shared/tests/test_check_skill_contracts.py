#!/usr/bin/env python3
"""check_skill_contracts.py 单元测试（pytest）。"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_contracts as guard  # noqa: E402

POINTER_SPEC = """# and-demo Specification

## Purpose

本项目采用 `and-demo` skill。其行为标准唯一权威为 skill 内部文件 `skills/and-demo/references/`（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-demo` skill。本 spec 仅保留采用声明与指针，不复述行为规则正文。
"""

# 合规样例：frontmatter 许可集内 + 九章齐（含 flow 家族变体标题）
DEMO_SKILL = """---
name: and-demo
version: 0.1.0
description: demo
metadata:
  requires:
    bins: []
---

# and-demo

## 目标

demo

## 执行入口

demo

## 入参

demo

## 安全红线

demo

## 需要做的事（义务）

demo

## 停止（目标塌）

demo

## 标准驱动

demo

## 反触发

demo

## 与共享模块的协作边界

demo
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_root(tmp_path: Path) -> Path:
    root = tmp_path
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL)
    write(root / "openspec" / "specs" / "and-demo" / "spec.md", POINTER_SPEC)
    write(root / ".opencode" / "commands" / "and-demo.md", "demo\n")
    write(root / ".opencode" / "skills" / "and-demo" / "SKILL.md", "demo\n")
    write(
        root / "norms" / "retired-names.yaml",
        yaml.safe_dump(
            {
                "retired": [
                    {"old": "legacy-skill", "new": "and-demo", "since": "2026-10-20"}
                ],
                "allow": [],
            },
            allow_unicode=True,
        ),
    )
    return root


def setup_root(monkeypatch, tmp_path: Path) -> Path:
    root = make_root(tmp_path)
    monkeypatch.setattr(guard, "ROOT", root)
    monkeypatch.setattr(guard, "LEDGER", root / "norms" / "retired-names.yaml")
    return root


def test_clean(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    ledger = guard.load_ledger()
    assert guard.five_surface_issues() == []
    assert guard.old_name_hits(ledger) == []
    assert guard.pointer_issues() == []
    assert guard.modality_issues() == []
    assert guard.spec_alignment_issues() == []


def test_missing_chapter_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "## 反触发\n\ndemo\n\n## 与共享模块的协作边界\n\ndemo\n", ""))
    issues = guard.chapter_issues()
    flagged = "；".join(issues)
    assert "反触发" in flagged
    assert "协作边界" in flagged
    assert len(issues) == 2


def test_frontmatter_superset_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "metadata:\n", "cliHelp: \"python3 x.py\"\nmetadata:\n").replace(
        "  requires:\n    bins: []\n", "  requires:\n    bins: []\n  extra: 1\n"))
    issues = guard.frontmatter_issues()
    flagged = "；".join(issues)
    assert "cliHelp" in flagged
    assert "extra" in flagged
    assert len(issues) == 2


def test_frontmatter_distribute_allowed(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "  requires:\n    bins: []\n", "  requires:\n    bins: []\n  distribute: false\n"))
    assert guard.frontmatter_issues() == []


def test_placeholder_self_declared_exempt(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "description: demo\n", "description: 【占位·未实现】demo\n").replace(
        "metadata:\n  requires:\n    bins: []\n---\n", "---\n").replace(
        "## 执行入口\n\ndemo\n\n", ""))
    assert guard.chapter_issues() == []
    assert guard.frontmatter_issues() == []


def test_old_name_hit(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "docs" / "old.md", "this mentions legacy-skill\n")
    hits = guard.old_name_hits(guard.load_ledger())
    assert len(hits) == 1
    assert "legacy-skill" in hits[0]


def test_allow_exempts(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "docs" / "old.md", "this mentions legacy-skill\n")
    ledger = guard.load_ledger()
    ledger["allow"] = [{"path": "docs/old.md", "reason": "fixture"}]
    assert guard.old_name_hits(ledger) == []


def test_non_pointer_spec(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        "# and-demo Specification\n\n## Purpose\n\nA demo.\n\n## Requirements\n\n### Requirement: X\n\nX.\n",
    )
    issues = guard.pointer_issues()
    assert len(issues) == 2


def test_five_surface_mismatch(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-demo" / "SKILL.md",
        "---\nname: and-other\nversion: 0.1.0\ndescription: demo\n---\n",
    )
    issues = guard.five_surface_issues()
    assert any("name=and-other" in issue for issue in issues)


def test_placeholder_skipped(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-version-release" / "SKILL.md",
        "---\nname: and-version-release\nversion: 0.0.0\ndescription: placeholder\n---\n",
    )
    write(root / ".opencode" / "commands" / "and-version-release.md", "placeholder\n")
    write(root / ".opencode" / "skills" / "and-version-release" / "SKILL.md", "placeholder\n")
    issues = guard.five_surface_issues() + guard.pointer_issues()
    assert not any("and-version-release" in issue for issue in issues)


CONTRACT_SPEC = """# and-demo Specification

## Purpose

本项目采用 `and-demo` skill。其行为标准唯一权威为 skill 内部文件（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

{align_line}

## Requirements

### Requirement: 行为标准权威指针

本 spec 仅保留采用声明与指针，不复述行为规则正文。

### Requirement: 执行门禁

入口不符即停。
"""


def contract_spec(align_line: str) -> str:
    return CONTRACT_SPEC.format(align_line=align_line)


def test_modality_md_hit(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-demo" / "references" / "std.md",
        "调用方 SHALL 停下报告。\n",
    )
    issues = guard.modality_issues()
    assert len(issues) == 1
    assert "SHALL" in issues[0]


def test_modality_md_code_span_and_fence_exempt(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-demo" / "references" / "std.md",
        "提及 `SHALL` 词表本身不算；\n\n"
        "```text\n"
        "MUST inside fence\n"
        "```\n",
    )
    assert guard.modality_issues() == []


def test_modality_py_hit_and_tests_exempt(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "_shared" / "worktree_x.py",
        '"""docstring\n\n    调用方 SHALL 停下报告。\n"""\n',
    )
    write(
        root / "skills" / "_shared" / "tests" / "check_x.py",
        'RE = ("SHALL", "MUST")  # 守卫脚本自指，豁免\n',
    )
    issues = guard.modality_issues()
    assert len(issues) == 1
    assert "worktree_x.py" in issues[0]


def test_alignment_missing_reported(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        contract_spec(align_line=""),
    )
    issues = guard.spec_alignment_issues()
    assert len(issues) == 1
    assert "缺「对齐版本:」行" in issues[0]


def test_alignment_equal_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        contract_spec(align_line="对齐版本: 0.1.0"),
    )
    assert guard.spec_alignment_issues() == []


def test_alignment_mismatch_reported(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        contract_spec(align_line="对齐版本: 9.9.9"),
    )
    issues = guard.spec_alignment_issues()
    assert len(issues) == 1
    assert "9.9.9" in issues[0] and "0.1.0" in issues[0]


def test_pointer_spec_without_line_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "openspec" / "specs" / "and-demo" / "spec.md", POINTER_SPEC)
    assert guard.spec_alignment_issues() == []


def test_placeholder_spec_skipped(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "openspec" / "specs" / "and-version-release" / "spec.md", POINTER_SPEC.replace("and-demo", "and-version-release"))
    assert not any(
        "and-version-release" in issue for issue in guard.spec_alignment_issues()
    )
