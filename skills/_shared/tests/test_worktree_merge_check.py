#!/usr/bin/env python3
"""worktree_merge_check.py 单元测试（pytest）。

覆盖 G3 测试完整性判据（计划承诺 -> 证据兑现）：
  - 计划声明需 unit/systest/e2e 且各层证据 status=pass、指纹一致 -> 通过
  - 声明层证据缺失 -> 阻断且 reasons 含该层
  - 证据 status=fail -> 阻断
  - 证据 status=not_executed -> 阻断（承诺未兑现）
  - 证据指纹与待合并代码不一致 -> 记为过期，阻断
  - invalid_skips>0 -> 判 fail
  - 同层多应用：任一非 pass -> 阻断
  - summary.json 无法解析 -> 阻断（不静默放行）
  - 计划声明不需要的层证据缺失 -> 通过（按需豁免）
  - 测试计划目录缺失 -> 按默认需全部层从严阻断
  - 计划只读本 feature 目录，不被其他 feature 污染
  - 无代码任务 change（档位 1）-> 跳过 G3 不阻断
  - change 任务未完成 -> 只报数、不阻断（人判）
  - 代码指纹：改代码即变，只改证据目录不变
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_merge_check  # noqa: E402


def _write(tmp_path, rel, content=""):
    """在 tmp_path 下写相对路径文件并返回其 Path。"""
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if content:
        p.write_text(content, encoding="utf-8")
    return p


PLAN = "dev-notes/test-plans/feature-x/README.md"
EVIDENCE = "dev-notes/test-reports/feature-x/latest"
FP = "fp-test"


def _counts(**over):
    c = {"tests": 10, "passed": 10, "failures": 0, "errors": 0, "skipped": 0, "invalid_skips": 0}
    c.update(over)
    return c


def _evidence(root, layer, status="pass", app=None, fp=FP, counts=None, reason=""):
    """在 <EVIDENCE>/<layer>[/<app>]/summary.json 写一份证据。"""
    rel = f"{EVIDENCE}/{layer}"
    if app:
        rel = f"{rel}/{app}"
    root_path = Path(root)
    target = root_path / rel / "summary.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "layer": layer,
        "app": app,
        "status": status,
        "reason": reason,
        "code_fingerprint": fp,
        "counts": counts if counts is not None else _counts(),
    }
    import json
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


def _judge(root):
    return worktree_merge_check.judge(root, "feature-x", has_code_tasks=True, expected_fingerprint=FP)


def test_all_declared_layers_pass(tmp_path):
    """计划声明三层，各层证据 status=pass 且指纹一致 -> 通过。"""
    _write(tmp_path, PLAN, "分层映射：单元测试、系统内测试、端到端测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["tier"] == 2
    assert r["reasons"] == []
    assert r["per_layer"]["unit"] == "pass"
    assert r["per_layer"]["systest"] == "pass"
    assert r["per_layer"]["e2e"] == "pass"


def test_declared_layer_missing_evidence_blocks(tmp_path):
    """计划声明需要 unit，unit 证据缺失 -> 阻断且 reasons 含该层。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"
    assert any("unit" in reason and "缺失" in reason for reason in r["reasons"])


def test_evidence_with_fail_blocks(tmp_path):
    """声明层证据 status=fail -> 阻断。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "unit", status="fail", app="svc-a", counts=_counts(passed=8, failures=2))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("fail" in reason or "失败" in reason for reason in r["reasons"])


def test_not_executed_evidence_blocks(tmp_path):
    """证据 status=not_executed -> 阻断（承诺未兑现）。"""
    _write(tmp_path, PLAN, "分层映射：单元测试、端到端测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "e2e", status="not_executed", reason="环境未就绪")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["e2e"] == "not_executed"
    assert any("not_executed" in reason or "未执行" in reason for reason in r["reasons"])


def test_stale_fingerprint_blocks(tmp_path):
    """证据指纹与待合并代码不一致 -> 记为过期并阻断。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-old")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "stale"
    assert any("指纹" in reason for reason in r["reasons"])


def test_invalid_skips_marks_fail(tmp_path):
    """跳过未写理由（invalid_skips>0）-> 判 fail，即使 status 自称 pass。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "unit", app="svc-a", counts=_counts(skipped=2, invalid_skips=2))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("跳过" in reason for reason in r["reasons"])


def test_any_app_fail_blocks_layer(tmp_path):
    """同层多应用：任一应用非 pass -> 该层阻断。"""
    _write(tmp_path, PLAN, "分层映射：系统内测试\n")
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "systest", app="svc-b", status="fail", counts=_counts(failures=1))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["systest"] == "fail"
    assert any("svc-b" in reason for reason in r["reasons"])


def test_malformed_summary_blocks(tmp_path):
    """summary.json 无法解析 -> 阻断（不静默放行）。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _write(tmp_path, f"{EVIDENCE}/unit/svc-a/summary.json", "{not json")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("解析" in reason for reason in r["reasons"])


def test_undeclared_layer_missing_evidence_allowed(tmp_path):
    """计划只声明 unit，systest/e2e 证据缺失 -> 通过（按需豁免）。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["systest"] == "skipped"
    assert r["per_layer"]["e2e"] == "skipped"


def test_missing_plan_blocks_all_layers(tmp_path):
    """测试计划目录缺失 -> 默认需全部层，缺证据即阻断。"""
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "pass"
    assert r["per_layer"]["systest"] == "missing"
    assert r["per_layer"]["e2e"] == "missing"
    assert any("测试计划缺失" in reason for reason in r["reasons"])


def test_plan_text_scoped_to_feature(tmp_path):
    """计划目录只读本 feature，其他 feature 的计划不得改变本 feature 的声明。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _write(tmp_path, "dev-notes/test-plans/other-feature/README.md", "端到端测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["per_layer"]["e2e"] == "skipped"
    assert r["allowed"] is True


def test_missing_expected_fingerprint_blocks(tmp_path):
    """无法计算被测代码指纹 -> 阻断（unknown 不得当通过）。"""
    _write(tmp_path, PLAN, "分层映射：单元测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    r = worktree_merge_check.judge(
        tmp_path, "feature-x", has_code_tasks=True, expected_fingerprint=None
    )
    assert r["allowed"] is False
    assert any("指纹" in reason for reason in r["reasons"])


def test_no_code_tasks_tier1_skips_g3(tmp_path):
    """无代码实现任务（档位 1）-> 跳过 G3，无证据也不阻断。"""
    r = worktree_merge_check.judge(tmp_path, "feature-x", has_code_tasks=False)
    assert r["allowed"] is True
    assert r["tier"] == 1
    assert r["reasons"] == []
    assert r["per_layer"] == {}


def test_code_fingerprint_ignores_evidence_dir(tmp_path):
    """代码指纹：改代码后变、只改证据目录不变（证据入库不自毁）。"""

    def git(*args):
        subprocess.run(
            ["git", "-C", str(tmp_path), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    git("init")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    src = tmp_path / "src" / "a.py"
    src.parent.mkdir(parents=True)
    src.write_text("x = 1\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "init")

    fp1 = worktree_merge_check.code_fingerprint(tmp_path)
    assert isinstance(fp1, str) and len(fp1) == 64

    _write(tmp_path, f"{EVIDENCE}/unit/svc-a/summary.json", "{}")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    src.write_text("x = 2\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "change")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp1


def test_code_fingerprint_no_repo_returns_none(tmp_path):
    """非 git 仓库 -> 指纹为 None（由判定层阻断）。"""
    assert worktree_merge_check.code_fingerprint(tmp_path) is None


def test_has_code_tasks_detects_checked_and_unchecked(tmp_path):
    """has_code_tasks 统计全部任务行（含已勾选 [x]，complete change 常态）。"""
    d = tmp_path / "c1"
    d.mkdir()
    (d / "tasks.md").write_text("- [x] 1.1 实现登录功能\n- [x] 1.2 编写登录测试\n", encoding="utf-8")
    assert worktree_merge_check.has_code_tasks(d) is True

    d = tmp_path / "c2"
    d.mkdir()
    (d / "tasks.md").write_text("- [ ] 1.1 实现导出功能\n", encoding="utf-8")
    assert worktree_merge_check.has_code_tasks(d) is True

    d = tmp_path / "c3"
    d.mkdir()
    (d / "tasks.md").write_text("- [x] 1.1 更新 README 文档\n- [x] 1.2 修订规范引用\n", encoding="utf-8")
    assert worktree_merge_check.has_code_tasks(d) is False

    assert worktree_merge_check.has_code_tasks(tmp_path / "c4") is False


def test_incomplete_tasks_reported_not_blocking(tmp_path):
    """change 任务未完成 -> 只报数、不阻断（人判；见 change compound-verdict-gates）。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 实现\n- [ ] 1.2 实现更多\n", encoding="utf-8")
    r = worktree_merge_check.judge(
        tmp_path, "feature-x", has_code_tasks=False, change_dir=change_dir
    )
    assert r["allowed"] is True
    assert r["tier"] == 1
    assert r["task_completeness"]["incomplete"] == 1
    assert r["reasons"] == []


def test_all_tasks_done_pass(tmp_path):
    """change 任务全勾 -> 不因完整性阻断。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 实现\n- [x] 1.2 实现更多\n", encoding="utf-8")
    r = worktree_merge_check.judge(
        tmp_path, "feature-x", has_code_tasks=False, change_dir=change_dir
    )
    assert r["allowed"] is True
    assert r["task_completeness"] == {"total": 2, "done": 2, "incomplete": 0}


def test_task_completeness_missing_file(tmp_path):
    """tasks.md 缺失 -> total/done/incomplete 均 0（不误阻断）。"""
    assert worktree_merge_check.task_completeness(tmp_path) == {
        "total": 0,
        "done": 0,
        "incomplete": 0,
    }


def test_completeness_verdict_missing_tasks_undecidable(tmp_path):
    """tasks.md 缺失（total 0）-> verdict undecidable，而非 complete（零集恒真短路）。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    r = worktree_merge_check.completeness_verdict(change_dir)
    assert r["verdict"] == "undecidable"
    assert r["total"] == 0
    assert "total 0" in r["reason"]


def test_completeness_verdict_incomplete(tmp_path):
    """存在未完成任务 -> verdict incomplete，且报数不变。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 实现\n- [ ] 1.2 实现更多\n", encoding="utf-8")
    r = worktree_merge_check.completeness_verdict(change_dir)
    assert r["verdict"] == "incomplete"
    assert (r["total"], r["done"], r["incomplete"]) == (2, 1, 1)


def test_completeness_verdict_complete(tmp_path):
    """全部任务勾完 -> verdict complete。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 实现\n- [x] 1.2 实现更多\n", encoding="utf-8")
    r = worktree_merge_check.completeness_verdict(change_dir)
    assert r["verdict"] == "complete"
    assert r["incomplete"] == 0
