#!/usr/bin/env python3
"""迭代页脚 `**change 清单**` 切分（共享实现）回归测试（pytest）。

覆盖 change `unify-change-list-separator`（F-150）：
  - 合法分隔闭集：半角逗号 / 全角逗号 / 顿号 -> 同一份名字列表
  - 反引号与空白在名字两侧被剥除
  - 非法分隔符（`/`、`|`）-> items 为空且 error 可读（[禁止] 静默多解）
  - 空原文 -> ([], None)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import dev_notes_layout  # noqa: E402


def test_halfwidth_comma():
    items, err = dev_notes_layout.split_change_list("a, b")
    assert err is None
    assert items == ["a", "b"]


def test_fullwidth_comma():
    items, err = dev_notes_layout.split_change_list("a，b")
    assert err is None
    assert items == ["a", "b"]


def test_ideographic_comma():
    items, err = dev_notes_layout.split_change_list("a、b")
    assert err is None
    assert items == ["a", "b"]


def test_mixed_separators():
    items, err = dev_notes_layout.split_change_list("a, b、c，d")
    assert err is None
    assert items == ["a", "b", "c", "d"]


def test_quotes_and_spaces_trimmed():
    items, err = dev_notes_layout.split_change_list("`a` , `b`")
    assert err is None
    assert items == ["a", "b"]


def test_invalid_separator_rejected():
    for raw in ("a/b", "a|b"):
        items, err = dev_notes_layout.split_change_list(raw)
        assert items == []
        assert err and "非法分隔符" in err


def test_empty_text():
    items, err = dev_notes_layout.split_change_list("")
    assert (items, err) == ([], None)
