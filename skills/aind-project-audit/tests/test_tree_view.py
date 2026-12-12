# -*- coding: utf-8 -*-
"""树视图引擎单元测试（fixture 迷你仓，无 git 依赖）。

覆盖：六种边形态正反例、占位声明三形态、孤立 / 断层 / 叶缺 / 候选对四判定、
多源互检 diff、config 声明 diff、--json CLI schema。
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import tree_view  # noqa: E402

DEFAULTS_YAML = """\
audit:
  tree_view:
    shingle_similarity: 0.3
    shingle_ngram: 3
    candidate_pool_cap: 10
    scan_scope:
      - "norms/"
      - "docs/"
      - "skills/"
      - "AGENTS.md"
    exclude:
      - "dev-notes/"
      - "openspec/"
      - "articles/"
      - ".dsh/"
"""

DUP_TEXT = """\
# 主题 X

树视图引擎读取配置文件并输出候选对，判定孤立与断层。
本篇终点：讲清配置文件如何被引擎读取。
"""


@pytest.fixture()
def fixture_repo(tmp_path):
    r = tmp_path
    (r / "norms" / "core").mkdir(parents=True)
    (r / "norms" / "flow").mkdir(parents=True)
    (r / "docs" / "architecture").mkdir(parents=True)
    (r / "docs" / "concepts").mkdir(parents=True)
    (r / "docs" / "technical").mkdir(parents=True)
    (r / "docs" / "reference").mkdir(parents=True)
    (r / "skills" / "aind-alpha").mkdir(parents=True)
    (r / "deploy").mkdir()
    (r / "openspec" / "changes" / "archive" / "2026-01-01-add-leaf").mkdir(parents=True)

    # 边形态 1：markdown 链接（AGENTS.md → norms/core/writing.md）
    (r / "AGENTS.md").write_text(
        "# 路由\n\n- [写作](norms/core/writing.md)\n"
        "- 取值 `norms/core/placeholder.md`\n"
        "- 技能 `aind-alpha`\n",
        encoding="utf-8")
    # 边形态 2：backtick 路径提及（norms 文件提及 docs 文件，跨目录入边）
    (r / "norms" / "core" / "writing.md").write_text(
        "# 写作\n\n技术方案见 `docs/technical/tech.md`，锚 `docs/technical/tech.md` §1。\n",
        encoding="utf-8")
    # 边形态 3：§锚（随 backtick 同token覆盖）
    # 孤立：无任何入边、无占位声明
    (r / "norms" / "core" / "orphan.md").write_text("# 孤儿\n\n没有任何文件提到我。\n",
                                                    encoding="utf-8")
    # 占位声明形态①：正文显式「未实现」（零入边节点，豁免孤立判定）
    (r / "norms" / "core" / "placeholder2.md").write_text("# 占位能力\n\n本能力未实现，占位。\n",
                                                          encoding="utf-8")
    # 占位声明形态②：charter §七 式占位桩（根 exempt，双重豁免）
    (r / "docs" / "charter.md").write_text("# 章程\n\n## 七、发布环（未建）\n\n占位桩。\n",
                                           encoding="utf-8")
    # 边形态 4：根 exempt（架构文档为根，无入边不判孤立）
    (r / "docs" / "architecture" / "sys.md").write_text("# 架构\n\n系统概览。\n",
                                                        encoding="utf-8")
    # 候选对：同父目录（docs/concepts）高相似双写（三篇，供 cap 截断用例）
    (r / "docs" / "concepts" / "dup1.md").write_text(DUP_TEXT, encoding="utf-8")
    (r / "docs" / "concepts" / "dup2.md").write_text(DUP_TEXT.replace("X", "Y"),
                                                     encoding="utf-8")
    (r / "docs" / "concepts" / "dup3.md").write_text(DUP_TEXT.replace("配置", "设置"),
                                                     encoding="utf-8")
    (r / "docs" / "technical" / "tech.md").write_text("# 技术方案\n\n实现。\n",
                                                       encoding="utf-8")
    # 边形态 5：映射表行（norms/flow/AGENTS-docs-flow.md §二 式表格）
    (r / "norms" / "flow" / "AGENTS-docs-flow.md").write_text(
        "# 文档流程\n\n## 二、变更-文档映射规则\n\n"
        "| 变更类型 | 判断关键词 | 必须修改的文档 |\n"
        "|---|---|---|\n"
        "| 技术方案变更 | 技术方案 | `docs/technical/tech.md` 对应文件 |\n"
        "| 缺失行 | 缺失 | `docs/gone.md` 对应文件 |\n",
        encoding="utf-8")
    # 边形态 6：config context 目录声明（phantom-dir 声明了不存在；deploy/ 存在未声明）
    (r / "openspec" / "config.yaml").write_text(
        "schema: spec-driven\ncontext: |\n"
        "  norms/    规则体系\n"
        "  docs/     文档\n"
        "  phantom-dir/  幻影目录\n",
        encoding="utf-8")
    # 成员投影：mode-matrix 计数与 skills 实数一致（1 = 1）
    (r / "docs" / "reference" / "mode-matrix.md").write_text(
        "# mode 矩阵\n\n- 1 个 `aind-*` skill 的查表。\n", encoding="utf-8")
    (r / "skills" / "aind-alpha" / "SKILL.md").write_text("---\nname: alpha\n---\n\n正文\n",
                                                          encoding="utf-8")
    # 多源互检：AGENTS.md 提 writing+placeholder；norm-map 提 writing+orphan（两源 diff）
    (r / "docs" / "reference" / "norm-map.md").write_text(
        "# 规范地图\n\n| 写作 | `norms/core/writing.md` | core | - | - |\n"
        "| 孤儿 | `norms/core/orphan.md` | core | - | - |\n", encoding="utf-8")
    # 叶在位：归档 change 声称产物一存在一缺失
    (r / "openspec" / "changes" / "archive" / "2026-01-01-add-leaf" / "tasks.md").write_text(
        "# Tasks\n\n- [x] 1.1 写 `docs/technical/tech.md`\n"
        "- [x] 1.2 写 `skills/leaf-missing.py`\n", encoding="utf-8")
    # 取值面（引擎读此段）
    (r / "norms" / "agents-defaults.yaml").write_text(DEFAULTS_YAML, encoding="utf-8")
    return r


def test_config_source_defaults(fixture_repo):
    cfg, source = tree_view.load_config(fixture_repo)
    assert source == "defaults"
    assert cfg["shingle_similarity"] == 0.3


def test_config_source_fallback(tmp_path):
    cfg, source = tree_view.load_config(tmp_path)
    assert source == "fallback"
    assert "shingle_similarity" in cfg


def test_orphan_detected_placeholder_exempt_root_exempt(fixture_repo):
    view = tree_view.collect(fixture_repo)
    orphans = {o["node"]: o for o in view["orphans"] if o["finding"]}
    assert "norms/core/orphan.md" in orphans
    # 占位声明豁免（形态①：正文显式未实现，零入边节点）
    ph = next(o for o in view["orphans"] if o["node"] == "norms/core/placeholder2.md")
    assert ph["finding"] is False and ph["placeholder"] is True
    # 根豁免（形态②：charter 占位桩 + 架构为根）
    assert all(o["node"] != "docs/charter.md" for o in view["orphans"])
    assert all(o["node"] != "docs/architecture/sys.md" for o in view["orphans"])


def test_edges_in_degree(fixture_repo):
    view = tree_view.collect(fixture_repo)
    deg = {e["target"]: e["in_degree"] for e in view["in_degree"]}
    # 形态 1：markdown 链接
    assert deg.get("norms/core/writing.md", 0) >= 1
    # 形态 2/3：backtick 路径 + §锚同 token（跨目录入边）
    assert deg.get("docs/technical/tech.md", 0) >= 1
    # 形态 6（成员投影）：skill 目录名提及 → SKILL.md 入边
    assert deg.get("skills/aind-alpha/SKILL.md", 0) >= 1


def test_multi_source_diffs(fixture_repo):
    view = tree_view.collect(fixture_repo)
    ms = view["multi_source"]
    assert ms["sources_ok"] is True
    flat = " ".join(d["detail"] for d in ms["diffs"])
    assert "placeholder.md" in flat and "orphan.md" in flat


def test_mapping_gap(fixture_repo):
    view = tree_view.collect(fixture_repo)
    gaps = [g["target"] for g in view["mapping_gaps"]]
    assert "docs/gone.md" in gaps
    assert "docs/technical/tech.md" not in gaps


def test_config_decl_diff(fixture_repo):
    view = tree_view.collect(fixture_repo)
    cd = view["config_decl"]
    assert "phantom-dir/" in cd["declared_missing"]
    assert "deploy/" in cd["existing_undeclared"]


def test_skill_count_match_and_mismatch(fixture_repo):
    view = tree_view.collect(fixture_repo)
    sc = view["multi_source"]["skill_count"]
    assert sc["declared"] == 1 and sc["actual"] == 1 and sc["match"] is True
    mm = fixture_repo / "docs" / "reference" / "mode-matrix.md"
    mm.write_text("- 2 个 `aind-*` skill 的查表。\n", encoding="utf-8")
    view2 = tree_view.collect(fixture_repo)
    sc2 = view2["multi_source"]["skill_count"]
    assert sc2["match"] is False and sc2["declared"] == 2


def test_leaves_presence(fixture_repo):
    view = tree_view.collect(fixture_repo)
    lv = view["leaves"]
    assert lv["checked_dirs"] == 1
    assert "skills/leaf-missing.py" in lv["missing"]
    assert "docs/technical/tech.md" in lv["present"]


def test_candidate_pool_and_cap(fixture_repo):
    view = tree_view.collect(fixture_repo)
    pool = view["candidates"]
    pair = next((p for p in pool["pairs"]
                 if {"docs/concepts/dup1.md", "docs/concepts/dup2.md"}
                 <= {p["a"], p["b"]}), None)
    assert pair is not None and pair["similarity"] >= 0.3
    assert pool["pool_size"] >= 1
    # cap：上限 1，预筛池 3 对（dup1/2/3 两两）→ 截断并记 cap_hit
    cfg, _ = tree_view.load_config(fixture_repo)
    cfg2 = dict(cfg, candidate_pool_cap=1)
    view2 = tree_view.collect(fixture_repo, cfg2)
    assert view2["candidates"]["pool_size"] == 1
    assert view2["candidates"]["cap_hit"] is True


def test_cli_json_schema(fixture_repo):
    out = subprocess.run(
        [sys.executable, str(SCRIPTS / "tree_view.py"), "--root", str(fixture_repo),
         "--format", "json"],
        capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert out.returncode == 0
    data = json.loads(out.stdout)
    for section in ("multi_source", "orphans", "leaves", "candidates", "snapshot"):
        assert section in data, section
    assert "pool_size" in data["candidates"]
    assert data["snapshot"]["nodes_count"] > 0
