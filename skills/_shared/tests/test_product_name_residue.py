#!/usr/bin/env python3
"""活跃面产品名残留守卫（change restate-product-definition，spec product-identity）。

扫描「产品面」散文与载体声明，断言旧名（AndOps / andops.yaml / @andops/cli /
ANDOPS_REPO / ANDOPS_HOME / ~/.andops）零命中；历史面、测试夹具、目标机机制品、
协议 token 与显式兼容行豁免（豁免行 [必须] 带「旧名 / 兼容 / 保留 / 迁移」等标记）。

判据正文：本 change `specs/product-identity/spec.md`「历史面豁免」条；
保留面裁决见本 change `design.md` D4/D6。
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

# 产品面：散文（README / docs / norms / SKILL / references）+ 载体声明（cli / deploy / 根）
SURFACE_GLOBS = (
    "README.md",
    "AGENTS.md",
    "openspec/config.yaml",
    "cli/README.md",
    "deploy/README.md",
    "docs/**/*.md",
    "norms/**/*.md",
    "norms/agents-defaults.yaml",
    "skills/**/SKILL.md",
    "skills/**/references/**/*.md",
)

# 历史面 / 生成物 / 协议元数据：不扫
EXEMPT_PREFIXES = (
    "dev-notes/",
    "articles/",
    "openspec/changes/",
    "node_modules/",
    "cli/dist/",
    ".dsh/",
    ".agents/",
    ".git/",
    "__pycache__/",
)
EXEMPT_FILES = {
    "norms/core/retired-names.yaml",  # 旧名台账（退役名登记本身）
}

# 旧名形态：产品名（散文）/ 载体名 / 环境变量 / 主目录
OLD_PATTERNS = (
    re.compile(r"AndOps"),
    re.compile(r"andops\.yaml"),
    re.compile(r"@andops/cli"),
    re.compile(r"ANDOPS_(?:REPO|HOME|LEDGER_NO_PUSH)"),
    re.compile(r"~/\.andops"),
)

# 显式兼容 / 保留行：允许旧名出现（须带标记，便于人工复核）
COMPAT_MARK = re.compile(r"旧名|兼容|保留|迁移|协议|目标机|legacy|LEGACY")


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _surface_files(root: Path) -> list[Path]:
    seen: dict[str, Path] = {}
    for pattern in SURFACE_GLOBS:
        for path in root.glob(pattern):
            if not path.is_file():
                continue
            rel = _rel(root, path)
            if rel in EXEMPT_FILES or any(rel.startswith(p) for p in EXEMPT_PREFIXES):
                continue
            seen[rel] = path
    return [seen[k] for k in sorted(seen)]


def scan(root: Path | None = None) -> list[str]:
    """返回违规清单（`<相对路径>:<行号>: <原文片段>`）；空集即零残留。"""
    root = Path(root or ROOT)
    issues: list[str] = []
    for path in _surface_files(root):
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for index, line in enumerate(lines, 1):
            if not any(p.search(line) for p in OLD_PATTERNS):
                continue
            if COMPAT_MARK.search(line):
                continue
            issues.append(f"{_rel(root, path)}:{index}: {line.strip()[:120]}")
    return issues


def test_scan_detects_old_name_in_surface(tmp_path):
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "active.md").write_text("旧品名 AndOps 不应出现\n", encoding="utf-8")
    issues = scan(tmp_path)
    assert issues and "docs/active.md:1" in issues[0]


def test_scan_exempts_historical_and_compat(tmp_path):
    (tmp_path / "dev-notes").mkdir(parents=True)
    (tmp_path / "dev-notes" / "old.md").write_text("历史面 AndOps\n", encoding="utf-8")
    (tmp_path / "docs").mkdir(parents=True)
    (tmp_path / "docs" / "compat.md").write_text("旧名 andops.yaml 兼容读取\n", encoding="utf-8")
    assert scan(tmp_path) == []


def test_repo_surface_clean():
    assert scan(ROOT) == []
