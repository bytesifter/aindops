#!/usr/bin/env python3
"""worktree_merge_form.py 单元测试（pytest）。

覆盖 design D6 八例（零/一/二 三出口）：
  - no-ff 合并 -> postmerge ok
  - ff 合并 -> precheck bypassed / postmerge invalid
  - rebase 后 ff（线性历史）-> precheck bypassed
  - 第二父错（合了别的分支）-> postmerge invalid
  - before 被并发移动 -> postmerge invalid
  - 历史 ok（先 --no-ff，再 precheck 复判）-> already_merged + merge_sha
  - 历史 ff -> bypassed
  - 不可判（非 git / ref 缺失）-> undecidable，CLI 退出 2

判定只读；退出码 0（pending / already_merged / ok）、1（bypassed / invalid）、2（undecidable）。
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_merge_form as wmf  # noqa: E402

MODULE = Path(__file__).resolve().parents[1] / "worktree_merge_form.py"


def _git_repo(tmp_path):
    """tmp_path 就地建 git 仓库（master 分支、最小基线提交），返回 git 闭包。"""
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
        )
    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/master")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    git("config", "core.autocrlf", "false")
    (tmp_path / "base.txt").write_text("base\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "init")
    return git


def _sha(git, ref):
    return git("rev-parse", ref).stdout.strip()


def _feature(git, tmp_path, name="feature/x"):
    """切 feature 分支并提交一个改动，返回尖端 SHA（仍在 feature 分支）。"""
    git("checkout", "-q", "-b", name)
    (tmp_path / f"{name.split('/')[-1]}.txt").write_text("feature\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "feature")
    return _sha(git, "HEAD")


def _back_to_master(git):
    git("checkout", "-q", "master")


def test_postmerge_no_ff_ok(tmp_path):
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("merge", "--no-ff", "--no-edit", "-q", "feature/x")

    result = wmf.postmerge(tmp_path, before, feature)

    assert result["verdict"] == "ok"
    assert result["merge_sha"] == _sha(git, "HEAD")
    assert result["first_parent"] == before
    assert result["second_parent"] == feature


def test_ff_precheck_bypassed_and_postmerge_invalid(tmp_path):
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("merge", "--ff-only", "-q", "feature/x")

    pre = wmf.precheck(tmp_path, feature)
    post = wmf.postmerge(tmp_path, before, feature)

    assert pre["verdict"] == "bypassed"
    assert any("head-not-merge" in r for r in post["reasons"])


def test_rebase_then_ff_bypassed(tmp_path):
    """线性历史：rebase feature 到 master 后 ff master —— 同样无合并提交。"""
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    _feature(git, tmp_path)
    _back_to_master(git)
    (tmp_path / "master.txt").write_text("master\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "master ahead")
    git("checkout", "-q", "feature/x")
    git("rebase", "-q", "master")
    feature = _sha(git, "HEAD")
    _back_to_master(git)
    git("merge", "--ff-only", "-q", "feature/x")

    assert wmf.precheck(tmp_path, feature)["verdict"] == "bypassed"
    assert before != feature


def test_second_parent_mismatch(tmp_path):
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("checkout", "-q", "-b", "feature/other")
    (tmp_path / "other.txt").write_text("other\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "other")
    _back_to_master(git)
    git("merge", "--no-ff", "--no-edit", "-q", "feature/other")

    post = wmf.postmerge(tmp_path, before, feature)

    assert post["verdict"] == "invalid"
    assert any("parent-mismatch" in r for r in post["reasons"])


def test_before_moved_after_record(tmp_path):
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    (tmp_path / "late.txt").write_text("late\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "late master")
    git("merge", "--no-ff", "--no-edit", "-q", "feature/x")

    post = wmf.postmerge(tmp_path, before, feature)

    assert post["verdict"] == "invalid"
    assert any("parent-mismatch" in r for r in post["reasons"])


def test_precheck_history_ok(tmp_path):
    git = _git_repo(tmp_path)
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("merge", "--no-ff", "--no-edit", "-q", "feature/x")

    pre = wmf.precheck(tmp_path, feature)

    assert pre["verdict"] == "already_merged"
    assert pre["merge_sha"] == _sha(git, "HEAD")


def test_precheck_history_ff_bypassed(tmp_path):
    git = _git_repo(tmp_path)
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("merge", "--ff-only", "-q", "feature/x")

    assert wmf.precheck(tmp_path, feature)["verdict"] == "bypassed"


def test_undecidable_non_git(tmp_path):
    result = wmf.postmerge(tmp_path, "0" * 40, "0" * 40)

    assert result["verdict"] == "undecidable"
    assert wmf.exit_code(result["verdict"]) == 2


def test_cli_exit_codes(tmp_path):
    git = _git_repo(tmp_path)
    before = _sha(git, "HEAD")
    feature = _feature(git, tmp_path)
    _back_to_master(git)
    git("merge", "--ff-only", "-q", "feature/x")

    def run(*args):
        return subprocess.run(
            [sys.executable, str(MODULE), "--dir", str(tmp_path), *args, "--json"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )

    ok = run("--feature", feature, "--before", before)
    assert ok.returncode == 1  # ff 后的 postmerge 必 invalid
    payload = json.loads(ok.stdout)
    assert payload["verdict"] == "invalid"

    pre = run("--feature", feature)
    assert pre.returncode == 1  # 已入主干但无合并提交
    assert json.loads(pre.stdout)["verdict"] == "bypassed"

    miss = run("--feature", "0" * 40)
    assert miss.returncode == 2
    assert json.loads(miss.stdout)["verdict"] == "undecidable"
