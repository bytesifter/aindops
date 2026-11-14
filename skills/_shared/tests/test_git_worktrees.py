#!/usr/bin/env python3
"""git_worktrees 单元测试：worktree list --porcelain 四字段解析。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_inventory as wi  # noqa: E402


def test_fetch_git_worktrees_parses_four_fields(monkeypatch):
    out = "\n".join([
        "worktree D:/repo",
        "HEAD 1111111111111111111111111111111111111111",
        "branch refs/heads/master",
        "",
        "worktree D:/repo/wt/detached",
        "HEAD 2222222222222222222222222222222222222222",
        "detached",
        "",
    ])
    monkeypatch.setattr(wi, "git", lambda d, *a: (0, out, ""))
    rows = wi.fetch_git_worktrees("D:/repo")
    assert rows[0]["directory"] == "D:/repo"
    assert rows[0]["head"].startswith("1111")
    assert rows[0]["branch"] == "master"
    assert rows[1]["detached"] is True
