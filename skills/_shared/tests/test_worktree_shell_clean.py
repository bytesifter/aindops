"""worktree_shell_clean 单测（change retry-empty-worktree-dir）。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_shell_clean as wsc  # noqa: E402


def test_empty_dir_is_reclaimed(tmp_path):
    target = tmp_path / "shell"
    target.mkdir()
    result = wsc.clean(target)
    assert result["status"] == "reclaimed"
    assert not target.exists()


def test_missing_dir_is_already_converged(tmp_path):
    result = wsc.clean(tmp_path / "gone")
    assert result["status"] == "reclaimed"
    assert result["attempts"] == 0


def test_nonempty_dir_is_refused(tmp_path):
    target = tmp_path / "dirty"
    target.mkdir()
    (target / "keep.txt").write_text("x", encoding="utf-8")
    result = wsc.clean(target)
    assert result["status"] == "refused-nonempty"
    assert target.exists()


def test_dry_run_does_not_delete(tmp_path):
    target = tmp_path / "shell"
    target.mkdir()
    result = wsc.clean(target, dry_run=True)
    assert result["status"] == "dry-run"
    assert target.exists()


def test_blocked_shell_after_retries(tmp_path, monkeypatch):
    target = tmp_path / "shell"
    target.mkdir()

    def boom(path):
        raise PermissionError("being used by another process")

    monkeypatch.setattr(wsc, "ATTEMPTS", 2)
    monkeypatch.setattr(wsc.time, "sleep", lambda _s: None)
    monkeypatch.setattr(wsc.os, "rmdir", boom)
    result = wsc.clean(target)
    assert result["status"] == "blocked-shell"
    assert result["attempts"] == 2
    assert "being used" in result["diagnostics"]["last_error"]


def test_cwd_inside_is_diagnosed(tmp_path, monkeypatch):
    target = tmp_path / "shell"
    target.mkdir()
    monkeypatch.setattr(wsc, "ATTEMPTS", 1)
    monkeypatch.setattr(wsc.os, "rmdir", lambda _p: (_ for _ in ()).throw(PermissionError("locked")))
    monkeypatch.setattr(wsc.Path, "cwd", classmethod(lambda cls: target))
    result = wsc.clean(target)
    assert result["status"] == "blocked-shell"
    assert result["diagnostics"]["cwd_inside"] is True
