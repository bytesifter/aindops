# -*- coding: utf-8 -*-
"""C6 tag_closeout 单元测试（fixture git 仓）。"""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from tag_closeout import collect, match_archive  # noqa: E402


def _git(root: Path, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def _commit(root: Path, msg: str, file: str = "f.txt", content: str = "x"):
    p = root / file
    p.write_text(content, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", msg)


@pytest.fixture()
def fixture_repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    # 分支提交并 --no-ff 合并（无归档 change 目录）
    _git(tmp_path, "checkout", "-q", "-b", "feature/add-x")
    _commit(tmp_path, "feat: x", "x.txt", "x")
    _git(tmp_path, "checkout", "-q", "master")
    _git(tmp_path, "-c", "user.email=t@t", "-c", "user.name=t",
         "merge", "--no-ff", "-q", "-m", "Merge branch 'feature/add-x'", "feature/add-x")
    _git(tmp_path, "tag", "v2")
    return tmp_path


def test_missing_archive_flagged(fixture_repo):
    rows = collect(fixture_repo)
    assert rows, "区间合并应被扫出"
    assert all(r["finding"] for r in rows), "无归档目录时全部为缺归档候选"
    assert any("v1..v2" == r["range"] for r in rows)
    assert all(r["closeout"].startswith("未核") for r in rows if r["finding"])


def test_master_sync_merge_exempt(fixture_repo):
    _git(fixture_repo, "checkout", "-q", "-b", "feature/tmp-sync")
    _commit(fixture_repo, "tmp", "t.txt", "t")
    _git(fixture_repo, "checkout", "-q", "master")
    _git(fixture_repo, "-c", "user.email=t@t", "-c", "user.name=t",
         "merge", "--no-ff", "-q", "-m",
         "Merge branch 'master' into feature/tmp-sync（同步主干）", "feature/tmp-sync")
    rows = collect(fixture_repo)
    sync = [r for r in rows if "tmp-sync" in r["subject"]]
    assert sync and all(r["kind"] == "主干同步" and r["finding"] is False for r in sync)


def test_archive_token_match():
    assert match_archive("Merge branch 'feature/add-x'", ["2026-12-01-add-x"]) == "2026-12-01-add-x"
    assert match_archive("Merge branch 'feature/add-x'", ["2026-12-01-other"]) is None
    assert match_archive("not a merge", ["2026-12-01-add-x"]) is None


def test_archive_present_clears_finding(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    _git(tmp_path, "checkout", "-q", "-b", "feature/add-y")
    _commit(tmp_path, "feat: y", "y.txt", "y")
    _git(tmp_path, "checkout", "-q", "master")
    _git(tmp_path, "-c", "user.email=t@t", "-c", "user.name=t",
         "merge", "--no-ff", "-q", "-m", "Merge branch 'feature/add-y'", "feature/add-y")
    _git(tmp_path, "tag", "v2")
    arch = tmp_path / "openspec" / "changes" / "archive" / "2026-12-01-add-y"
    arch.mkdir(parents=True)
    rows = collect(tmp_path)
    assert all(r["finding"] is False for r in rows)
    assert rows[0]["archive_match"] == "2026-12-01-add-y"
