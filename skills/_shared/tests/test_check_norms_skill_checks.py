#!/usr/bin/env python3
"""check_norms.py skill 侧三检查单元测试（pytest）。

覆盖：纪律头四件套（full / lite 档位各命中与豁免）、复述回潮（关键词无指针行命中 /
指针句豁免 / 标题行豁免）、指针链健康（可达豁免 / 断链命中 / 错锚命中）。
fixture 造临时 skill 目录并显式声明档位，SKILL_STANDARDS 以 monkeypatch 注入，
不触碰真实仓清单；指针链检查用真实 norms/ 做 resolve 目标。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_norms  # noqa: E402

FULL_HEADER = "\n".join([
    "# x 行为标准（skill 内部唯一权威）",
    "> 引用基准：AINDops 仓库根（norms/... 按仓库根解析）。",
    "**边界**：[禁止] 在本文件复述规范规则正文（只可指针）。",
    "正文",
    "**相关文件**：`./norms/core/AGENTS-test.md`（测试判据）",
])
LITE_HEADER = "\n".join([
    "# y 判定权威源",
    "> 引用基准：AINDops 仓库根（norms/... 按仓库根解析）。",
    "判定标准全部在审计执行时从规范文本抽取。",
    "**相关文件**：`./norms/team/AGENTS-article.md`（§3.7 发布红线）",
])


@pytest.fixture()
def skills_dir(tmp_path, monkeypatch):
    """造临时 skill 目录；entries 为 (相对路径, 内容, 档位) 三元组。"""

    def _make(entries):
        standards = []
        for rel, text, tier in entries:
            if text is not None:  # None = 清单登记但不落盘（测登记缺失）
                p = tmp_path / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
            standards.append((rel, tier))
        monkeypatch.setattr(check_norms, "SKILL_STANDARDS", standards)
        return tmp_path

    return _make


# ---- 纪律头检查 ----

def test_discipline_full_ok(skills_dir):
    sd = skills_dir([("a/references/x.md", FULL_HEADER, "full")])
    findings = []
    check_norms.check_discipline_header(sd, findings)
    assert findings == []


def test_discipline_full_missing_boundary(skills_dir):
    bad = FULL_HEADER.replace("[禁止] 在本文件复述规范规则正文（只可指针）。", "")
    sd = skills_dir([("a/references/x.md", bad, "full")])
    findings = []
    check_norms.check_discipline_header(sd, findings)
    assert len(findings) == 1 and "禁复述边界" in findings[0]["issue"]


def test_discipline_lite_ok_without_boundary(skills_dir):
    sd = skills_dir([("b/references/y.md", LITE_HEADER, "lite")])
    findings = []
    check_norms.check_discipline_header(sd, findings)
    assert findings == []


def test_discipline_lite_missing_related(skills_dir):
    bad = LITE_HEADER.replace("**相关文件**：`./norms/team/AGENTS-article.md`（§3.7 发布红线）", "")
    sd = skills_dir([("b/references/y.md", bad, "lite")])
    findings = []
    check_norms.check_discipline_header(sd, findings)
    assert len(findings) == 1 and "相关文件尾注" in findings[0]["issue"]


def test_discipline_missing_file(skills_dir):
    # 清单登记但文件不存在：登记缺失命中
    sd = skills_dir([("a/references/x.md", None, "full")])
    findings = []
    check_norms.check_discipline_header(sd, findings)
    assert len(findings) == 1 and "受管标准文件缺失" in findings[0]["issue"]


# ---- 复述回潮检查 ----

KW_ROW = "- { keyword: 引用快照, source: AGENTS-deploy.md, anchor: §3.2 }"


def _kwfile(tmp_path):
    p = tmp_path / "kw.yaml"
    p.write_text(KW_ROW + "\n", encoding="utf-8")
    return p


def test_restatement_hit_without_pointer(skills_dir, tmp_path):
    sd = skills_dir([("a/references/x.md", FULL_HEADER + "\n回收前先取引用快照再判定。", "full")])
    findings = []
    check_norms.check_restatement(sd, findings, _kwfile(tmp_path))
    assert len(findings) == 1 and findings[0]["rule"] == "skill-restatement"


def test_restatement_pointer_line_exempt(skills_dir, tmp_path):
    sd = skills_dir([("a/references/x.md",
                      FULL_HEADER + "\n回收判据见 AGENTS-deploy.md §3.2：回收前先取引用快照。", "full")])
    findings = []
    check_norms.check_restatement(sd, findings, _kwfile(tmp_path))
    assert findings == []


def test_restatement_heading_exempt(skills_dir, tmp_path):
    sd = skills_dir([("a/references/x.md", "# 引用快照映射机制\n" + FULL_HEADER, "full")])
    findings = []
    check_norms.check_restatement(sd, findings, _kwfile(tmp_path))
    assert findings == []


def test_restatement_frontmatter_exempt(skills_dir, tmp_path):
    fm = "---\nname: a\ndescription: 回收时先取引用快照再判定。\n---\n"
    sd = skills_dir([("a/SKILL.md", fm + FULL_HEADER, "full")])
    findings = []
    check_norms.check_restatement(sd, findings, _kwfile(tmp_path))
    assert findings == []


def test_restatement_empty_keywords_is_error(skills_dir, tmp_path):
    sd = skills_dir([])
    p = tmp_path / "kw.yaml"
    p.write_text("# 只有注释\n", encoding="utf-8")
    findings = []
    check_norms.check_restatement(sd, findings, p)
    assert len(findings) == 1 and "为空" in findings[0]["issue"]


# ---- 指针链健康检查（真实 norms/ 做 resolve 目标）----

REAL_ROOT = Path(__file__).resolve().parents[3]


def test_pointer_health_ok_reference(skills_dir):
    sd = skills_dir([("a/references/x.md", FULL_HEADER, "full")])
    findings = []
    check_norms.check_pointer_health(sd, REAL_ROOT, findings)
    assert [f for f in findings if f["rule"] == "skill-pointer-health"] == []


def test_pointer_health_missing_file(skills_dir):
    sd = skills_dir([("a/references/x.md", FULL_HEADER + "\n判据见 AGENTS-notexist.md §一。", "full")])
    findings = []
    check_norms.check_pointer_health(sd, REAL_ROOT, findings)
    hits = [f for f in findings if f["rule"] == "skill-pointer-health"]
    assert len(hits) == 1 and "不可达" in hits[0]["issue"]


def test_pointer_health_wrong_anchor(skills_dir):
    sd = skills_dir([("a/references/x.md", FULL_HEADER + "\n判据见 AGENTS-deploy.md §九十九。", "full")])
    findings = []
    check_norms.check_pointer_health(sd, REAL_ROOT, findings)
    hits = [f for f in findings if f["rule"] == "skill-pointer-health"]
    assert len(hits) == 1 and "锚不可达" in hits[0]["issue"]
