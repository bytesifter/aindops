#!/usr/bin/env python3
"""worktree_branch_changes.py 单元测试（pytest）。

覆盖「worktree 携带的 changes」识别口径与三态结论：
  - 游离态 + 未跟踪 change 目录 -> 命中（原缺陷：命名 ∪ diff 皆空 -> []）
  - `archive/` 排除；无 `.openspec.yaml` 目录不命中
  - 基线带来的**干净** change 不计入（避免把 master 滞留的未完成 change 误判为本 worktree 携带）
  - verdict：空集 -> undecidable；total 0 -> undecidable；未完成 -> incomplete；全完成 -> complete
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_branch_changes as wbc  # noqa: E402


def _git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )


def _init_repo(root):
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "t@example.com")
    _git(root, "config", "user.name", "t")
    (root / "README.md").write_text("x", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "init")


def _mk_change(root, name, tracked=False, with_yaml=True):
    d = root / "openspec" / "changes" / name
    d.mkdir(parents=True, exist_ok=True)
    if with_yaml:
        (d / ".openspec.yaml").write_text("schema: spec-driven\n", encoding="utf-8")
    (d / "tasks.md").write_text("- [ ] 1.1 实现\n", encoding="utf-8")
    if tracked:
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", f"add {name}")
    return d


def test_untracked_change_hit_in_detached_worktree(tmp_path):
    """游离态 + 未跟踪 change 目录 -> 命中（原缺陷：返回空集）。"""
    _init_repo(tmp_path)
    _git(tmp_path, "checkout", "-q", "--detach", "HEAD")
    _mk_change(tmp_path, "foo", tracked=False)

    assert wbc.branch_name(str(tmp_path)) == ""          # 游离态
    assert wbc.diff_changes(str(tmp_path), "HEAD") == set()
    assert wbc.worktree_changes(tmp_path) == {"foo"}     # 工作树来源命中


def test_archive_excluded(tmp_path):
    """`archive/` 目录不命中。"""
    _init_repo(tmp_path)
    _mk_change(tmp_path, "archive/2026-01-01-old", tracked=False)
    assert wbc.worktree_changes(tmp_path) == set()


def test_dir_without_openspec_yaml_not_hit(tmp_path):
    """无 `.openspec.yaml` 的目录不命中（避免误命中同名普通目录）。"""
    _init_repo(tmp_path)
    _mk_change(tmp_path, "bar", tracked=False, with_yaml=False)
    assert wbc.worktree_changes(tmp_path) == set()


def test_clean_tracked_change_not_counted(tmp_path):
    """基线带来且干净的 change 不计入（不把 master 滞留 change 误判为本 worktree 携带）。"""
    _init_repo(tmp_path)
    _mk_change(tmp_path, "inherited", tracked=True)   # 已提交、工作区干净
    assert wbc.worktree_changes(tmp_path) == set()


def test_diff_changes_parses_and_excludes_archive(monkeypatch):
    """diff 输出解析：取 openspec/changes/<name>/ 直接子目录，排除 archive/。"""
    def fake_git(dirpath, *args):
        assert "master...HEAD" in args
        return 0, (
            "src/a.ts\n"
            "openspec/changes/foo/tasks.md\n"
            "openspec/changes/bar/proposal.md\n"
            "openspec/changes/archive/2026-01-01-old/spec.md\n"
        ), ""

    monkeypatch.setattr(wbc, "git", fake_git)
    assert wbc.diff_changes("D:/wt", "master") == {"foo", "bar"}


def test_collect_non_feature_no_diff_is_undecidable(monkeypatch):
    """非 feature 分支且无 diff / 无工作树改动 -> 空集 -> undecidable（非「全部 complete」）。"""
    monkeypatch.setattr(wbc, "branch_name", lambda d: "master")
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, o="openspec": ({}, "cli"))
    r = wbc.collect("D:/wt", "master")
    assert r["changes"] == []
    assert r["verdict"] == "undecidable"


def test_collect_unknown_status_is_undecidable(monkeypatch):
    """change 目录存在但不在 openspec list 中 -> status unknown -> undecidable。"""
    monkeypatch.setattr(wbc, "branch_name", lambda d: "feature/z")
    monkeypatch.setattr(wbc, "_change_dir_exists", lambda d, n, rel=wbc.CHANGES_REL: True)
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, o="openspec": ({}, "cli"))
    r = wbc.collect("D:/wt", "master")
    assert r["changes"] == [{
        "change": "z", "status": "unknown",
        "total": 0, "done": 0, "incomplete": 0, "source": "branch",
    }]
    assert r["verdict"] == "undecidable"


def test_collect_branch_name_without_dir_is_phantom(monkeypatch):
    """分支名像 change 但目录不存在 -> 记 phantom，不参与 verdict（D1/D2）。"""
    monkeypatch.setattr(wbc, "branch_name", lambda d: "feature/ghost")
    monkeypatch.setattr(wbc, "_change_dir_exists", lambda d, n, rel=wbc.CHANGES_REL: False)
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(wbc, "change_statuses_with_source", lambda d, o="openspec": ({}, "cli"))
    r = wbc.collect("D:/wt", "master")
    assert r["changes"] == []
    assert r["phantom"] == [{"name": "ghost", "source": "branch-name"}]
    assert r["verdict"] == "undecidable"
    assert "phantom" in r["reason"]


def test_collect_phantom_does_not_block_complete(monkeypatch):
    """phantom 存在但真实集全部 complete -> verdict 仍 complete。"""
    monkeypatch.setattr(wbc, "branch_name", lambda d: "feature/ghost")
    monkeypatch.setattr(wbc, "_change_dir_exists", lambda d, n, rel=wbc.CHANGES_REL: n == "a")
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: {"a"})
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(
        wbc, "change_statuses_with_source",
        lambda d, o="openspec": ({"a": {"status": "complete", "total": 3, "done": 3}}, "cli"),
    )
    r = wbc.collect("D:/wt", "master")
    assert [c["change"] for c in r["changes"]] == ["a"]
    assert r["phantom"] == [{"name": "ghost", "source": "branch-name"}]
    assert r["verdict"] == "complete"


def test_collect_iteration_footer_adds_changes(monkeypatch, tmp_path):
    """迭代页脚 `**change 清单**` 声明的 change 入携带集；未建者记 phantom（D3）。"""
    readme = tmp_path / "dev-notes/feature/2026.11.22-demo/README.md"
    readme.parent.mkdir(parents=True)
    readme.write_text("# 迭代\n\n**change 清单**：`ch-a`、`ch-b`\n", encoding="utf-8")
    monkeypatch.setattr(wbc, "branch_name", lambda d: "feature/demo")
    monkeypatch.setattr(wbc, "_change_dir_exists", lambda d, n, rel=wbc.CHANGES_REL: n == "ch-a")
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(
        wbc, "change_statuses_with_source",
        lambda d, o="openspec": ({"ch-a": {"status": "complete", "total": 2, "done": 2}}, "cli"),
    )
    r = wbc.collect(tmp_path, "master")
    assert [c["change"] for c in r["changes"]] == ["ch-a"]
    assert r["phantom"] == [
        {"name": "demo", "source": "branch-name"},
        {"name": "ch-b", "source": "iteration-footer", "note": "声明了但未建"},
    ]
    assert r["verdict"] == "complete"


def test_iter_declared_changes_invalid_separator(tmp_path):
    """页脚含非法分隔符（`/`）-> 名字不入清单且 error 可读（F-150）。"""
    readme = tmp_path / "dev-notes/feature/2026.11.22-demo/README.md"
    readme.parent.mkdir(parents=True)
    readme.write_text("# 迭代\n\n**change 清单**：ch-a/ch-b\n", encoding="utf-8")
    items, err = wbc.iter_declared_changes(tmp_path, "demo")
    assert items == []
    assert err and "非法分隔符" in err


def test_collect_footer_invalid_separator_reports(monkeypatch, tmp_path):
    """非法分隔符的页脚：名字不误纳，error 进 collect 的 reason（F-150）。"""
    readme = tmp_path / "dev-notes/feature/2026.11.22-demo/README.md"
    readme.parent.mkdir(parents=True)
    readme.write_text("# 迭代\n\n**change 清单**：ch-a/ch-b\n", encoding="utf-8")
    monkeypatch.setattr(wbc, "branch_name", lambda d: "feature/demo")
    monkeypatch.setattr(wbc, "_change_dir_exists", lambda d, n, rel=wbc.CHANGES_REL: False)
    monkeypatch.setattr(wbc, "diff_changes", lambda d, b: set())
    monkeypatch.setattr(wbc, "worktree_changes", lambda d, rel=wbc.CHANGES_REL: set())
    monkeypatch.setattr(
        wbc, "change_statuses_with_source",
        lambda d, o="openspec": ({}, "cli"),
    )
    r = wbc.collect(tmp_path, "master")
    assert r["changes"] == []                      # 页脚名字未被误纳
    assert [p["name"] for p in r["phantom"]] == ["demo"]
    assert "非法分隔符" in r["reason"]


def test_footer_split_same_across_consumers(tmp_path):
    """同一页脚文本：门禁与携带集两入口解析出同一集合（F-150 D3）。"""
    import worktree_merge_check as wmc

    iter_dir = tmp_path / "dev-notes" / "feature" / "2026.11.08-demo"
    iter_dir.mkdir(parents=True)
    for sep in (", ", "，", "、"):
        (iter_dir / "README.md").write_text(
            "# 迭代\n\n**批次**：2026.11.08\n**change 清单**：a" + sep + "b" + sep + "c\n",
            encoding="utf-8",
        )
        gate_items = wmc.read_iter_declaration(str(iter_dir))[1]
        carried_items, err = wbc.iter_declared_changes(tmp_path, "demo")
        assert err is None
        assert gate_items == carried_items == ["a", "b", "c"]


def test_named_change():
    """命名匹配：仅 `feature/<change>` 取值。"""
    assert wbc.named_change("feature/add-dark-mode") == "add-dark-mode"
    assert wbc.named_change("master") is None
    assert wbc.named_change("") is None


def test_verdict_empty_is_undecidable():
    """空集 -> undecidable（[禁止] 以空集表达「全部 complete」）。"""
    v, reason = wbc.verdict_of([])
    assert v == "undecidable"
    assert "空集" in reason


def test_verdict_zero_total_is_undecidable():
    """tasks.md 缺失（total 0）-> undecidable，而非 complete。"""
    v, _ = wbc.verdict_of([
        {"change": "c", "status": "complete", "total": 0, "done": 0, "incomplete": 0},
    ])
    assert v == "undecidable"


def test_verdict_incomplete_and_complete():
    """未完成 -> incomplete；全完成 -> complete。"""
    v, _ = wbc.verdict_of([
        {"change": "a", "status": "in-progress", "total": 3, "done": 1, "incomplete": 2},
    ])
    assert v == "incomplete"
    v, _ = wbc.verdict_of([
        {"change": "a", "status": "complete", "total": 3, "done": 3, "incomplete": 0},
        {"change": "b", "status": "complete", "total": 1, "done": 1, "incomplete": 0},
    ])
    assert v == "complete"


def test_collect_merges_sources(tmp_path, monkeypatch):
    """collect 合并命名 / diff / 工作树三来源并附 verdict。"""
    _init_repo(tmp_path)
    _git(tmp_path, "checkout", "-q", "-b", "feature/named")
    _mk_change(tmp_path, "named", tracked=True)       # 命名 + diff 来源
    _mk_change(tmp_path, "loose", tracked=False)      # 工作树来源（未跟踪）

    monkeypatch.setattr(
        wbc, "change_statuses_with_source",
        lambda d, b="openspec": ({
            "named": {"status": "complete", "total": 2, "done": 2},
            "loose": {"status": "in-progress", "total": 4, "done": 1},
        }, "cli"),
    )
    r = wbc.collect(str(tmp_path), base="HEAD")
    got = {c["change"]: c for c in r["changes"]}
    assert set(got) == {"named", "loose"}
    assert got["named"]["incomplete"] == 0
    assert got["loose"]["incomplete"] == 3
    assert r["verdict"] == "incomplete"

def test_branch_ledger_classifies_merged_and_orphan(tmp_path):
    """台账：已并入 base -> A；有迭代目录 -> B；孤儿 -> C；每条带尖端 SHA。"""
    import subprocess
    def git(*args):
        return subprocess.run(["git", "-C", str(tmp_path), *args], check=True,
                              capture_output=True, text=True)
    git("init", "-q")
    git("config", "user.email", "ledger@example.invalid")
    git("config", "user.name", "ledger-test")
    git("commit", "-q", "--allow-empty", "-m", "base")
    git("checkout", "-q", "-b", "feature/merged-1")
    git("commit", "-q", "--allow-empty", "-m", "m1")
    git("checkout", "-q", "master")
    git("merge", "-q", "--no-ff", "feature/merged-1", "-m", "merge")
    git("checkout", "-q", "-b", "feature/with-scene")
    (tmp_path / "dev-notes" / "feature" / "2026.11.10-with-scene").mkdir(parents=True)
    (tmp_path / "dev-notes" / "feature" / "2026.11.10-with-scene" / "README.md").write_text(
        "# x\n", encoding="utf-8")
    git("add", "-A"); git("commit", "-q", "-m", "scene")
    git("checkout", "-q", "-b", "feature/orphan")
    git("commit", "-q", "--allow-empty", "-m", "o1")
    ledger = wbc.branch_ledger(tmp_path)
    by = {e["branch"]: e for e in ledger["entries"]}
    assert by["feature/merged-1"]["class"] == "A"
    assert by["feature/with-scene"]["class"] == "B"
    assert by["feature/orphan"]["class"] == "C"
    assert all(len(e["sha"]) >= 7 for e in ledger["entries"])
    assert ledger["counts"]["A"] >= 1