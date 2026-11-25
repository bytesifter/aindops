#!/usr/bin/env python3
"""check_declaration_uniqueness.py 的单元测试（pytest）。

判据（change `harden-declaration-face-uniqueness`）：
- 候选宿主目录清单唯一权威 = `norms/defaults/agents-defaults.yaml` 的 `hosts` 段；
- 写 `andops.yaml` 的写点 [必须] 白名单化（新增写点带 reason）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_declaration_uniqueness as guard  # noqa: E402


def _root(tmp_path: Path) -> Path:
    (tmp_path / "norms" / "defaults").mkdir(parents=True)
    (tmp_path / "norms" / "defaults" / "agents-defaults.yaml").write_text(
        "hosts:\n  dirs: [.opencode, .dsh]\n  marker: \"andops.yaml\"\n", encoding="utf-8")
    (tmp_path / "skills" / "_shared" / "tests").mkdir(parents=True)
    return tmp_path


def _setup(monkeypatch, tmp_path: Path) -> Path:
    root = _root(tmp_path)
    monkeypatch.setattr(guard, "ROOT", root)
    return root


def test_defaults_hosts_section_required(monkeypatch, tmp_path):
    root = _root(tmp_path)
    monkeypatch.setattr(guard, "ROOT", root)
    (root / "norms" / "defaults" / "agents-defaults.yaml").write_text("toolchain:\n  go: '1'\n", encoding="utf-8")
    issues = guard.uniqueness_issues()
    assert any("hosts" in i for i in issues), issues


def test_inline_python_list_flagged(monkeypatch, tmp_path):
    root = _setup(monkeypatch, tmp_path)
    (root / "skills" / "_shared" / "bad.py").write_text(
        'HOST_DIRS = (".opencode", ".dsh")\n', encoding="utf-8")
    issues = guard.uniqueness_issues()
    assert any("bad.py" in i for i in issues), issues


def test_inline_shell_loop_flagged(monkeypatch, tmp_path):
    root = _setup(monkeypatch, tmp_path)
    (root / "skills" / "_shared" / "bad.sh").write_text(
        'for d in .opencode .dsh; do echo "$d"; done\n', encoding="utf-8")
    issues = guard.uniqueness_issues()
    assert any("bad.sh" in i for i in issues), issues


def test_derived_reference_passes(monkeypatch, tmp_path):
    """读 defaults / 由 profile 派生（行内点明权威来源）-> 过。"""
    root = _setup(monkeypatch, tmp_path)
    (root / "skills" / "_shared" / "ok.py").write_text(
        '# 清单单一权威：norms/defaults/agents-defaults.yaml hosts 段\nHOST_DIRS = _hosts_config()[0]\n',
        encoding="utf-8")
    (root / "cli" / "src").mkdir(parents=True)
    (root / "cli" / "src" / "hosts.ts").write_text(
        'export const HOST_PROFILES = {\n  opencode: { hostDir: ".opencode" },\n  dsh: { hostDir: ".dsh" },\n};\n',
        encoding="utf-8")
    assert guard.uniqueness_issues() == []


def test_ts_profiles_drift_from_defaults_flagged(monkeypatch, tmp_path):
    root = _setup(monkeypatch, tmp_path)
    (root / "cli" / "src").mkdir(parents=True)
    (root / "cli" / "src" / "hosts.ts").write_text(
        'export const HOST_PROFILES = {\n  opencode: { hostDir: ".opencode" },\n};\n', encoding="utf-8")
    issues = guard.uniqueness_issues()
    assert any("hosts.ts" in i for i in issues), issues


def test_write_point_outside_allowlist_flagged(monkeypatch, tmp_path):
    root = _setup(monkeypatch, tmp_path)
    (root / "cli" / "src").mkdir(parents=True)
    (root / "cli" / "src" / "writer.ts").write_text(
        'await fs.writeFile(path.join(targetDir, host, "andops.yaml"), content);\n', encoding="utf-8")
    issues = guard.write_point_issues()
    assert any("writer.ts" in i for i in issues), issues


def test_allowed_write_point_passes(monkeypatch, tmp_path):
    root = _setup(monkeypatch, tmp_path)
    (root / "cli" / "src").mkdir(parents=True)
    (root / "cli" / "src" / "opencode.ts").write_text(
        'await fs.writeFile(plan.declaration.targetPath, plan.declaration.content, "utf8");\n',
        encoding="utf-8")
    assert guard.write_point_issues() == []
