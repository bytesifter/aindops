# -*- coding: utf-8 -*-
"""C6 tag_closeout 单元测试（fixture git 仓）。"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import tag_closeout as tc  # noqa: E402
from tag_closeout import classify, collect, mainline_chain, match_archive, parse_merges_output  # noqa: E402


def _git(root: Path, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)


def _git_out(root: Path, *args) -> str:
    out = subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)
    return (out.stdout or "").strip()


def _commit(root: Path, msg: str, file: str = "f.txt", content: str = "x"):
    p = root / file
    p.write_text(content, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", msg)


def _merge(root: Path, subject: str, *refs):
    _git(root, "-c", "user.email=t@t", "-c", "user.name=t",
         "merge", "--no-ff", "-q", "-m", subject, *refs)


@pytest.fixture()
def fixture_repo(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    # 分支提交并 --no-ff 合并（无归档 change 目录）
    _git(tmp_path, "checkout", "-q", "-b", "feature/add-x")
    _commit(tmp_path, "feat: x", "x.txt", "x")
    _git(tmp_path, "checkout", "-q", "master")
    _merge(tmp_path, "Merge branch 'feature/add-x'", "feature/add-x")
    _git(tmp_path, "tag", "v2")
    return tmp_path


def test_missing_archive_flagged(fixture_repo):
    rows = collect(fixture_repo)
    assert rows, "区间合并应被扫出"
    assert all(r["finding"] for r in rows), "无归档目录时全部为缺归档候选"
    assert any("v1..v2" == r["range"] for r in rows)
    assert all(r["closeout"].startswith("未核") for r in rows if r["finding"])
    assert all(r["basis"] == "拓扑" for r in rows), "准入合并判定依据应为拓扑"


def test_master_sync_merge_exempt(fixture_repo):
    _git(fixture_repo, "checkout", "-q", "-b", "feature/tmp-sync")
    _commit(fixture_repo, "tmp", "t.txt", "t")
    _git(fixture_repo, "checkout", "-q", "master")
    _commit(fixture_repo, "main advance", "m2.txt", "m")  # 主干前进，使同步合并为真实合并
    _git(fixture_repo, "checkout", "-q", "feature/tmp-sync")
    _merge(fixture_repo, "Merge branch 'master' into feature/tmp-sync（同步主干）", "master")
    _git(fixture_repo, "checkout", "-q", "master")
    _merge(fixture_repo, "Merge branch 'feature/tmp-sync'", "feature/tmp-sync")
    rows = collect(fixture_repo)
    sync = [r for r in rows if "into feature/tmp-sync" in r["subject"]]
    assert sync and all(r["kind"] == "主干同步" and r["finding"] is False for r in sync)
    assert all(r["basis"] == "拓扑" for r in sync), "p2 属主干链 → 拓扑免核"


def test_archive_token_match():
    assert match_archive("Merge branch 'feature/add-x'", ["2026-12-01-add-x"]) == "2026-12-01-add-x"
    assert match_archive("Merge branch 'feature/add-x'", ["2026-12-01-other"]) is None
    assert match_archive("not a merge", ["2026-12-01-add-x"]) is None


def test_archive_present_clears_finding(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    _git(tmp_path, "checkout", "-q", "-b", "feature/add-y")
    _commit(tmp_path, "feat: y", "y.txt", "y")
    _git(tmp_path, "checkout", "-q", "master")
    _merge(tmp_path, "Merge branch 'feature/add-y'", "feature/add-y")
    _git(tmp_path, "tag", "v2")
    arch = tmp_path / "openspec" / "changes" / "archive" / "2026-12-01-add-y"
    arch.mkdir(parents=True)
    rows = collect(tmp_path)
    assert all(r["finding"] is False for r in rows)
    assert rows[0]["archive_match"] == "2026-12-01-add-y"


# ---- 1.1 parent 采集：%P 解析（单父 / 双父 / 章鱼 / 空 %P / 主题含竖线） ----

def test_parse_merges_output_parent_samples():
    out = "\n".join([
        "c1|2026-01-01|p1|Merge branch 'feature/x'",
        "c2|2026-01-02|p1 p2|Merge branch 'feature/y'",
        "c3|2026-01-03|p1 p2 p3|Merge branches 'a' and 'b'",
        "c4|2026-01-04||Merge branch 'feature/z'",
        "c5|2026-01-05|p1 p2|merge: master 融合（含|竖线主题）",
    ])
    rows = parse_merges_output(out)
    assert [r["parents"] for r in rows] == [
        ["p1"], ["p1", "p2"], ["p1", "p2", "p3"], [], ["p1", "p2"]]
    assert rows[4]["subject"] == "merge: master 融合（含|竖线主题）"


def test_octopus_merge_second_parent_judged(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    _git(tmp_path, "checkout", "-q", "-b", "topic-a")
    _commit(tmp_path, "a", "a1.txt", "a")
    _git(tmp_path, "checkout", "-q", "master")
    _git(tmp_path, "checkout", "-q", "-b", "topic-b")
    _commit(tmp_path, "b", "b1.txt", "b")
    _git(tmp_path, "checkout", "-q", "master")
    _merge(tmp_path, "Merge branches 'topic-a' and 'topic-b'", "topic-a", "topic-b")
    rows = collect(tmp_path)
    octo = [r for r in rows if "topic-a" in r["subject"]]
    assert octo and octo[0]["parents"] == 3, "章鱼合并 %P 三父"
    # p2 取第二父（topic-a 尖端，非主干链成员）→ 准入合并候选，不静默免核
    assert octo[0]["p2"] and octo[0]["kind"] == "准入合并"
    assert octo[0]["basis"] == "拓扑" and octo[0]["finding"]


# ---- 1.1 拓扑主判据：成员判定两分支 + 降级路径 ----

def test_classify_topology_branches():
    chain = {"m0", "m1"}
    assert classify("Merge branch 'master' into feature/x", "m1", chain) == ("主干同步", "拓扑")
    assert classify("Merge branch 'feature/add-x'", "f9", chain) == ("准入合并", "拓扑")


def test_classify_degradation_paths():
    # p2 为空（主干链可用）→ 词面兜底，依据 = 词面
    assert classify("merge master（机械合成）", "", {"m0"}) == ("主干同步", "词面")
    assert classify("feat: x", "", {"m0"}) == ("准入合并", "词面")
    # 主干链不可得 → 词面兜底，依据 = 不可用降级
    assert classify("merge: master 融合", "m9", None) == ("主干同步", "不可用降级")
    assert classify("feat: y", "m9", None) == ("准入合并", "不可用降级")
    assert classify("feat: z", "", None) == ("准入合并", "不可用降级")


def test_mainline_chain_members(fixture_repo):
    chain = mainline_chain(fixture_repo)
    assert chain, "主干一阶父链非空"
    head = _git_out(fixture_repo, "rev-parse", "HEAD")
    assert head in chain, "HEAD 在主干链上"
    # feature 分支尖端不在链上
    feat = _git_out(fixture_repo, "rev-parse", "feature/add-x")
    assert feat not in chain


# ---- 1.1 词面兜底：扩词后 RE_SYNC_HINT 各一例 ----

def test_lexical_extended_hints():
    assert classify("merge(strata): 合入 master 305ec66", "", None)[0] == "主干同步"
    assert classify("merge: master 融合（AGENTS-priority）", "", None)[0] == "主干同步"
    assert classify("merge master（机械合成 9 处冲突）", "", None)[0] == "主干同步"
    assert classify("同步主干", "", None)[0] == "主干同步", "旧词保留"
    assert classify("feat: x", "", None)[0] == "准入合并"


# ---- 1.1 判据解耦（design D2 修正）：末段主干尖端 p2 仍判免核 ----

def test_late_master_sync_exempt_in_tail_segment(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    _git(tmp_path, "checkout", "-q", "-b", "feature/late-sync")
    _commit(tmp_path, "wip", "w.txt", "w")
    _git(tmp_path, "checkout", "-q", "master")
    _commit(tmp_path, "main: post-release", "m.txt", "m")  # v1 之后主干前进
    _git(tmp_path, "checkout", "-q", "feature/late-sync")
    _merge(tmp_path, "Merge branch 'master' into feature/late-sync", "master")  # p2 = v1 后主干尖端
    _git(tmp_path, "checkout", "-q", "master")
    _merge(tmp_path, "Merge branch 'feature/late-sync'", "feature/late-sync")
    rows = collect(tmp_path)
    sync = [r for r in rows if "into feature/late-sync" in r["subject"]]
    assert sync and all(r["kind"] == "主干同步" and r["basis"] == "拓扑" for r in sync), \
        "p2 为上个发布点之后的主干尖端仍判免核（判据与区间基准解耦）"
    adm = [r for r in rows if r["subject"] == "Merge branch 'feature/late-sync'"]
    assert adm and all(r["kind"] == "准入合并" and r["finding"] for r in adm)


# ---- 1.4 判据语义自检：三个词面漏检实证变体 + 准入形态对拍 ----

def test_missed_sync_variants_exempt_by_topology(tmp_path):
    _git(tmp_path, "init", "-q", "-b", "master")
    _commit(tmp_path, "init", "a.txt", "1")
    _git(tmp_path, "tag", "v1")
    variants = [
        "merge(strata): 合入 master 305ec66（rebind admit 收口）",
        "merge: master 融合（AGENTS-priority 三语义）",
        "merge master（机械合成 9 处冲突：动作分类学 × 受众三面）",
    ]
    for i, subject in enumerate(variants):
        _git(tmp_path, "checkout", "-q", "-b", f"feature/variant-{i}")
        _commit(tmp_path, f"wip {i}", f"w{i}.txt", "w")
        _git(tmp_path, "checkout", "-q", "master")
        _commit(tmp_path, f"main {i}", f"m{i}.txt", "m")
        _git(tmp_path, "checkout", "-q", f"feature/variant-{i}")
        _merge(tmp_path, subject, "master")
        _git(tmp_path, "checkout", "-q", "master")
        _merge(tmp_path, f"Merge branch 'feature/variant-{i}'", f"feature/variant-{i}")
    rows = collect(tmp_path)
    for subject in variants:
        hit = [r for r in rows if r["subject"] == subject]
        assert hit and hit[0]["kind"] == "主干同步" and hit[0]["basis"] == "拓扑", subject
    adm = [r for r in rows if r["subject"].startswith("Merge branch 'feature/variant-")]
    assert adm and all(r["kind"] == "准入合并" and r["finding"] for r in adm), \
        "准入合并形态（p2 携新内容）保持候选"


# ---- 1.3 输出注记随行：父数 < 2 防御 / 不可用降级 / 复核条件 / 退出码 ----

def test_single_parent_row_flagged_not_exempt(fixture_repo, monkeypatch):
    fake = [{"commit": "fake1", "date": "2026-01-01", "parents": ["only1"],
             "subject": "merge master（机械合成 9 处冲突）"}]
    monkeypatch.setattr(tc, "list_merges", lambda root, rng: fake)
    rows = tc.collect(fixture_repo)
    assert rows and rows[0]["kind"] == "准入合并" and rows[0]["basis"] == "非合并"
    assert rows[0]["finding"] is True, "父数 < 2 注记候选，不静默免核"


def test_mainline_unavailable_degrades_to_lexical(fixture_repo, monkeypatch):
    monkeypatch.setattr(tc, "mainline_chain", lambda root: set())
    rows = tc.collect(fixture_repo)
    cand = [r for r in rows if r["finding"]]
    assert cand and all(r["basis"] == "不可用降级" for r in cand)


def test_closeout_notes_review_condition(fixture_repo):
    rows = collect(fixture_repo)
    cand = [r for r in rows if r["finding"]]
    assert cand and all(
        r["closeout"].startswith("未核") and "复核条件" in r["closeout"] for r in cand)


def _run_script(root: Path, *args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(SCRIPTS / "tag_closeout.py"),
                           "--root", str(root), *args],
                          capture_output=True, text=True, encoding="utf-8", env=env)


def test_script_exit_zero_and_json_notes(fixture_repo):
    out = _run_script(fixture_repo, "--format", "json")
    assert out.returncode == 0, "退出码恒 0（非门禁）"
    import json as _json
    data = _json.loads(out.stdout)
    assert data["rows"] and all(
        {"basis", "p2", "parents"} <= set(r) for r in data["rows"])
    txt = _run_script(fixture_repo, "--format", "text")
    assert txt.returncode == 0 and "依据：" in txt.stdout
