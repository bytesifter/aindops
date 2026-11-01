#!/usr/bin/env python3
"""worktree_merge_check.py 单元测试（pytest）。

覆盖 G3 测试完整性判据（计划表态 -> 证据兑现，义务来源 = 声明面 test_units）：
  - 激活 = 计划 test-stances 表态段三态（needed / not_needed 显式豁免 / 段或层缺失视同 needed）
  - 激活层各义务单位证据 status=pass、carrier 与声明一致、指纹一致 -> 通过
  - 激活层证据缺失 -> 阻断且 reasons 含该层
  - 义务单位证据缺失（份数对账）-> fail-closed
  - 证据多于义务清单 -> 放行（额外不罚）
  - 未声明 test_units -> 退化单位（整项目一个）对账
  - 声明不可解析（流式 / 锚点 / 缩进）-> fail-closed
  - 计划激活无义务单位层 -> fail（声明面与计划矛盾）
  - 证据 status=fail -> 阻断
  - 证据 status=not_executed -> 阻断（承诺未兑现）
  - 证据指纹与待合并代码不一致 -> 记为过期，阻断
  - invalid_skips>0 -> 判 fail
  - 同层多单位：任一非 pass -> 阻断
  - summary.json 无法解析 -> 阻断（不静默放行）
  - stance=not_needed（显式豁免）层证据缺失 -> 放行；空 reason 视同 needed
  - 表态段 fence 畸形（未闭合 / 非法 stance / 非法 layer / 重复层）-> fail-closed 全层阻断
  - 未表态层视同 needed（沉默从严，未表态 = 未豁免）
  - 证据 carrier 与声明不符 -> stale；证据无 carrier 字段放行（存量兼容）；e2e / 退化不对账
  - 测试计划目录缺失 -> 视同全部层 needed 从严阻断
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


def _units(*specs):
    """拼 deploy/project.yaml 的 test_units 段（受限形状；specs = [(name, [layers]) 或 (name, [layers], carrier)]，carrier 缺省 local）。"""
    lines = ["test_units:"]
    for spec in specs:
        name, layers = spec[0], spec[1]
        carrier = spec[2] if len(spec) > 2 else "local"
        lines.append(f"  - name: {name}")
        lines.append("    layers:")
        lines.extend(f"      - {layer}" for layer in layers)
        lines.append(f"    carrier: {carrier}")
    return "\n".join(lines) + "\n"


def _declare(root, *specs):
    """在 tmp_path 写 deploy/project.yaml（声明被测单位；任务 3.1/3.2 义务来源）。"""
    _write(root, "deploy/project.yaml", _units(*specs))


def _counts(**over):
    c = {"tests": 10, "passed": 10, "failures": 0, "errors": 0, "skipped": 0, "invalid_skips": 0}
    c.update(over)
    return c


def _evidence(root, layer, status="pass", app=None, fp=FP, counts=None, reason="", carrier=None):
    """在 <EVIDENCE>/<layer>[/<app>]/summary.json 写一份证据（carrier 模拟存量：缺省不写字段）。"""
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
    if carrier:
        payload["carrier"] = carrier
    import json
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


def _plan(*stances):
    """拼含 test-stances fence 的计划文本（AGENTS-test.md §1.3；stances = [(layer, stance[, reason])]）。

    散文行刻意不含任何层关键词——激活只认机器读表态段（散文不参与判定）。
    """
    lines = ["# 计划总览", "", "```test-stances", "layer_stances:"]
    for entry in stances:
        layer, stance = entry[0], entry[1]
        lines.append(f"  - layer: {layer}")
        lines.append(f"    stance: {stance}")
        if len(entry) > 2:
            lines.append(f'    reason: "{entry[2]}"')
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def _judge(root):
    return worktree_merge_check.judge(root, "feature-x", has_code_tasks=True, expected_fingerprint=FP)


def test_all_declared_layers_pass(tmp_path):
    """计划声明三层，各层证据 status=pass 且指纹一致 -> 通过。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed"), ("e2e", "needed")))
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
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"
    assert any("unit" in reason and "缺失" in reason for reason in r["reasons"])


def test_evidence_with_fail_blocks(tmp_path):
    """声明层证据 status=fail -> 阻断。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", status="fail", app="svc-a", counts=_counts(passed=8, failures=2))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("fail" in reason or "失败" in reason for reason in r["reasons"])


def test_not_executed_evidence_blocks(tmp_path):
    """证据 status=not_executed -> 阻断（承诺未兑现）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("e2e", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "e2e", status="not_executed", reason="环境未就绪")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["e2e"] == "not_executed"
    assert any("not_executed" in reason or "未执行" in reason for reason in r["reasons"])


def test_stale_fingerprint_blocks(tmp_path):
    """证据指纹与待合并代码不一致 -> 记为过期并阻断。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-old")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "stale"
    assert any("指纹" in reason for reason in r["reasons"])


def test_invalid_skips_marks_fail(tmp_path):
    """跳过未写理由（invalid_skips>0）-> 判 fail，即使 status 自称 pass。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a", counts=_counts(skipped=2, invalid_skips=2))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("跳过" in reason for reason in r["reasons"])


def test_any_app_fail_blocks_layer(tmp_path):
    """同层多被测单位：任一非 pass -> 该层阻断。"""
    _declare(tmp_path, ("svc-a", ["systest"]), ("svc-b", ["systest"]))
    _write(tmp_path, PLAN, _plan(("systest", "needed")))
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "systest", app="svc-b", status="fail", counts=_counts(failures=1))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["systest"] == "fail"
    assert any("svc-b" in reason for reason in r["reasons"])


def test_malformed_summary_blocks(tmp_path):
    """summary.json 无法解析 -> 阻断（不静默放行）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _write(tmp_path, f"{EVIDENCE}/unit/svc-a/summary.json", "{not json")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("解析" in reason for reason in r["reasons"])


def test_unmentioned_layers_treated_needed_blocks(tmp_path):
    """沉默从严（§1.3）：表态段只写 unit，systest/e2e 未表态 -> 视同 needed -> 缺证据阻断。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["systest"] == "missing"
    assert r["per_layer"]["e2e"] == "missing"


def test_stance_not_needed_explicit_exemption_allows(tmp_path):
    """显式豁免（§1.3）：stance=not_needed 且 reason 非空 -> 证据缺失放行（skipped）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "纯逻辑重构")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["systest"] == "skipped"
    assert r["per_layer"]["e2e"] == "skipped"


def test_stance_not_needed_empty_reason_treated_needed(tmp_path):
    """not_needed 空 reason -> 视同 needed（未给理由的豁免无效），缺证据即阻断。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["e2e"] == "missing"


def test_missing_plan_blocks_all_layers(tmp_path):
    """测试计划目录缺失 -> 默认需全部层，缺证据即阻断。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "pass"
    assert r["per_layer"]["systest"] == "missing"
    assert r["per_layer"]["e2e"] == "missing"
    assert any("测试计划缺失" in reason for reason in r["reasons"])


def test_plan_text_scoped_to_feature(tmp_path):
    """计划目录只读本 feature，其他 feature 的计划不得改变本 feature 的判定。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _write(tmp_path, "dev-notes/test-plans/other-feature/README.md", "端到端测试\n")
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["per_layer"]["e2e"] == "skipped"
    assert r["allowed"] is True


def test_missing_expected_fingerprint_blocks(tmp_path):
    """无法计算被测代码指纹 -> 阻断（unknown 不得当通过）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = worktree_merge_check.judge(
        tmp_path, "feature-x", has_code_tasks=True, expected_fingerprint=None
    )
    assert r["allowed"] is False
    assert any("指纹" in reason for reason in r["reasons"])


def test_parser_valid_flat_and_comments(tmp_path):
    """受限解析器：合法平铺 + `#` 注释 + carrier -> 解析出声明清单（任务 3.1）。"""
    body = (
        "# 义务声明（§10.1）\n"
        "namespace: demo\n"
        "test_units:   # 行尾注释\n"
        "  # 单位一\n"
        "  - name: andops\n"
        "    layers:\n"
        "      - unit\n"
        "      - systest\n"
        "    carrier: local   # 行尾注释\n"
        "  - name: cli\n"
        "    layers:\n"
        "      - unit\n"
        "    carrier: in-image\n"
    )
    _write(tmp_path, "deploy/project.yaml", body)
    units, err = worktree_merge_check.test_units_of(tmp_path)
    assert err is None
    assert units == [
        {"name": "andops", "layers": ["unit", "systest"], "carrier": "local"},
        {"name": "cli", "layers": ["unit"], "carrier": "in-image"},
    ]


def test_parser_malformed_fails_closed(tmp_path):
    """受限解析器：流式 / 段内锚点 / 错误缩进 / carrier 非法或缺失 -> 不可解析且报行号（fail-closed）。"""
    cases = [
        "test_units: [{name: x, layers: [unit]}]\n",                # 顶层流式
        "test_units:\n  - name: x\n    layers: [unit]\n",           # 值位置流式
        "test_units:\n  - name: &a x\n    layers:\n      - unit\n    carrier: local\n",  # 段内锚点
        "test_units:\n  - name: x\n   layers:\n      - unit\n    carrier: local\n",      # 缩进非两空格倍数
        "test_units:\n  - name: x\n    layers:\n      - e2e\n    carrier: local\n",      # e2e 不进清单
        "test_units:\n  - layers:\n      - unit\n    carrier: local\n",                  # 缺 name
        "test_units:\n  - name: x\n    layers:\n      - unit\n    carrier: docker\n",    # carrier 非法取值
        "test_units:\n  - name: x\n    layers:\n      - unit\n",                          # 缺 carrier（§10.1 必填）
    ]
    for body in cases:
        root = tmp_path / hex(hash(body) & 0xFFFF)
        _write(root, "deploy/project.yaml", body)
        units, err = worktree_merge_check.test_units_of(root)
        assert units is None, body
        assert err, body
        assert "行" in err or "carrier" in err, err  # 错误含行号定位（缺 carrier 报项行）


def test_undeclared_key_means_degraded(tmp_path):
    """project.yaml 无 test_units 键（或文件缺失）-> (None, None)，走退化单位。"""
    units, err = worktree_merge_check.test_units_of(tmp_path)
    assert units is None and err is None  # 文件缺失
    _write(tmp_path, "deploy/project.yaml", "namespace: demo\n")
    units, err = worktree_merge_check.test_units_of(tmp_path)
    assert units is None and err is None  # 有文件无该键


def test_declared_unit_missing_evidence_fails_not_missing(tmp_path):
    """声明两单位（unit），仅一份有证据 -> 缺失单位判 fail（份数对账，非层缺失）。"""
    _declare(tmp_path, ("svc-a", ["unit"]), ("svc-b", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("svc-b" in reason and "缺失" in reason for reason in r["reasons"])


def test_extra_evidence_units_allowed(tmp_path):
    """证据多于义务清单 -> 放行（额外不罚）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "unit", app="svc-extra")  # 未声明的额外证据
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["unit"] == "pass"


def test_degraded_unit_reconciles_project_wide(tmp_path):
    """未声明 test_units -> 退化单位（整项目一个）对账。"""
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(tmp_path, "unit", app="_project")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["unit"] == "pass"

    # 退化单位证据缺失 -> 层缺失（missing 语义保持）
    root2 = tmp_path / "no-unit-evidence"
    root2.mkdir()
    _write(root2, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    r2 = _judge(root2)
    assert r2["allowed"] is False
    assert r2["per_layer"]["unit"] == "missing"


def test_unparseable_declaration_fails_closed(tmp_path):
    """声明不可解析 -> 激活层全 fail-closed（不静默退化）。"""
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="_project")  # 即便证据在，也 [禁止] 放行
    _write(tmp_path, "deploy/project.yaml", "test_units: [broken\n")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "fail"
    assert any("fail-closed" in reason for reason in r["reasons"])


def test_activation_without_obligation_contradicts(tmp_path):
    """计划声明 systest 但无单位负 systest 义务 -> fail（声明面与计划矛盾）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["systest"] == "fail"
    assert any("无单位负该层义务" in reason for reason in r["reasons"])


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


# ---- 激活表态段解析（AGENTS-test.md §1.3，任务 2.1）----

def test_stances_parser_three_states(tmp_path):
    """表态段三态直测：needed / not_needed（reason 非空）/ 未表态层不在返回中。"""
    text = _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"))
    stances, err = worktree_merge_check.extract_declared_stances(text)
    assert err is None
    assert stances == {"unit": "needed", "systest": "not_needed"}
    assert "e2e" not in stances  # 未表态层缺失，由装配层视同 needed


def test_stances_parser_no_fence_means_all_needed():
    """无表态段（空文本 / 无 fence）-> ({}, None)：全层视同 needed。"""
    stances, err = worktree_merge_check.extract_declared_stances("")
    assert err is None and stances == {}
    stances, err = worktree_merge_check.extract_declared_stances("# 只有散文，无表态段\n")
    assert err is None and stances == {}


def test_stances_parser_malformed_fails_closed():
    """表态段畸形（未闭合 / 非法 stance / 非法 layer / 重复层 / 未知行）-> (None, err) 含行号。"""
    cases = [
        "```test-stances\nlayer_stances:\n  - layer: unit\n    stance: needed\n",   # 未闭合
        "```test-stances\nlayer_stances:\n  - layer: unit\n    stance: maybe\n```\n",  # 非法 stance
        "```test-stances\nlayer_stances:\n  - layer: perf\n    stance: needed\n```\n",  # 非法 layer
        "```test-stances\nlayer_stances:\n  - layer: unit\n    stance: needed\n  - layer: unit\n    stance: needed\n```\n",  # 重复层
        "```test-stances\nlayer_stances:\n  - unit: needed\n```\n",                 # 列表项键起头非 layer
        "```test-stances\nlayer_stances:\n  - layer: unit\n    foo: bar\n```\n",    # 未知键
        "```test-stances\nlayer_stances:\n  - layer: unit\n```\n",                  # 缺 stance
    ]
    for text in cases:
        stances, err = worktree_merge_check.extract_declared_stances(text)
        assert stances is None, text
        assert err, text
        assert "行" in err or "fence" in err or "stance" in err, err  # 定位信息


# ---- carrier 一致性对账（AGENTS-deploy.md §10.1，任务 2.2）----

def test_carrier_mismatch_marks_stale(tmp_path):
    """证据 carrier 与声明不符 -> stale（跑的载体与声明不一致，证据过期范式）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a", carrier="in-image")  # 声明缺省 local
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "stale"
    assert any("carrier" in reason for reason in r["reasons"])


def test_carrier_match_passes(tmp_path):
    """证据 carrier 与声明一致 -> 正常通过。"""
    _declare(tmp_path, ("svc-a", ["unit"], "shared-runner"))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a", carrier="shared-runner")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["unit"] == "pass"


def test_carrier_absent_evidence_allowed(tmp_path):
    """证据无 carrier 字段 -> 放行（存量兼容，additive 字段）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a")  # 缺省不写 carrier
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["unit"] == "pass"


def test_carrier_not_checked_for_e2e_and_degraded(tmp_path):
    """e2e 与退化单位无 carrier 声明 -> 不对账（即便证据带了不符值也放行）。"""
    _write(tmp_path, PLAN, _plan(("unit", "not_needed", "无单元改动"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "needed")))
    _evidence(tmp_path, "e2e", carrier="in-image")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["e2e"] == "pass"

    root2 = tmp_path / "degraded"
    root2.mkdir()
    _write(root2, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(root2, "unit", app="_project", carrier="in-image")
    r2 = _judge(root2)
    assert r2["allowed"] is True
    assert r2["per_layer"]["unit"] == "pass"


def _git_repo(root, files):
    """建临时 git 仓：先把 base 提交到 master，再切 feature-x 提交 files（构造增量）。"""

    def git(*args):
        subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            capture_output=True,
            text=True,
        )

    git("init")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    git("config", "commit.gpgsign", "false")
    _write(root, "base.txt", "base\n")
    git("add", "-A")
    git("commit", "-m", "base")
    git("branch", "-M", "master")
    git("switch", "-c", "feature-x")
    for rel, content in files.items():
        _write(root, rel, content)
    git("add", "-A")
    git("commit", "-m", "change")
    return git


def test_delta_doc_only_is_tier1_even_if_tasks_mention_impl(tmp_path):
    """纯 .md 增量 -> 档位 1（design D1）；tasks 行引用「实现」原文不再误判档位 2。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    tasks = (
        "- [ ] 1.2 更新规范文档：把「任务描述含『实现』二字」"
        "改为「含『实现代码』任务的 change」\n"
    )
    _git_repo(
        tmp_path,
        {
            "docs/x.md": "# 文档\n",
            "norms/y.md": "# 规范\n",
            "openspec/changes/c1/tasks.md": tasks,
            "openspec/changes/c1/.openspec.yaml": "skip_specs: true\n",
            "dev-notes/test-reports/feature-x/latest/unit/svc/summary.json": "{}\n",
        },
    )
    r = worktree_merge_check.judge(tmp_path, "feature-x", change_dir=change_dir)
    assert r["tier"] == 1
    assert r["tier_basis"] == "delta"
    assert r["tier_trigger_files"] == []
    assert r["per_layer"] == {}
    assert r["reasons"] == []
    assert r["allowed"] is True


def test_delta_with_non_doc_file_is_tier2_with_trigger_files(tmp_path):
    """增量含非 .md 产物 -> 档位 2（design D1），触发文件进 tier_trigger_files（D5）。

    台账 / 证据属非产物路径，被排除，不应出现在触发清单里。
    """
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    _git_repo(
        tmp_path,
        {
            "skills/_shared/x.py": "x = 1\n",
            "norms/y.md": "# 规范\n",
            "openspec/changes/c1/tasks.md": "- [ ] 1.1 改脚本\n",
            "openspec/changes/c1/.openspec.yaml": "skip_specs: true\n",
            "dev-notes/test-reports/feature-x/latest/e2e/summary.json": "{}\n",
            "dev-notes/test-reports/feature-x/runs/r1/unit/a/junit.xml": "<testsuite/>\n",
        },
    )
    r = worktree_merge_check.judge(tmp_path, "feature-x", change_dir=change_dir)
    assert r["tier"] == 2
    assert r["tier_basis"] == "delta"
    assert r["tier_trigger_files"] == ["skills/_shared/x.py"]


def test_delta_unavailable_falls_back_to_task_keywords(tmp_path):
    """增量不可得（非 git）-> 回退关键词判据（design D3），tier_basis 留痕。"""
    d = tmp_path / "c_impl"
    d.mkdir()
    (d / "tasks.md").write_text("- [ ] 1.1 实现登录\n", encoding="utf-8")
    r = worktree_merge_check.judge(tmp_path, "feature-x", change_dir=d)
    assert r["tier"] == 2
    assert r["tier_basis"] == "task_keywords"
    assert r["tier_trigger_files"] == []

    root2 = tmp_path / "no_repo2"
    root2.mkdir()
    d2 = root2 / "c_doc"
    d2.mkdir()
    (d2 / "tasks.md").write_text("- [ ] 1.1 更新 README 文档\n", encoding="utf-8")
    r2 = worktree_merge_check.judge(root2, "feature-x", change_dir=d2)
    assert r2["tier"] == 1
    assert r2["tier_basis"] == "task_keywords"
    assert r2["tier_trigger_files"] == []
    assert r2["per_layer"] == {}
    assert r2["reasons"] == []
