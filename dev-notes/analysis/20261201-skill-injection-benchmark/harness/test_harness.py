"""harness 前缀拼装单测：两臂只在 explore 注入次数不同，正文逐字节相同。"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import driver  # noqa: E402


def _prompts():
    return json.loads((pathlib.Path(__file__).resolve().parent / "prompts.json").read_text(encoding="utf-8"))


def test_prompts_structure():
    prompts = _prompts()
    assert prompts["turn_count"] == 15
    assert len(prompts["turns"]) == 15
    assert [t["turn"] for t in prompts["turns"]] == list(range(1, 16))
    assert [t["turn"] for t in prompts["turns"] if t["stage"] == "explore"] == list(range(1, 13))
    assert prompts["turns"][12]["stage"] == "propose"
    assert prompts["turns"][13]["stage"] == "apply"


def test_prefix_rules():
    prompts = _prompts()
    turns = {t["turn"]: t for t in prompts["turns"]}
    # A 臂：12 轮 explore 全部带前缀；B 臂只第 1 轮带
    for index in range(1, 13):
        assert driver.compose_prompt("A", turns[index], prompts).startswith(prompts["prefixes"]["explore"])
    assert driver.compose_prompt("B", turns[1], prompts).startswith(prompts["prefixes"]["explore"])
    for index in range(2, 13):
        assert not driver.compose_prompt("B", turns[index], prompts).startswith("/")
    # 迁移轮两臂一致
    assert driver.compose_prompt("A", turns[13], prompts) == driver.compose_prompt("B", turns[13], prompts)
    assert driver.compose_prompt("A", turns[14], prompts) == driver.compose_prompt("B", turns[14], prompts)
    assert driver.compose_prompt("A", turns[15], prompts) == driver.compose_prompt("B", turns[15], prompts)


def test_prefix_stripped_text_identical():
    prompts = _prompts()
    for turn in prompts["turns"]:
        a_text = driver.compose_prompt("A", turn, prompts)
        b_text = driver.compose_prompt("B", turn, prompts)
        a_stripped = driver.strip_prefix(a_text, prompts["prefixes"])
        b_stripped = driver.strip_prefix(b_text, prompts["prefixes"])
        assert a_stripped == b_stripped == turn["text"]


def test_changed_paths_keeps_first_status_char():
    raw = " M README.md\n M src/taskq/cli.py\n?? openspec/changes/\n"
    assert driver.changed_paths(raw) == ["README.md", "src/taskq/cli.py", "openspec/changes/"]


def test_expected_injections():
    prompts = _prompts()
    a = driver.expected_injections("A", prompts)
    b = driver.expected_injections("B", prompts)
    assert a == {
        "openspec-explore": 12,
        "openspec-propose": 1,
        "openspec-apply-change": 2,
    }
    assert b == {
        "openspec-explore": 1,
        "openspec-propose": 1,
        "openspec-apply-change": 2,
    }
