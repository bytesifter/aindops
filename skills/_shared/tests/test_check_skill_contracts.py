#!/usr/bin/env python3
"""check_skill_contracts.py 单元测试（pytest）。"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_contracts as guard  # noqa: E402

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

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |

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
    assert guard.four_surface_issues() == []
    assert guard.old_name_hits(ledger) == []
    assert guard.modality_issues() == []
    assert guard.mode_issues() == []


def test_missing_mode_table_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：\n\n"
        "| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |\n"
        "|------|------|----|------|------|----|------|\n"
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |\n\n", ""))
    issues = guard.mode_issues()
    assert any("缺「模式」表" in item for item in issues)


def test_capability_with_gate_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 能力 | 交付 | execute | — | demo | — |"))
    issues = guard.mode_issues()
    assert any("能力不应有终态或门" in item for item in issues)


def test_invalid_line_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 未知 | execute→gate | 已就绪 | demo | — |"))
    issues = guard.mode_issues()
    assert any("线非法" in item for item in issues)


def test_invalid_path_token_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 交付 | execute→unknown | 已就绪 | demo | — |"))
    issues = guard.mode_issues()
    assert any("路径 token 非法" in item for item in issues)


def test_invalid_contract_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | foo |"))
    issues = guard.mode_issues()
    assert any("契约非法" in item for item in issues)


def test_skill_type_label_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "and-demo" / "SKILL.md", DEMO_SKILL.replace(
        "## 目标\n\ndemo\n", "## 目标\n\n流程类\n"))
    issues = guard.mode_issues()
    assert any("skill 级类型标签" in item for item in issues)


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


def test_four_surface_mismatch(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-demo" / "SKILL.md",
        "---\nname: and-other\nversion: 0.1.0\ndescription: demo\n---\n",
    )
    issues = guard.four_surface_issues()
    assert any("name=and-other" in issue for issue in issues)


def test_four_surface_ignores_spec_dir(monkeypatch, tmp_path):
    """specs 机制退役回归：spec 目录存在与否不再进四面检查。"""
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "and-demo" / "spec.md",
        "# and-demo Specification\n\n## Purpose\n\nA demo.\n",
    )
    write(root / "openspec" / "specs" / "and-orphan" / "spec.md", "x\n")
    assert guard.four_surface_issues() == []


def test_placeholder_skipped(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "and-version-release" / "SKILL.md",
        "---\nname: and-version-release\nversion: 0.0.0\ndescription: placeholder\n---\n",
    )
    write(root / ".opencode" / "commands" / "and-version-release.md", "placeholder\n")
    write(root / ".opencode" / "skills" / "and-version-release" / "SKILL.md", "placeholder\n")
    issues = guard.four_surface_issues()
    assert not any("and-version-release" in issue for issue in issues)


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


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "and-demo" / "SKILL.md", "demo\n")
    # dsh 无命令面：不产生「缺 command」项；副本存在即满足 I1
    assert guard.four_surface_issues() == []


def test_dsh_face_without_copy_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    (root / ".dsh").mkdir()
    issues = guard.four_surface_issues()
    assert any(".dsh" in item and "缺副本" in item for item in issues)


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "and-demo" / "SKILL.md", "demo\n")
    # dsh 无命令面：不产生「缺 command」项；副本存在即满足 I1
    assert guard.four_surface_issues() == []


def test_dsh_face_without_copy_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    (root / ".dsh").mkdir()
    issues = guard.four_surface_issues()
    assert any(".dsh" in item and "缺副本" in item for item in issues)


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "and-demo" / "SKILL.md", "demo\n")
    # dsh 无命令面：不产生「缺 command」项；副本存在即满足 I1
    assert guard.four_surface_issues() == []


def test_dsh_face_without_copy_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    (root / ".dsh").mkdir()
    issues = guard.four_surface_issues()
    assert any(".dsh" in item and "缺副本" in item for item in issues)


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
