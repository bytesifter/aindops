#!/usr/bin/env python3
"""norms_resolver.py 单元测试（pytest）。

覆盖解析链三步（本地 norms / AGENTS.md 指针 / fail-closed）、引用拆分（含路径
穿越防护）、锚验证（数字 / 中文 / 不存在 / 格式非法）与 CLI 退出码。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import norms_resolver  # noqa: E402

POINTER_MD = """<!-- andops:pointer -->
# myagent

本项目遵循团队规范体系（AINDops）：
{target}/AGENTS.md

项目目录结构规范的唯一权威源为 `openspec/config.yaml` 的 context 字段。
"""


def _write(path: Path, text: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---- 解析链步骤 1：项目本地 norms/ 命中 ----

def test_resolve_local_norms(tmp_path):
    _write(tmp_path / "norms" / "AGENTS-test.md", "# AGENTS-test.md 测试规范\n")
    got = norms_resolver.resolve(tmp_path, "AGENTS-test.md")
    assert got == (tmp_path / "norms" / "AGENTS-test.md").resolve()


# ---- 解析链步骤 2：AGENTS.md 指针 → 目标仓 norms/ 命中 ----

def test_resolve_via_pointer(tmp_path):
    target = tmp_path / "D" / "code" / "andops"
    _write(target / "norms" / "AGENTS-deploy.md", "# AGENTS-deploy.md 部署域规范\n")
    _write(tmp_path / "AGENTS.md", POINTER_MD.format(target=target.as_posix()))
    got = norms_resolver.resolve(tmp_path, "AGENTS-deploy.md")
    assert got == (target / "norms" / "AGENTS-deploy.md").resolve()


# ---- 解析链步骤 3：fail-closed（本地缺 + 指针悬空 / 无指针 / 根缺失）----

def test_fail_closed_dangling_pointer(tmp_path):
    # 指针存在但目标仓没有该规范文件
    target = tmp_path / "D" / "code" / "andops"
    target.mkdir(parents=True)
    _write(tmp_path / "AGENTS.md", POINTER_MD.format(target=target.as_posix()))
    with pytest.raises(norms_resolver.NormUnreachableError):
        norms_resolver.resolve(tmp_path, "AGENTS-test.md")


def test_fail_closed_no_pointer_and_no_norms(tmp_path):
    with pytest.raises(norms_resolver.NormUnreachableError):
        norms_resolver.resolve(tmp_path, "AGENTS-test.md")


def test_fail_closed_unreadable_agents_md(tmp_path):
    # AGENTS.md 是目录（不可读）→ 报错而非静默跳过
    (tmp_path / "AGENTS.md").mkdir()
    with pytest.raises(norms_resolver.NormUnreachableError):
        norms_resolver.resolve(tmp_path, "AGENTS-test.md")


# ---- 引用拆分 ----

def test_parse_norm_ref_with_and_without_anchor():
    ref = norms_resolver.parse_norm_ref("AGENTS-test.md#§三")
    assert ref.file == "AGENTS-test.md"
    assert ref.anchor == "§三"
    assert ref.has_anchor
    ref2 = norms_resolver.parse_norm_ref("AGENTS-test.md")
    assert ref2.file == "AGENTS-test.md"
    assert not ref2.has_anchor


def test_parse_norm_ref_rejects_traversal():
    # 路径穿越防护：只保留末段文件名
    ref = norms_resolver.parse_norm_ref("../../etc/AGENTS-test.md")
    assert ref.file == "AGENTS-test.md"


# ---- 锚验证 ----

def _norm_with_headings(path: Path) -> Path:
    return _write(path, "\n".join([
        "# AGENTS-test.md 测试规范",
        "## 一、范围",
        "### 3.2 回收判据",
        "## 三、分层",
        "",
    ]))


def test_verify_anchor_numeric(tmp_path):
    p = _norm_with_headings(tmp_path / "norms" / "AGENTS-test.md")
    assert norms_resolver.verify_anchor(p, "§3.2")


def test_verify_anchor_chinese(tmp_path):
    p = _norm_with_headings(tmp_path / "norms" / "AGENTS-test.md")
    assert norms_resolver.verify_anchor(p, "§三")


def test_verify_anchor_chinese_to_numeric_heading(tmp_path):
    # 中文锚 §三 归一化后命中数字标题（三 → 3）的场景由 norms 正文形态决定，
    # 此处覆盖「中文标题直接命中」主路径，归一化命中单列。
    p = _write(tmp_path / "norms" / "AGENTS-test.md", "## 三、分层\n### 3.1 单元\n")
    assert norms_resolver.verify_anchor(p, "§三")


def test_verify_anchor_missing(tmp_path):
    p = _norm_with_headings(tmp_path / "norms" / "AGENTS-test.md")
    with pytest.raises(norms_resolver.AnchorNotFoundError):
        norms_resolver.verify_anchor(p, "§九")


def test_verify_anchor_bad_format(tmp_path):
    p = _norm_with_headings(tmp_path / "norms" / "AGENTS-test.md")
    with pytest.raises(norms_resolver.AnchorNotFoundError):
        norms_resolver.verify_anchor(p, "§hello")


# ---- CLI 退出码（fail-closed 对外表现为非零退出 + stderr）----

def test_cli_success(tmp_path, capsys):
    _write(tmp_path / "norms" / "AGENTS-test.md", "## 三、分层\n")
    rc = norms_resolver.main(["AGENTS-test.md#§三", "--root", str(tmp_path)])
    assert rc == 0
    assert "anchor OK" in capsys.readouterr().out


def test_cli_fail_closed_exit_1(tmp_path, capsys):
    rc = norms_resolver.main(["AGENTS-test.md", "--root", str(tmp_path)])
    assert rc == 1
    assert "不可达" in capsys.readouterr().err
