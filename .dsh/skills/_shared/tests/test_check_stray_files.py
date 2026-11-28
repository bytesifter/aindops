"""check_stray_files 自测（change audit-workspace-strays）。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_stray_files  # noqa: E402


def test_tree_root_stray_is_flagged():
    lines = ["?? temp_norms_master.txt", " M norms/core/AGENTS-project.md"]
    assert check_stray_files.classify(lines) == ["temp_norms_master.txt"]


def test_temp_and_managed_faces_are_excluded():
    lines = [
        "?? temp/debug.txt",
        "?? .agents/worktrees/x/a.md",
        "?? .dsh/tmp-dispatch/ev.json",
        "?? .opencode/sessions/a.json",
        "?? openspec/changes/some-change/proposal.md",
    ]
    assert check_stray_files.classify(lines) == []


def test_ignored_and_tracked_are_not_unflagged():
    lines = ["!! node_modules/", "A  skills/_shared/tests/new.py", "?? skills/_shared/tests/new.py"]
    # ignored line + staged line carry no `?? ` prefix; only the last untracked line is picked up
    assert check_stray_files.classify(lines) == ["skills/_shared/tests/new.py"]


def test_backslash_paths_are_normalized():
    assert check_stray_files.classify(["?? docs\\raw\\dump.md"]) == ["docs/raw/dump.md"]


def test_exclusion_constant_matches_expected_set():
    assert check_stray_files.EXCLUDED_PREFIXES == (
        "temp/",
        ".agents/",
        ".dsh/",
        ".opencode/",
        "openspec/changes/",
    )


def test_collect_stray_files_is_importable_and_pure(tmp_path):
    """判定主体可被引擎消费：返回清单、不自行退出（退出码语义留 `__main__`）。"""
    import subprocess

    root = tmp_path
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    (root / "stray.txt").write_text("x\n", encoding="utf-8")
    (root / "temp").mkdir()
    (root / "temp" / "ok.txt").write_text("x\n", encoding="utf-8")
    assert check_stray_files.collect_stray_files(root) == ["stray.txt"]


def test_collect_stray_files_raises_on_non_git(tmp_path):
    """非 git 目录抛 RuntimeError（由调用方降级，不在判据内吞掉）。"""
    import pytest

    with pytest.raises(RuntimeError):
        check_stray_files.collect_stray_files(tmp_path)
