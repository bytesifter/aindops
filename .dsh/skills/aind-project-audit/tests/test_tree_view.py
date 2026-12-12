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

    # 边形态 1：markdown 链接（AGENTS.md → norms/core/writing.md）+ <lang> 泛型行（枚举 java 缺文件）
    # + §六.4 标题（checker_map 标定用）
    (r / "AGENTS.md").write_text(
        "# 路由\n\n- [写作](norms/core/writing.md)\n"
        "- 取值 `norms/core/placeholder.md`\n"
        "- 技能 `aind-alpha`\n"
        "- 语言默认见 `norms/team/AGENTS-code-<lang>.md`（go / java / ts）\n\n"
        "## 六、体系元规则\n\n### 六.4 引用格式\n",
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
    # 占位声明形态③：retired old 键（and-old-skill 已退役即有归属）
    (r / "norms" / "core" / "retired-names.yaml").write_text(
        "retired:\n  - old: and-old-skill\n    new: aind-alpha\n    since: 2026-12-01\n",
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
    # 占位闭集③：retired old 键豁免节点（and-old-skill ∈ retired old 集）
    (r / "skills" / "and-old-skill").mkdir(parents=True)
    (r / "skills" / "and-old-skill" / "SKILL.md").write_text(
        "---\nname: old\n---\n\n旧 skill\n", encoding="utf-8")
    # C7 推迟：白名单机制测试节点（豁免与否由测试 cfg 决定）
    (r / "norms" / "core" / "keep-me.md").write_text("# 保留候选\n", encoding="utf-8")
    # 团队层语言默认 + 目录 README（互检排除形态）
    (r / "norms" / "team").mkdir(parents=True)
    (r / "norms" / "team" / "AGENTS-code-go.md").write_text("# Go\n", encoding="utf-8")
    (r / "norms" / "team" / "AGENTS-code-ts.md").write_text("# TS\n", encoding="utf-8")
    (r / "norms" / "team" / "README.md").write_text("# 团队层目录说明\n", encoding="utf-8")
    (r / "norms" / "core" / "AGENTS-writing.md").write_text(
        "# 写作\n\n## 四、语言检查\n", encoding="utf-8")
    # 边形态 5 扩展：skill-map §3 源（第五源；§4 占位不计）
    (r / "docs" / "reference" / "skill-map.md").write_text(
        "# skill-map\n\n## 3. skill 清单\n\n| 定义环 | `aind-alpha` |\n\n"
        "## 4. 远期占位\n\n| 占位 | `aind-beta` 未实现 |\n", encoding="utf-8")
    # checker_map fixture：mini check_norms.py CHECKS 表
    ck = r / "skills" / "_shared" / "tests"
    ck.mkdir(parents=True)
    (ck / "check_norms.py").write_text(
        "CHECKS = [\n"
        "    (\"t-good-root\", \"锚可达\", \"根 AGENTS.md §六.4 引用格式\"),\n"
        "    (\"t-good-norm\", \"锚可达\", \"norms/core/AGENTS-writing.md §四 引用\"),\n"
        "    (\"t-noanchor\", \"无锚\", \"纯文字依据\"),\n"
        "    (\"t-bad\", \"锚不可达\", \"根 AGENTS.md §六.99 不可达\"),\n"
        "]\n", encoding="utf-8")
    # 多源互检：AGENTS.md 提 writing+placeholder；norm-map 提 writing+orphan+三语言（两源 diff）
    (r / "docs" / "reference" / "norm-map.md").write_text(
        "# 规范地图\n\n| 写作 | `norms/core/writing.md` | core | - | - |\n"
        "| 孤儿 | `norms/core/orphan.md` | core | - | - |\n"
        "| Go | `norms/team/AGENTS-code-go.md` | team | - | - |\n"
        "| TS | `norms/team/AGENTS-code-ts.md` | team | - | - |\n"
        "| Java | `norms/team/AGENTS-code-java.md` | team | - | - |\n", encoding="utf-8")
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


def test_lang_enum_expansion_and_missing_flagged(fixture_repo):
    view = tree_view.collect(fixture_repo)
    ms = view["multi_source"]
    flat = " ".join(d["detail"] for d in ms["diffs"])
    # 枚举展开：go / ts 实存 → 不入 diff；枚举声明 java 缺文件 → 真阳性入 diff
    assert "AGENTS-code-go.md" not in flat and "AGENTS-code-ts.md" not in flat
    assert "AGENTS-code-java.md" in flat
    assert "<lang>" not in flat


def test_dir_readme_excluded_from_members(fixture_repo):
    view = tree_view.collect(fixture_repo)
    flat = " ".join(d["detail"] for d in view["multi_source"]["diffs"])
    assert "norms/team/README.md" not in flat


def test_skill_map_source(fixture_repo):
    view = tree_view.collect(fixture_repo)
    sm = view["multi_source"]["skill_map"]
    assert sm["declared"] == ["aind-alpha"] and sm["match"] is True
    p = fixture_repo / "docs" / "reference" / "skill-map.md"
    p.write_text(
        "# skill-map\n\n## 3. skill 清单\n\n| x | `aind-alpha` `aind-ghost` |\n",
        encoding="utf-8")
    view2 = tree_view.collect(fixture_repo)
    assert view2["multi_source"]["skill_map"]["match"] is False


def test_retired_old_key_escape(fixture_repo):
    view = tree_view.collect(fixture_repo)
    row = next(o for o in view["orphans"] if o["node"] == "skills/and-old-skill/SKILL.md")
    assert row["finding"] is False and row["placeholder"] is True


def test_whitelist_escape_when_provided(fixture_repo):
    cfg, _ = tree_view.load_config(fixture_repo)
    cfg2 = dict(cfg, whitelist_patterns=["norms/core/keep-*"])
    view = tree_view.collect(fixture_repo, cfg2)
    row = next(o for o in view["orphans"] if o["node"] == "norms/core/keep-me.md")
    assert row["whitelisted"] is True and row["finding"] is False
    # 缺省（无 whitelist_patterns）→ 现状行为：keep-me 为候选
    view3 = tree_view.collect(fixture_repo)
    row3 = next(o for o in view3["orphans"] if o["node"] == "norms/core/keep-me.md")
    assert row3["finding"] is True


def test_checker_map(fixture_repo):
    view = tree_view.collect(fixture_repo)
    cm = view["checker_map"]
    ids = {e["id"] for e in cm["entries"]}
    assert {"t-good-root", "t-good-norm", "t-noanchor", "t-bad"} <= ids
    bad = {u["id"] for u in cm["unresolvable"]}
    assert "t-bad" in bad
    assert "t-good-root" not in bad and "t-good-norm" not in bad
    assert cm["no_anchor"] == 1


def test_baseline_deviation(fixture_repo):
    base = {"snapshot": {"nodes": ["norms/core/a-gone.md", "AGENTS.md"],
                         "edges_count": 10}}
    view = tree_view.collect(fixture_repo, baseline=base)
    dev = view["deviation"]
    assert "norms/core/a-gone.md" in dev["removed_nodes"]
    assert "AGENTS.md" not in dev["removed_nodes"]
    assert dev["added_nodes"]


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
