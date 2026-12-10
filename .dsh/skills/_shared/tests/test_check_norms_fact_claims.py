#!/usr/bin/env python3
"""check_norms 规范事实断言测试（pytest）：路径存在性 + 计数声明降级。

覆盖 guard-norm-fact-claims 的两个机械面：
- `norm-path-existence`：存在 / 不存在 / 外置层 / 下游文档类型 / 退役层（note）/ 示例行；
- `skill-count-consistency`：声明位缺失 → note；声明与目录不符 → error；一致 → 无 finding。
fixture 全部为临时目录，不读写真实仓。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_norms  # noqa: E402


def _norm_file(root: Path, body: str) -> Path:
    path = root / "norms" / "core" / "AGENTS-test.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    return path


def _findings_for(root: Path, body: str):
    findings = []
    check_norms.check_norm_path_existence(root, [_norm_file(root, body)], findings)
    return findings


def test_path_exists_is_clean(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "charter.md").write_text("x", encoding="utf-8")
    findings = _findings_for(tmp_path, "- 依据 `docs/charter.md`。\n")
    assert findings == []


def test_missing_path_is_red(tmp_path):
    findings = _findings_for(tmp_path, "- 依据 `docs/not-there.md`。\n")
    assert [(f["rule"], f["severity"]) for f in findings] == [
        ("norm-path-existence", check_norms.NORM_PATH_SEVERITY)
    ]


def test_external_layer_is_skipped(tmp_path):
    findings = _findings_for(tmp_path, "- 项目特例写 `norms/project/AGENTS-x.md`。\n")
    assert findings == []


def test_downstream_doc_layout_is_skipped(tmp_path):
    findings = _findings_for(tmp_path, "- 端点文档落 `docs/api-reference/`。\n")
    assert findings == []


def test_legacy_layer_is_note(tmp_path):
    findings = _findings_for(tmp_path, "- 旧 `norms/defaults/` 副本由入口迁移。\n")
    assert [(f["rule"], f["severity"]) for f in findings] == [("norm-path-existence", "note")]


def test_example_line_is_skipped(tmp_path):
    findings = _findings_for(tmp_path, "- 端口版本如 `deploy/v1` → `v2`。\n")
    assert findings == []


def test_ellipsis_token_is_skipped(tmp_path):
    """`skills/...` 一类省略号占位不是可断言路径（Windows 会把它规范化成父目录）。"""
    findings = _findings_for(tmp_path, "- 脚本写 `skills/...`，入口写 `deploy/...`。\n")
    assert findings == []


def _count_findings(root: Path, declared: str | None, aind_dirs: int):
    skills = root / "skills"
    skills.mkdir(parents=True, exist_ok=True)
    for i in range(aind_dirs):
        (skills / f"aind-x{i}").mkdir()
    mm = root / "docs" / "reference" / "mode-matrix.md"
    mm.parent.mkdir(parents=True, exist_ok=True)
    if declared is None:
        mm.unlink(missing_ok=True)
    else:
        mm.write_text(f"{declared} 个 `aind-*` skill\n", encoding="utf-8")
    findings = []
    check_norms.check_skill_count_consistency(root, skills, findings)
    return findings


def test_count_declaration_missing_degrades_to_note(tmp_path):
    findings = _count_findings(tmp_path, None, 2)
    assert [(f["rule"], f["severity"]) for f in findings] == [("skill-count-consistency", "note")]


def test_count_mismatch_is_red(tmp_path):
    findings = _count_findings(tmp_path, "3", 2)
    assert [(f["rule"], f["severity"]) for f in findings] == [("skill-count-consistency", "error")]


def test_count_match_is_clean(tmp_path):
    findings = _count_findings(tmp_path, "2", 2)
    assert findings == []
