#!/usr/bin/env python3
"""worktree_mirror_check.py 单元测试（pytest）。

真实仓库覆盖相等 / 不等 / 存疑三态与 clean；monkeypatch 覆盖 git 失败存疑路径。
fixture：master 在 c2 前进（f.txt v1->v2），wt2 停在 c1——在 wt2 写入与 master 相同
内容即复刻「滞后副本 dirty 面」（陷阱 3 姊妹面）。

[必须] 存疑一律不静默作废：存疑且无决定性不等 -> undecidable，[禁止] 判 mirror。
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_mirror_check as wmc  # noqa: E402


def _git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )


def _init_repo_with_wt2(root):
    """master 在 c2（f.txt=v2）；wt2（feature/mirror）停在 c1（f.txt=v1）。"""
    repo = root / "repo"
    wt2 = root / "wt2"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    _git(repo, "config", "core.autocrlf", "false")  # 指纹对照确定性，不引入 CRLF 变量
    (repo / "f.txt").write_text("v1", encoding="utf-8")
    (repo / "README.md").write_text("r1", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c1")
    _git(repo, "worktree", "add", "-b", "feature/mirror", str(wt2), "HEAD")
    (repo / "f.txt").write_text("v2", encoding="utf-8")       # master 前进到 c2
    (repo / "README.md").write_text("r2", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c2 master move")
    return repo, wt2


def test_mirror_all_dirty_content_equals_master(tmp_path):
    """相等态：wt2 的 dirty 内容逐文件等于 master blob -> mirror（E4 候选）。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "f.txt").write_text("v2", encoding="utf-8")   # 与 master c2 相同（滞后副本面）
    (wt2 / "README.md").write_text("r2", encoding="utf-8")  # 与 master 相同（过程残留）
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "mirror"
    assert r["dirty_count"] == 2 and r["equal"] == 2 and r["compared"] == 2
    assert r["mismatched"] == [] and r["uncertain"] == []
    assert "E4 候选" in r["reason"]


def test_not_mirror_content_differs(tmp_path):
    """不等态：内容指纹不等（真实修改）-> not-mirror，dirty 信号成立。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "f.txt").write_text("v3", encoding="utf-8")   # 与 master v2 不同
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "not-mirror"
    assert {"path": "f.txt", "why": "内容指纹不等（真实修改）"} in r["mismatched"]


def test_not_mirror_master_absent(tmp_path):
    """不等态：untracked 新文件在 master 无此 blob -> not-mirror。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "new.txt").write_text("brand new", encoding="utf-8")
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "not-mirror"
    assert {"path": "new.txt", "why": "master 无此 blob（新增内容）"} in r["mismatched"]


def test_not_mirror_deleted_file(tmp_path):
    """不等态：侧删 master 有的 tracked 文件 -> not-mirror。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "README.md").unlink()
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "not-mirror"
    assert {"path": "README.md", "why": "worktree 侧删除、master 侧存在"} in r["mismatched"]


def test_not_mirror_decisive_beats_partial_equal(tmp_path):
    """部分相等 + 部分不等 -> not-mirror（决定性事实优先）。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "f.txt").write_text("v2", encoding="utf-8")   # 相等
    (wt2 / "new.txt").write_text("x", encoding="utf-8")  # master 无
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "not-mirror" and r["equal"] == 1


def test_rename_entry_not_double_counted(tmp_path):
    """-z 重命名条目：原路径记录被跳过，不产生幻影 dirty 项。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    _git(wt2, "mv", "README.md", "README2.md")
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["dirty_count"] == 1
    assert r["verdict"] == "not-mirror"  # README2.md 在 master 无此 blob
    assert {"path": "README2.md", "why": "master 无此 blob（新增内容）"} in r["mismatched"]


def test_clean_worktree(tmp_path):
    """clean 态：无未提交内容 -> clean（滞后镜像判定不适用）。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    r = wmc.dirty_mirror_verdict(str(wt2), str(repo))
    assert r["verdict"] == "clean" and r["dirty_count"] == 0


def test_undecidable_status_failure(tmp_path):
    """存疑态：git status 失败 -> undecidable，不臆断。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    import worktree_mirror_check as m
    orig = m.git

    def fake_git(dirpath, *args):
        if args[:2] == ("status", "--porcelain"):
            return 128, "", "fatal"
        return orig(dirpath, *args)

    m.git = fake_git
    try:
        r = m.dirty_mirror_verdict(str(wt2), str(repo))
    finally:
        m.git = orig
    assert r["verdict"] == "undecidable"
    assert "dirty 面不可得" in r["reason"]


def test_undecidable_hash_object_failure(tmp_path):
    """存疑态：hash-object 失败且无决定性不等 -> undecidable，[禁止] 判 mirror。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "f.txt").write_text("v2", encoding="utf-8")  # 与 master 相等，但指纹不可得
    import worktree_mirror_check as m
    orig = m.worktree_blob_shas
    m.worktree_blob_shas = lambda d, p: None
    try:
        r = m.dirty_mirror_verdict(str(wt2), str(repo))
    finally:
        m.worktree_blob_shas = orig
    assert r["verdict"] == "undecidable"
    assert any("hash-object 失败" in u["why"] for u in r["uncertain"])
    assert r["verdict"] != "mirror"  # 存疑一律不静默作废 / 不判镜像


def test_undecidable_ls_tree_failure(tmp_path):
    """存疑态：master 侧 ls-tree 失败 -> undecidable。"""
    repo, wt2 = _init_repo_with_wt2(tmp_path)
    (wt2 / "f.txt").write_text("v2", encoding="utf-8")
    import worktree_mirror_check as m
    orig = m.git

    def fake_git(dirpath, *args):
        if args[0] == "ls-tree":
            return 128, "", "fatal"
        return orig(dirpath, *args)

    m.git = fake_git
    try:
        r = m.dirty_mirror_verdict(str(wt2), str(repo))
    finally:
        m.git = orig
    assert r["verdict"] == "undecidable"
    assert any("ls-tree 失败" in u["why"] for u in r["uncertain"])


def test_master_blobs_parses_and_skips_non_blob(tmp_path):
    """ls-tree 解析：blob 入映射；tree / 缺失路径不入映射。"""
    repo, _ = _init_repo_with_wt2(tmp_path)
    (repo / "sub").mkdir()
    (repo / "sub" / "s.txt").write_text("s", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "c3 sub")
    blobs, ok = wmc.master_blobs(str(repo), ["f.txt", "sub", "no-such.txt"])
    assert ok
    assert blobs == {"f.txt": blobs["f.txt"]}  # 仅 f.txt（sub 是 tree，no-such 缺失）
    assert "sub" not in blobs and "no-such.txt" not in blobs
