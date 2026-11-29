#!/usr/bin/env python3
"""repo_root.resolve 单测（change align-fingerprint-scheme-replica-root / 台账 F-173）。

判据：仓库根解析 [必须] 按 git 工作树边界优先、其次沿父链找 `norms/agents-defaults.yaml`；
[禁止] 按模块位置 `parents[2]` 推根（分发副本在 `<repo>/.dsh/skills/_shared/` 会解析到 `.dsh/`）。
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import repo_root  # noqa: E402


def _git_init(path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(path)], check=True, capture_output=True)


def _defaults(repo: Path) -> None:
    (repo / "norms").mkdir(parents=True, exist_ok=True)
    (repo / "norms" / "agents-defaults.yaml").write_text("hosts: {}\n", encoding="utf-8")


def test_git_toplevel_wins_over_module_position(tmp_path):
    """git 仓内的分发副本：解析到工作树根，而不是 `.dsh/`。"""
    _git_init(tmp_path)
    _defaults(tmp_path)
    deep = tmp_path / ".dsh" / "skills" / "_shared"
    deep.mkdir(parents=True)
    assert repo_root.resolve(deep) == tmp_path.resolve()


def test_marker_walk_without_git(tmp_path):
    """无 git 的分发目录：按 marker 沿父链定位。"""
    keep = tmp_path / "repo"
    _defaults(keep)
    deep = keep / ".dsh" / "skills" / "_shared"
    deep.mkdir(parents=True)
    assert repo_root.resolve(deep) == keep.resolve()


def test_none_when_neither(tmp_path):
    """既无 git 也无 marker：返回 None（调用方回落各自内置兜底）。"""
    deep = tmp_path / "a" / "b"
    deep.mkdir(parents=True)
    assert repo_root.resolve(deep) is None


def test_anchor_may_be_file(tmp_path):
    """anchor 可以是文件（取父目录起算）。"""
    _git_init(tmp_path)
    _defaults(tmp_path)
    probe = tmp_path / "skills" / "_shared" / "x.py"
    probe.parent.mkdir(parents=True)
    probe.write_text("x = 1\n", encoding="utf-8")
    assert repo_root.resolve(probe) == tmp_path.resolve()
