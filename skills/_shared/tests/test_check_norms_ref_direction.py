#!/usr/bin/env python3
"""check_norms.py 引用方向检查（norm-ref-direction）单元测试（pytest）。

三态用例（M9 引用方向条件，根 AGENTS.md §六.4；fill-concept-doc-norm-gaps 任务 5.2）：
① 「本地完整表述 + 分工注记」形态 → 合规（无 finding）
② 非触发型加载文件承载式引用触发型加载文件（模态 token + 触发型加载引用、无豁免注记）→ warning 清单
③ 纯导航「见 X」（无模态 token）→ 豁免（无 finding）

fixture 造临时规范树：根 AGENTS.md §二 声明触发型加载（AGENTS-article.md），
norms/ 下放触发型加载文件与被检文件；直调 check_ref_direction，不跑全量检查器。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_norms  # noqa: E402

ROOT_AGENTS = "\n".join([
    "# AGENTS.md 路由表",
    "## 二、规范体系",
    "### 2.1 归属层",
    "",
    "| 层 | 主体 | 定义与判据 | 偏离权 | 基址 |",
    "|---|---|---|---|---|",
    "| 核心层 `core` | AINDops | 原则 | 无 | `norms/core/` |",
    "",
    "### 2.2 成员与加载条件",
    "",
    "| 层 | 文件 | 用途 | 加载条件 |",
    "|------|------|----------|----------|",
    "| 核心层 | ./AGENTS.md | 路由表 | 无条件 |",
    "| 团队层 | ./norms/team/AGENTS-article.md | 技术文章写作规范 | 触发：存在 articles/ 产物 |",
    "",
    "## 三、使用方式",
    "",
    "正文",
])

ARTICLE_MD = "# AGENTS-article.md 技术文章写作规范\n\n正文\n"


def make_root(tmp_path, docs_lines, root_sec2_lines=None):
    """造临时规范树：根 AGENTS.md（§二 含触发型加载声明）+ article + docs。"""
    body = ROOT_AGENTS
    if root_sec2_lines:
        body = body.replace(
            "## 三、使用方式", "\n".join(root_sec2_lines) + "\n\n## 三、使用方式"
        )
    (tmp_path / "AGENTS.md").write_text(body, encoding="utf-8")
    nd = tmp_path / "norms" / "core"
    nd.mkdir(parents=True)
    (nd / "AGENTS-article.md").write_text(ARTICLE_MD, encoding="utf-8")
    (nd / "AGENTS-docs.md").write_text(
        "# AGENTS-docs.md 文档规范\n\n" + "\n".join(docs_lines) + "\n",
        encoding="utf-8",
    )
    return tmp_path


def run_check(root):
    findings = []
    check_norms.check_ref_direction(root, check_norms.norm_files(root), findings)
    return findings


# ---- ① 本地完整表述 + 分工注记 → 合规 ----

def test_ref_direction_selfcontained_ok(tmp_path):
    root = make_root(tmp_path, [
        "- 出处闸门（本条为正文的本地完整表述；articles 的闸门权威仍是 "
        "`./norms/team/AGENTS-article.md` §3.4，两者按产物分工、互不替代）："
        "正文每个断言 [必须] 属三类之一。",
    ])
    assert run_check(root) == []


# ---- ② 承载式引用触发型加载文件 → warning 清单 ----

def test_ref_direction_bearing_flagged(tmp_path):
    root = make_root(tmp_path, [
        "- [必须] 出处三类判据以 `./norms/team/AGENTS-article.md` §3.4 为准，三类皆不属则删。",
    ])
    findings = run_check(root)
    assert len(findings) == 1
    f = findings[0]
    assert f["rule"] == "norm-ref-direction"
    assert f["severity"] == "warning"
    assert "AGENTS-article.md" in f["issue"]
    assert f["file"].endswith("AGENTS-docs.md")


# ---- ③ 纯导航「见 X」→ 豁免 ----

def test_ref_direction_navigation_exempt(tmp_path):
    root = make_root(tmp_path, [
        "- 骨架参考见 `./norms/team/AGENTS-article.md` §3.2。",
        "- 术语索引：`./norms/team/AGENTS-article.md` §3.4。",
    ])
    assert run_check(root) == []


# ---- 零误报守护：模态与「见 X」同行并存、§二路由表声明面 ----

def test_ref_direction_nav_prefix_with_modal_exempt(tmp_path):
    root = make_root(tmp_path, [
        "- [必须] 以被测单位计量义务（声明 schema 见 `./norms/team/AGENTS-article.md` §3.4）。",
    ])
    assert run_check(root) == []


def test_ref_direction_routing_table_exempt(tmp_path):
    root = make_root(tmp_path, [], root_sec2_lines=[
        "| **./norms/team/AGENTS-article.md** | 文章规范（[禁止] 空壳章节） | 存在 articles/ 时 |",
    ])
    assert run_check(root) == []


# ---- 括号内条款定位引用 → 豁免 ----

def test_ref_direction_in_paren_exempt(tmp_path):
    root = make_root(tmp_path, [
        "- [禁止] 借用部署域实体「应用」（`./norms/team/AGENTS-article.md` §3.4）作计量锚。",
        "- 缺口判 fail（fail-closed，与 `./norms/team/AGENTS-article.md` §3.4 核对同构），[禁止] 记入跳过。",
    ])
    assert run_check(root) == []
