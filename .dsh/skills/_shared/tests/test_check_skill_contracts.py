#!/usr/bin/env python3
"""check_skill_contracts.py 单元测试（pytest）。"""
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_contracts as guard  # noqa: E402

# 合规样例：frontmatter 许可集内 + 九章齐（含 flow 家族变体标题）
DEMO_SKILL = """---
name: aind-demo
version: 0.1.0
description: demo
metadata:
  requires:
    bins: []
---

# aind-demo

## 目标

demo

## 执行入口

demo

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `--scope` | 可选 | `—` | 枚举(全量/点名) | 不适用（无引擎消费面） | 取声明默认 |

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
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL)
    write(root / ".opencode" / "commands" / "aind-demo.md", "demo\n")
    write(root / ".opencode" / "skills" / "aind-demo" / "SKILL.md", "demo\n")
    write(
        root / "norms" / "retired-names.yaml",
        yaml.safe_dump(
            {
                "retired": [
                    {"old": "legacy-skill", "new": "aind-demo", "since": "2026-10-20"}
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
    assert guard.retired_ledger_structure_issues() == []
    assert guard.modality_issues() == []
    assert guard.mode_issues() == []


def test_retired_ledger_duplicate_keys_flagged(tmp_path):
    """F-197：retired 项重复 new 键必须报结构损伤，不能静默取末值。"""
    path = tmp_path / "retired-names.yaml"
    path.write_text(
        "retired:\n"
        "  - old: legacy-skill\n"
        "    new: legacy-target\n"
        "    new: legacy-other\n"
        "    since: 2026-10-17\n"
        "allow: []\n",
        encoding="utf-8",
    )
    issues = guard.retired_ledger_structure_issues(path)
    assert any("重复键" in issue and "new" in issue for issue in issues), issues


def test_retired_ledger_missing_new_flagged(tmp_path):
    path = tmp_path / "retired-names.yaml"
    path.write_text(
        "retired:\n  - old: legacy-orphan\n    since: 2026-10-17\nallow: []\n",
        encoding="utf-8",
    )
    issues = guard.retired_ledger_structure_issues(path)
    assert any("缺 `new` 键" in issue for issue in issues), issues


def test_missing_mode_table_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "**模式**（`profile` / `action` 选择）：\n\n"
        "| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |\n"
        "|------|------|----|------|------|----|------|\n"
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |\n\n", ""))
    issues = guard.mode_issues()
    assert any("缺「模式」表" in item for item in issues)


def test_capability_with_gate_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 能力 | 交付 | execute | — | demo | — |"))
    issues = guard.mode_issues()
    assert any("能力不应有终态或门" in item for item in issues)


def test_invalid_line_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 未知 | execute→gate | 已就绪 | demo | — |"))
    issues = guard.mode_issues()
    assert any("线非法" in item for item in issues)


def test_invalid_path_token_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 交付 | execute→unknown | 已就绪 | demo | — |"))
    issues = guard.mode_issues()
    assert any("路径 token 非法" in item for item in issues)


def test_invalid_contract_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | — |",
        "| `demo` | 流程 | 交付 | execute→gate | 已就绪 | demo | foo |"))
    issues = guard.mode_issues()
    assert any("契约非法" in item for item in issues)


def test_skill_type_label_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "## 目标\n\ndemo\n", "## 目标\n\n流程类\n"))
    issues = guard.mode_issues()
    assert any("skill 级类型标签" in item for item in issues)


def test_missing_chapter_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "## 反触发\n\ndemo\n\n## 与共享模块的协作边界\n\ndemo\n", ""))
    issues = guard.chapter_issues()
    flagged = "；".join(issues)
    assert "反触发" in flagged
    assert "协作边界" in flagged
    assert len(issues) == 2


def test_frontmatter_superset_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "metadata:\n", "cliHelp: \"python3 x.py\"\nmetadata:\n").replace(
        "  requires:\n    bins: []\n", "  requires:\n    bins: []\n  extra: 1\n"))
    issues = guard.frontmatter_issues()
    flagged = "；".join(issues)
    assert "cliHelp" in flagged
    assert "extra" in flagged
    assert len(issues) == 2


def test_frontmatter_distribute_allowed(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
        "  requires:\n    bins: []\n", "  requires:\n    bins: []\n  distribute: false\n"))
    assert guard.frontmatter_issues() == []


def test_placeholder_self_declared_exempt(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md", DEMO_SKILL.replace(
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
        root / "skills" / "aind-demo" / "SKILL.md",
        "---\nname: aind-other\nversion: 0.1.0\ndescription: demo\n---\n",
    )
    issues = guard.four_surface_issues()
    assert any("name=aind-other" in issue for issue in issues)


def test_four_surface_ignores_spec_dir(monkeypatch, tmp_path):
    """specs 机制退役回归：spec 目录存在与否不再进四面检查。"""
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "openspec" / "specs" / "aind-demo" / "spec.md",
        "# aind-demo Specification\n\n## Purpose\n\nA demo.\n",
    )
    write(root / "openspec" / "specs" / "aind-orphan" / "spec.md", "x\n")
    assert guard.four_surface_issues() == []


def test_placeholder_skipped(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "aind-version-release" / "SKILL.md",
        "---\nname: aind-version-release\nversion: 0.0.0\ndescription: placeholder\n---\n",
    )
    write(root / ".opencode" / "commands" / "aind-version-release.md", "placeholder\n")
    write(root / ".opencode" / "skills" / "aind-version-release" / "SKILL.md", "placeholder\n")
    issues = guard.four_surface_issues()
    assert not any("aind-version-release" in issue for issue in issues)


def test_modality_md_hit(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "aind-demo" / "references" / "std.md",
        "调用方 SHALL 停下报告。\n",
    )
    issues = guard.modality_issues()
    assert len(issues) == 1
    assert "SHALL" in issues[0]


def test_modality_md_code_span_and_fence_exempt(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(
        root / "skills" / "aind-demo" / "references" / "std.md",
        "提及 `SHALL` 词表本身不算；\n\n"
        "```text\n"
        "MUST inside fence\n"
        "```\n",
    )
    assert guard.modality_issues() == []


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "aind-demo" / "SKILL.md", "demo\n")
    # dsh 无命令面：不产生「缺 command」项；副本存在即满足 I1
    assert guard.four_surface_issues() == []


def test_dsh_face_without_copy_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    (root / ".dsh").mkdir()
    issues = guard.four_surface_issues()
    assert any(".dsh" in item and "缺副本" in item for item in issues)


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "aind-demo" / "SKILL.md", "demo\n")
    # dsh 无命令面：不产生「缺 command」项；副本存在即满足 I1
    assert guard.four_surface_issues() == []


def test_dsh_face_without_copy_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    (root / ".dsh").mkdir()
    issues = guard.four_surface_issues()
    assert any(".dsh" in item and "缺副本" in item for item in issues)


def test_dsh_mirror_without_commands_face_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    write(root / ".dsh" / "skills" / "aind-demo" / "SKILL.md", "demo\n")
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


# ---------- 入参表 I6a / I6b（change make-skill-inputs-executable 2.x） ----------

INPUT_HEADER = ("| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |\n"
                "|------|------|------|------|----------|----------|\n")


def _replace_input_section(text: str, new_section: str) -> str:
    """把「## 入参」到下一个二级标题之间的内容整体替换。"""
    start = text.index("## 入参")
    end = text.index("\n## ", start + 1)
    return text[:start] + new_section + text[end:]


def test_input_table_missing_flagged(monkeypatch, tmp_path):
    """入参章无表 -> I6a 红（章存在不再是充分条件）。"""
    root = setup_root(monkeypatch, tmp_path)
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\ndemo\n\n"))
    issues = guard.chapter_issues()
    assert any("入参" in i and "表" in i for i in issues), issues


def test_input_table_missing_column_flagged(monkeypatch, tmp_path):
    """少一列（缺「缺席行为」）-> I6b 红。"""
    root = setup_root(monkeypatch, tmp_path)
    table = ("| 参数 | 必填 | 默认 | 类型 | 引擎绑定 |\n"
             "|------|------|------|------|----------|\n"
             "| `--scope` | 可选 | `—` | 枚举 | 不适用（无引擎消费面） |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    issues = guard.chapter_issues()
    assert any("缺席行为" in i for i in issues), issues


def test_input_table_required_value_outside_closure_flagged(monkeypatch, tmp_path):
    """必填列写「必须」等闭集外字样 -> I6b 红。"""
    root = setup_root(monkeypatch, tmp_path)
    table = (INPUT_HEADER +
             "| `--scope` | 必须 | `—` | 枚举 | 不适用（无引擎消费面） | 取声明默认 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    issues = guard.chapter_issues()
    assert any("必填" in i for i in issues), issues


def test_input_table_absence_behavior_blank_or_vague_flagged(monkeypatch, tmp_path):
    """必填行缺席行为留空 / 写「视情况」-> I6b 红。"""
    root = setup_root(monkeypatch, tmp_path)
    for cell in ("", "视情况"):
        table = (INPUT_HEADER +
                 f"| `--scope` | 必填 | `—` | 枚举 | 不适用（无引擎消费面） | {cell} |\n")
        write(root / "skills" / "aind-demo" / "SKILL.md",
              _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
        issues = guard.chapter_issues()
        assert any("缺席行为" in i for i in issues), (cell, issues)


def test_input_table_compliant_fixture_passes(monkeypatch, tmp_path):
    """六列齐全 + 闭集取值的正面夹具 -> 无 issue。"""
    setup_root(monkeypatch, tmp_path)
    assert guard.chapter_issues() == []


# ---------- 引擎绑定 I6c（3.x） ----------

def _write_script(root: Path, rel: str, body: str) -> None:
    write(root / rel, body)


def test_binding_script_missing_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    table = (INPUT_HEADER +
             "| `--item` | 必填 | `—` | 编号 | `skills/_shared/nope.py --item` | 停止并报原因 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    issues = guard.binding_issues()
    assert any("nope.py" in i for i in issues), issues


def test_binding_flag_not_in_script_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    _write_script(root, "skills/_shared/engine.py",
                  "import argparse\nap = argparse.ArgumentParser()\nap.add_argument('--item')\n")
    table = (INPUT_HEADER +
             "| `--items` | 必填 | `—` | 编号 | `skills/_shared/engine.py --items` | 停止并报原因 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    issues = guard.binding_issues()
    assert any("--items" in i for i in issues), issues


def test_binding_not_applicable_passes(monkeypatch, tmp_path):
    setup_root(monkeypatch, tmp_path)
    assert guard.binding_issues() == []


def test_binding_positive_switch_flag_passes(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    _write_script(root, "skills/_shared/engine.py",
                  "import argparse\nap.add_argument('--item', action='append')\n")
    table = (INPUT_HEADER +
             "| `--item` | 必填 | `—` | 编号 | `skills/_shared/engine.py --item` | 停止并报原因 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    assert guard.binding_issues() == []


def test_binding_verb_form_passes(monkeypatch, tmp_path):
    """动词族形态：deploy/deploy.sh test --async（verb_test 声明 + case 分支）。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_script(root, "deploy/deploy.sh",
                  "verb_test() {\n  while [ $# -gt 0 ]; do\n    case \"$1\" in\n"
                  "      --async) async=1; shift ;;\n    esac\n  done\n}\n")
    table = (INPUT_HEADER +
             "| `--async` | 可选 | `—` | 布尔 | `deploy/deploy.sh test --async` | 取声明默认 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    assert guard.binding_issues() == []


def test_binding_comment_only_mention_flagged(monkeypatch, tmp_path):
    """注释里出现 --x 但参数解析段无该分支 -> I6c 红（[禁止] 写了没人消费判绿）。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_script(root, "skills/_shared/engine.py",
                  "# 历史参数 --legacy 已迁移，勿用\nX = 1\n")
    table = (INPUT_HEADER +
             "| `--legacy` | 可选 | `—` | 文本 | `skills/_shared/engine.py --legacy` | 取声明默认 |\n")
    write(root / "skills" / "aind-demo" / "SKILL.md",
          _replace_input_section(DEMO_SKILL, "## 入参\n\n" + table))
    issues = guard.binding_issues()
    assert any("--legacy" in i for i in issues), issues


# ---------- 执行入口锚点 I9（change align-skill-entry-anchors 1.x） ----------

ANCHOR_HEADER = ("| skill | 锚点域 | 入口判定 | 机械面 | 指纹要求 |\n"
                 "|-------|--------|----------|--------|----------|\n")


def _write_anchors(root: Path, rows: list[str]) -> None:
    write(root / "skills" / "_shared" / "references" / "safety-redlines.md",
          "## 一、执行入口\n\n" + ANCHOR_HEADER + "".join(r + "\n" for r in rows))


def _anchor_row(skill: str, domain: str = "object", mech: str = "无（仅指认 + 指纹）") -> str:
    return f"| `{skill}` | {domain} | 判据一句话 | {mech} | 见入口章 |"


def test_anchor_missing_skill_flagged(monkeypatch, tmp_path):
    """skills/ 下有 aind-* 目录但权威表未收录 -> 红（未入表）。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [_anchor_row("aind-ghost")])
    issues = guard.entry_anchor_issues()
    assert any("aind-demo" in i for i in issues), issues


def test_anchor_extra_row_flagged(monkeypatch, tmp_path):
    """权威表收录非 skills/ 目录 -> 红。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [_anchor_row("aind-demo"), _anchor_row("aind-ghost")])
    issues = guard.entry_anchor_issues()
    assert any("aind-ghost" in i for i in issues), issues


def test_anchor_domain_outside_closure_flagged(monkeypatch, tmp_path):
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [_anchor_row("aind-demo", domain="feature")])
    issues = guard.entry_anchor_issues()
    assert any("锚点域" in i for i in issues), issues


def test_anchor_governance_without_mechanical_face_flagged(monkeypatch, tmp_path):
    """governance 域 [必须] 有机械面（G1 / Step 0），「无」非法。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [_anchor_row("aind-demo", domain="governance", mech="无（仅指认 + 指纹）")])
    issues = guard.entry_anchor_issues()
    assert any("governance" in i for i in issues), issues


def test_anchor_fingerprint_clause_required_when_no_mechanical_face(monkeypatch, tmp_path):
    """机械面为「无（仅指认 + 指纹）」时入口章须含指纹义务句。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [_anchor_row("aind-demo")])
    # DEMO_SKILL 入口章无指纹义务句
    issues = guard.entry_anchor_issues()
    assert any("指纹" in i for i in issues), issues
    write(root / "skills" / "aind-demo" / "SKILL.md",
          DEMO_SKILL.replace("## 执行入口\n\ndemo\n",
                             "## 执行入口\n\ndemo\n\n- [必须] 报告落 `entry_fingerprint`。\n"))
    assert guard.entry_anchor_issues() == []


def test_anchor_dangling_pointer_flagged(monkeypatch, tmp_path):
    """入口章引用 §一 权威表但表不含自身 -> 悬空指针。"""
    root = setup_root(monkeypatch, tmp_path)
    _write_anchors(root, [])
    write(root / "skills" / "aind-demo" / "SKILL.md",
          DEMO_SKILL.replace("## 执行入口\n\ndemo\n",
                             "## 执行入口\n\n按 `../_shared/references/safety-redlines.md` §一 执行。\n"))
    issues = guard.entry_anchor_issues()
    assert any("悬空" in i for i in issues), issues


# ---- I7 版本形态（台账 F-123：首点畸变 50 处；形态 = x.y.z）----


def _version_root(monkeypatch, tmp_path: Path, version_line: str) -> Path:
    root = setup_root(monkeypatch, tmp_path)
    text = DEMO_SKILL if version_line is None else DEMO_SKILL.replace(
        "version: 0.1.0\n", version_line + "\n")
    if version_line is None:
        text = DEMO_SKILL.replace("version: 0.1.0\n", "")
    write(root / "skills" / "aind-demo" / "SKILL.md", text)
    return root


def test_version_xyz_passes(monkeypatch, tmp_path):
    """合法三段 x.y.z 不报。"""
    _version_root(monkeypatch, tmp_path, "version: 1.2.3")
    assert guard.frontmatter_issues() == []


def test_version_leading_dot_flagged(monkeypatch, tmp_path):
    """首点畸变（.0.1.1）报红。"""
    _version_root(monkeypatch, tmp_path, "version: .0.1.1")
    issues = guard.frontmatter_issues()
    assert any("version 形态非法" in item for item in issues), issues


def test_version_two_segments_flagged(monkeypatch, tmp_path):
    """两段（0.1）报红。"""
    _version_root(monkeypatch, tmp_path, "version: 0.1")
    issues = guard.frontmatter_issues()
    assert any("version 形态非法" in item for item in issues), issues


def test_version_four_segments_flagged(monkeypatch, tmp_path):
    """四段（0.1.1.1）报红。"""
    _version_root(monkeypatch, tmp_path, "version: 0.1.1.1")
    issues = guard.frontmatter_issues()
    assert any("version 形态非法" in item for item in issues), issues


def test_version_missing_flagged(monkeypatch, tmp_path):
    """缺 version 字段报红。"""
    _version_root(monkeypatch, tmp_path, None)
    issues = guard.frontmatter_issues()
    assert any("缺 version" in item for item in issues), issues
