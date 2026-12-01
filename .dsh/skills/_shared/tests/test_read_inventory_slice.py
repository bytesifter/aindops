#!/usr/bin/env python3
"""read_inventory_slice.py 单元测试（pytest）。

按对象读盘点索引（change scope-aind-shard-inventory-output 3.3）：
工具是**纯文件读取面**，[禁止] 发起任何数据源查询。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import read_inventory_slice  # noqa: E402


def _make_index(tmp_path, face, anchor, payload):
    import json
    import worktree_inventory
    target = Path(tmp_path) / "objects" / face
    target.mkdir(parents=True, exist_ok=True)
    (target / (worktree_inventory.sanitize_anchor(anchor) + ".json")).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_reads_single_object_file(tmp_path, capsys):
    _make_index(tmp_path, "changes", "F-1", {"name": "F-1", "status": "in-progress"})
    rc = read_inventory_slice.main(["--index-dir", str(tmp_path), "--type", "changes", "--anchor", "F-1"])
    out = capsys.readouterr().out
    assert rc == 0
    assert '"F-1"' in out and "in-progress" in out


def test_path_anchor_uses_same_sanitization(tmp_path, capsys):
    anchor = "D:/wt/a"
    _make_index(tmp_path, "git_worktrees", anchor, {"directory": anchor, "branch": "feature/a"})
    rc = read_inventory_slice.main(
        ["--index-dir", str(tmp_path), "--type", "git_worktrees", "--anchor", anchor])
    assert rc == 0
    assert "feature/a" in capsys.readouterr().out


def test_unknown_type_exits_2(tmp_path, capsys):
    rc = read_inventory_slice.main(
        ["--index-dir", str(tmp_path), "--type", "bogus", "--anchor", "x"])
    err = capsys.readouterr().err
    assert rc == 2 and "bogus" in err


def test_type_without_anchor_exits_2(tmp_path, capsys):
    rc = read_inventory_slice.main(
        ["--index-dir", str(tmp_path), "--type", "db_probe", "--anchor", "x"])
    err = capsys.readouterr().err
    assert rc == 2 and "锚点" in err


def test_missing_object_exits_2_with_reason(tmp_path, capsys):
    rc = read_inventory_slice.main(
        ["--index-dir", str(tmp_path), "--type", "changes", "--anchor", "F-404"])
    err = capsys.readouterr().err
    assert rc == 2 and "F-404" in err and "不存在" in err


def test_missing_index_dir_exits_2(tmp_path, capsys):
    rc = read_inventory_slice.main(
        ["--index-dir", str(tmp_path / "nope"), "--type", "changes", "--anchor", "F-1"])
    err = capsys.readouterr().err
    assert rc == 2 and "索引目录" in err
