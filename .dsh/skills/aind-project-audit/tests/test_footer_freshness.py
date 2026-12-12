# -*- coding: utf-8 -*-
"""C1 footer_freshness 单元测试（fixture git 仓）。"""

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from footer_freshness import collect  # noqa: E402

# 动态当天：页脚 = 提交日 → 差值 0；硬编码日期会在日期翻越时误报（时间炸弹）
TODAY = date.today().isoformat()


def _git(root: Path, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


@pytest.fixture()
def fixture_repo(tmp_path):
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "-c", "user.email=t@t", "-c", "user.name=t",
         "commit", "--allow-empty", "-q", "-m", "init")
    docs = tmp_path / "docs"
    docs.mkdir()
    # 陈旧页脚：2020-01-01（应命中）
    (docs / "stale.md").write_text("# A\n\n**最后更新**：2020-01-01\n**版本**：1.0\n", encoding="utf-8")
    # 新鲜页脚：今天（差值 0，不命中）
    (docs / "fresh.md").write_text(f"# B\n\n**最后更新**：{TODAY}\n**版本**：1.0\n", encoding="utf-8")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "-c", "user.email=t@t", "-c", "user.name=t",
         "commit", "-q", "-m", "docs: fixture")
    return tmp_path


def test_stale_footer_flagged(fixture_repo):
    rows = collect(fixture_repo, "docs")
    by_file = {r["file"]: r for r in rows}
    assert by_file["docs/stale.md"]["finding"] is True
    assert by_file["docs/stale.md"]["footer_date"] == "2020-01-01"
    assert by_file["docs/stale.md"]["delta_days"] > 0


def test_fresh_footer_not_flagged(fixture_repo):
    rows = collect(fixture_repo, "docs")
    by_file = {r["file"]: r for r in rows}
    assert by_file["docs/fresh.md"]["finding"] is False
    assert by_file["docs/fresh.md"]["delta_days"] <= 0


def test_missing_footer_reported_without_finding(fixture_repo):
    (fixture_repo / "docs" / "nofooter.md").write_text("# C\n", encoding="utf-8")
    _git(fixture_repo, "add", "-A")
    _git(fixture_repo, "-c", "user.email=t@t", "-c", "user.name=t",
         "commit", "-q", "-m", "docs: nofooter")
    rows = collect(fixture_repo, "docs")
    r = next(x for x in rows if x["file"] == "docs/nofooter.md")
    assert r["finding"] is False
    assert "N6" in r["issue"]
