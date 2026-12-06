"""台账 doc_header 禁写 skill 名守卫（change deembed-ledger-doc-header-names）。

理由：`doc_header` 由 `ledger.py render` 注入四册 md 投影；一旦内嵌 skill 名，任何
改名 change 都会让投影必须随代码同笔重渲染，经 feature 分支承载即被判
「台账写产物经 feature 分支承载」冲突（`worktree_merge_check.closeout_eligibility`）。
改名请改角色泛称（如「收口 skill」「定级能力」），不要写具体 skill 目录名。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))
import ledger  # noqa: E402

RETIRED = ROOT / "norms" / "core" / "retired-names.yaml"
RETIRED_RE = re.compile(r"-?\s*old:\s*([A-Za-z0-9_-]+)")


def skill_names():
    """现行 skill 目录名（含 SKILL.md 者）∪ 旧名台账 old 值。"""
    names = {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()}
    if RETIRED.is_file():
        names.update(RETIRED_RE.findall(RETIRED.read_text(encoding="utf-8")))
    return sorted(names)


def find_skill_names(text):
    """按完整 token 边界匹配（避免 `aind-*` 通配或更长名字误报）。"""
    hits = []
    for name in skill_names():
        if re.search(rf"(?<![A-Za-z0-9-]){re.escape(name)}(?![A-Za-z0-9-])", text):
            hits.append(name)
    return hits


def test_doc_header_has_no_skill_name():
    assert skill_names(), "skill 名名单为空，守卫失去意义"
    for key, template in ledger.LEDGER_TEMPLATES.items():
        hits = find_skill_names(template["doc_header"])
        assert not hits, (
            f"{key} 册 doc_header 内嵌 skill 名：{hits}；"
            "改角色泛称，见 change deembed-ledger-doc-header-names"
        )


def test_guard_detects_injected_name():
    """守卫自证：合成文本塞入现行 skill 名必须被识别，泛称不得误报。"""
    victims = [n for n in skill_names() if n.startswith("aind-")]
    assert victims, "现行 skill 名名单为空"
    victim = sorted(victims)[0]
    assert find_skill_names(f"示例：feature 侧（`{victim}`）不改本文件。") == [victim]
    assert find_skill_names("示例：feature 侧（收口 skill）不改本文件。") == []
