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
  - 证据寻址：按 code_fingerprint 在 dev-notes/test-reports/*/latest/** 内定位，
    目录名只是标签；只扫 latest/ 不扫 runs/；同指纹多命中按路径排序取第一；
    各层各单位可分散在不同 feature 目录；无命中 -> missing 且理由含指纹前缀与扫描数
  - 证据指纹与待合并代码不一致 -> 不采信，该层 missing（不再报 stale）
  - invalid_skips>0 -> 判 fail
  - 同层多单位：任一非 pass -> 阻断
  - summary.json 无法解析 -> 阻断（不静默放行）
  - stance=not_needed（显式豁免）层证据缺失 -> 放行；空 reason 视同 needed
  - 表态段 fence 畸形（未闭合 / 非法 stance / 非法 layer / 重复层）-> fail-closed 全层阻断
  - 未表态层视同 needed（沉默从严，未表态 = 未豁免）
  - 证据 carrier 与声明不符 -> stale；证据无 carrier 字段放行（存量兼容）；e2e / 退化不对账
  - 全层豁免路径上声明面损坏 -> 进 notes 非阻断可见（激活层仍 fail-closed 进 reasons）
  - 测试计划目录缺失 -> 视同全部层 needed 从严阻断
  - 计划只读本 change 目录，不被其他 change 污染
  - 计划三层全 not_needed（各带理由）-> 放行（无档位，计划是唯一通道）
  - change 任务未完成 -> 只报数、不阻断（人判）
  - 判定输出不含 tier；含 evidence_source（采信来源）/ plan_source
  - 代码指纹：改代码即变，只改证据目录不变；治理报告目录亦排除（退出指纹树），
    三方案文档变更仍改变指纹（留在树内）
  - docs_triad（AGENTS-docs.md §1.8 机械判据）：全齐放行 / 缺一 missing 阻断（含补课路径）/
    空壳 hollow 阻断 / 互引断 broken 阻断 / 全缺三项 missing 阻断
  - 静态检查（AGENTS-test.md §4.4）：声明 + 证据 rc=0 -> per_check=pass；
    声明后证据缺失 -> not_executed 阻断；rc≠0 -> fail 阻断；指纹不符 -> stale 阻断；
    声明键缺失 -> 只进 notes 不阻断；`[]` = 显式无检查；
    畸形声明（未知键 / 缺字段 / 折叠 / 流式 / 重名 / unit 引用不存在的单位）fail-closed
"""

import ast
import json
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

# 回潮守卫（retire-gate-tier-residue）的封禁名单：anchor-tier 档位机器的全部符号。
# 只断言「定义形态」（def / 顶层赋值），注释与文档里正当提及「档位已退休」不受限。
TIER_SYMBOLS = frozenset({
    "TIER_EXCLUDES", "TIER_BASIS_DELTA", "TIER_BASIS_TASK_KEYWORDS",
    "DOC_SUFFIXES", "DEFAULT_BASE_REFS",
    "_git", "resolve_base", "changed_files", "delta_tier",
    "same_path", "normalize",
})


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


def _evidence(root, layer, status="pass", app=None, fp=FP, counts=None, reason="", carrier=None,
              feature="feature-x"):
    """在 dev-notes/test-reports/<feature>/latest/<layer>[/<app>]/summary.json 写一份证据。

    `feature` 只是组织标签（模型 B：判定按 code_fingerprint 寻址，不认目录名）；
    carrier 模拟存量：缺省不写字段。
    """
    rel = f"dev-notes/test-reports/{feature}/latest/{layer}"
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
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


def _plan(*stances):
    """拼含 test-stances fence 的计划文本（AGENTS-test.md §1.3；stances = [(layer, stance[, reason])]）。

    散文行刻意不含任何层关键词——激活只认机器读表态段（散文不参与判定）。
    """
    lines = ["## 计划总览", "覆盖 R-1。", "", "```test-stances", "layer_stances:"]
    for entry in stances:
        layer, stance = entry[0], entry[1]
        lines.append(f"  - layer: {layer}")
        lines.append(f"    stance: {stance}")
        if len(entry) > 2:
            lines.append(f'    reason: "{entry[2]}"')
    lines.append("```")
    lines.append("")
    return "\n".join(lines)


def _judge(root, change_dir=None, fp=FP, triad=True):
    """judge 包装（change 固定 feature-x；默认先写齐备三方案，使既有用例聚焦 G3/表态/证据路径）。

    `triad=False` 供 docs_triad 四态用例自建三方案形态（先 `_triad` 再变异再判定）。
    """
    if triad:
        _triad(root)
    return worktree_merge_check.judge(root, "feature-x", change_dir=change_dir,
                                      expected_fingerprint=fp)


def _triad(root, feature="feature-x"):
    """写齐备三方案（AGENTS-docs.md §1.8 机械判据）：三目录同名 + 非空壳 + 互引可检。

    requirements 需求清单带 R-1 标识；test-plans 以 R-1 引用其覆盖的需求项；
    proposals 正文含迭代名（互引 grep 三条件全满足）。已存在的文件不覆盖——
    既有用例先写的测试计划（含表态段）不被冲掉。
    """
    for rel, content in (
        (f"dev-notes/requirements/{feature}/README.md",
         "## 需求清单\n\n- R-1: 样例需求（判据摘要略）\n"),
        (f"dev-notes/proposals/{feature}/README.md",
         f"## 决策摘要\n\n迭代 {feature} 的技术决策（承接 R-1）。\n"),
        (f"dev-notes/test-plans/{feature}/README.md",
         "## 测试计划\n\n覆盖 R-1。\n"),
    ):
        if not (Path(root) / rel).is_file():
            _write(root, rel, content)


def test_all_declared_layers_pass(tmp_path):
    """计划声明三层，各层证据 status=pass 且指纹一致 -> 通过。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed"), ("e2e", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert "tier" not in r
    assert r["reasons"] == []
    assert r["per_layer"]["unit"] == "pass"
    assert r["per_layer"]["systest"] == "pass"
    assert r["per_layer"]["e2e"] == "pass"
    assert r["evidence_source"] == {
        "unit/svc-a": "feature-x",
        "systest/svc-a": "feature-x",
        "e2e": "feature-x",
    }
    assert r["plan_source"] == "feature-x"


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


def test_stale_fingerprint_not_adopted_marks_layer_missing(tmp_path):
    """证据存在但指纹不匹配 -> 不采信，该层无可用证据 -> missing（不再报 stale）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-old")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"
    assert any("指纹" in reason for reason in r["reasons"])
    assert r["evidence_source"] == {}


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
    r = _judge(tmp_path, triad=False)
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
        tmp_path, "feature-x", expected_fingerprint=None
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
    """受限解析器：流式 / 段内锚点 / 多行折叠 / 错误缩进 / carrier 非法或缺失 -> 不可解析且报行号（fail-closed）。"""
    cases = [
        "test_units: [{name: x, layers: [unit]}]\n",                # 顶层流式
        "test_units:\n  - name: x\n    layers: [unit]\n",           # 值位置流式
        "test_units:\n  - name: &a x\n    layers:\n      - unit\n    carrier: local\n",  # 段内锚点
        "test_units:\n  - name: >\n    layers:\n      - unit\n    carrier: local\n",     # 值位折叠指示符（§10.1 [禁止]）
        "test_units:\n  - name: >-\n    layers:\n      - unit\n    carrier: local\n",    # 折叠带修饰形态
        "test_units:\n  - name: x\n    layers:\n      - unit\n    carrier: |\n",         # carrier 位折叠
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


def test_plan_all_not_needed_allows_without_evidence(tmp_path):
    """计划三层全 not_needed（各带理由）-> 放行，无证据也不阻断（原档位 1 的等价出口）。"""
    _write(tmp_path, PLAN, _plan(
        ("unit", "not_needed", "仅改文档"),
        ("systest", "not_needed", "无环境行为改动"),
        ("e2e", "not_needed", "无用户场景改动"),
    ))
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["reasons"] == []
    assert r["per_layer"] == {"unit": "skipped", "systest": "skipped", "e2e": "skipped"}
    assert r["evidence_source"] == {}


def test_broken_declaration_visible_when_waivers_skip_accounting(tmp_path):
    """unit / systest 双双显式豁免 + 声明不可解析 -> 放行但 notes 记声明面损坏（非阻断可见）。"""
    _write(tmp_path, "deploy/project.yaml",
           "test_units:\n  - name: >\n    layers:\n      - unit\n    carrier: local\n")
    _write(tmp_path, PLAN, _plan(
        ("unit", "not_needed", "仅改文档"),
        ("systest", "not_needed", "无环境行为改动"),
        ("e2e", "needed"),
    ))
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["reasons"] == []
    assert r["notes"], "声明面损坏 [必须] 进 notes 可见"
    assert any("声明不可解析" in n for n in r["notes"])
    assert any("第 2 行" in n for n in r["notes"])


def test_broken_declaration_notes_empty_when_layer_activated(tmp_path):
    """激活层路径：tu_err 进 reasons 阻断，不重复进 notes（非阻断通道不被滥用）。

    只断言「声明面损坏不进 notes」这一条：notes 通道允许承载其他非阻断事实
    （如未声明 static_checks），本用例不据此判空。
    """
    _write(tmp_path, "deploy/project.yaml",
           "test_units:\n  - name: >\n    layers:\n      - unit\n    carrier: local\n")
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert any("声明不可解析" in reason for reason in r["reasons"])
    assert not any("声明不可解析" in note for note in r["notes"])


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


def test_code_fingerprint_ignores_governance_but_not_triad(tmp_path):
    """FINGERPRINT_EXCLUDES 含治理报告目录（退出指纹树，消除 T2 自指过期）；
    三方案文档仍留在树内——变更 requirements / proposals / test-plans 均改变指纹。"""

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
    _triad(tmp_path)
    git("add", "-A")
    git("commit", "-m", "init")

    fp1 = worktree_merge_check.code_fingerprint(tmp_path)

    # 治理报告变更：不影响指纹（已排除）
    _write(tmp_path, "dev-notes/governance/2026-11/report.md", "# 治理报告\n")
    git("add", "-A")
    git("commit", "-m", "governance")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    # 三方案变更：影响指纹（被验证对象的一部分，证据指纹必须覆盖含计划的树）
    _write(tmp_path, "dev-notes/proposals/feature-x/README.md",
           "## 决策摘要\n\n迭代 feature-x 的修订决策（承接 R-1）。\n")
    git("add", "-A")
    git("commit", "-m", "proposal")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp1


def test_docs_triad_all_present_passes(tmp_path):
    """三方案全齐（同名 + 非空壳 + 互引）-> docs_triad 全 ok 且不产生阻断 reasons。"""
    _triad(tmp_path)
    t = worktree_merge_check.docs_triad(tmp_path, "feature-x")
    assert {k: v for k, v in t.items() if k != "reasons"} == {
        "requirements": "ok",
        "proposals": "ok",
        "test-plans": "ok",
        "cross_refs": "ok",
    }
    assert t["reasons"] == []
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "本迭代无系统内改动"),
                                 ("e2e", "not_needed", "无用户可见面")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is True
    assert r["docs_triad"]["cross_refs"] == "ok"


def test_docs_triad_missing_one_blocks(tmp_path):
    """缺一（proposals README 缺）-> proposals=missing，门禁阻断且 reasons 给补课路径。"""
    _triad(tmp_path)
    (tmp_path / "dev-notes" / "proposals" / "feature-x" / "README.md").unlink()
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["proposals"] == "missing"
    assert r["docs_triad"]["cross_refs"] == "ok"
    assert any("proposals" in x and "补课" in x for x in r["reasons"])


def test_docs_triad_hollow_blocks(tmp_path):
    """空壳（README 无二级标题与引用锚）-> hollow，阻断（防空壳骗过存在性）。"""
    _triad(tmp_path)
    _write(tmp_path, "dev-notes/requirements/feature-x/README.md",
           "# 需求\n\n只有一级标题的空壳正文。\n")
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "hollow"
    assert any("空壳" in x for x in r["reasons"])


def test_docs_triad_broken_cross_refs_block(tmp_path):
    """互引断（test-plans 未以 R-<n> 引用需求项）-> cross_refs=broken，阻断。"""
    _triad(tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _write(tmp_path, "dev-notes/test-plans/feature-x/README.md",
           "## 测试计划\n\n参见[需求总览](../requirements/feature-x/README.md)，正文不含需求项标识。\n")
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["test-plans"] == "ok"
    assert r["docs_triad"]["cross_refs"] == "broken"
    assert any("互引断裂" in x and "R-" in x for x in r["reasons"])


def test_docs_triad_all_missing_blocks(tmp_path):
    """零三方案（旧形态树）-> 三项全 missing，阻断且 reasons 含三条补课路径。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "missing"
    assert r["docs_triad"]["proposals"] == "missing"
    assert r["docs_triad"]["test-plans"] == "missing"
    assert sum(1 for x in r["reasons"] if "补课" in x) == 3


def test_code_fingerprint_no_repo_returns_none(tmp_path):
    """非 git 仓库 -> 指纹为 None（由判定层阻断）。"""
    assert worktree_merge_check.code_fingerprint(tmp_path) is None


def test_incomplete_tasks_reported_not_blocking(tmp_path):
    """change 任务未完成 -> 只报数、不阻断（人判；见 change compound-verdict-gates）。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 写文档\n- [ ] 1.2 再写文档\n", encoding="utf-8")
    _write(tmp_path, PLAN, _plan(
        ("unit", "not_needed", "仅改文档"),
        ("systest", "not_needed", "无环境行为改动"),
        ("e2e", "not_needed", "无用户场景改动"),
    ))
    r = _judge(tmp_path, change_dir=change_dir)
    assert r["allowed"] is True
    assert r["task_completeness"]["incomplete"] == 1
    assert r["reasons"] == []


def test_all_tasks_done_pass(tmp_path):
    """change 任务全勾 -> 不因完整性阻断。"""
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 写文档\n- [x] 1.2 再写文档\n", encoding="utf-8")
    _write(tmp_path, PLAN, _plan(
        ("unit", "not_needed", "仅改文档"),
        ("systest", "not_needed", "无环境行为改动"),
        ("e2e", "not_needed", "无用户场景改动"),
    ))
    r = _judge(tmp_path, change_dir=change_dir)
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


# ---- 证据寻址：按 code_fingerprint 在全库 latest/ 定位（模型 B，任务 1.1-1.6）----

def _evidence_at(root, rel, fp=FP, layer="unit", app="svc-a"):
    """在任意相对目录写一份最小合法证据（构造 runs/ 等非常规落点用）。"""
    target = Path(root) / rel / "summary.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "layer": layer,
        "app": app,
        "status": "pass",
        "reason": "",
        "code_fingerprint": fp,
        "counts": _counts(),
    }
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


_ALL_SKIPPED = (
    ("systest", "not_needed", "无环境行为改动"),
    ("e2e", "not_needed", "无用户场景改动"),
)


def test_resolve_evidence_returns_path_and_diag(tmp_path):
    """resolve_evidence 直测：命中返回路径并记录扫描数；指纹不符返回 None。"""
    _evidence(tmp_path, "unit", app="svc-a", feature="d1")
    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "unit", "svc-a", FP)
    assert path is not None and path.name == "summary.json"
    assert "test-reports" in str(path)
    assert diag["scanned"] == 1 and diag["candidates"] == 1

    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "unit", "svc-a", "fp-nope")
    assert path is None
    assert diag["candidates"] == 1 and diag["mismatched"] == 1


def test_resolve_evidence_e2e_single_file_form(tmp_path):
    """e2e 恒项目一份：路径形态为 <feature>/latest/e2e/summary.json。"""
    _evidence(tmp_path, "e2e", feature="de")
    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "e2e", None, FP)
    assert path is not None
    assert path.parts[-2] == "e2e" and path.parts[-3] == "latest" and path.parts[-4] == "de"
    assert diag["scanned"] == 1


def test_evidence_resolved_across_feature_dir(tmp_path):
    """证据目录名 ≠ change 名，但指纹相同 -> 仍被采信（目录名降为标签）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a", feature="other-feature")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["evidence_source"] == {"unit/svc-a": "other-feature"}


def test_evidence_units_resolved_from_different_dirs(tmp_path):
    """各层/各单位的证据可分散在不同 feature 目录，逐单位解析各自命中。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed"), ("e2e", "needed")))
    _evidence(tmp_path, "unit", app="svc-a", feature="dir-a")
    _evidence(tmp_path, "systest", app="svc-a", feature="dir-b")
    _evidence(tmp_path, "e2e", feature="dir-c")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["evidence_source"] == {
        "unit/svc-a": "dir-a",
        "systest/svc-a": "dir-b",
        "e2e": "dir-c",
    }


def test_evidence_runs_dir_ignored(tmp_path):
    """只扫 latest/，不扫 runs/（历史留档不得充当当前面）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence_at(tmp_path, "dev-notes/test-reports/feature-x/runs/2026-11-01T00-00-00/unit/svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"


def test_evidence_multiple_matches_sorted_first(tmp_path):
    """同指纹多命中 -> 按完整路径字符串排序取第一（结果确定）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a", feature="zeta")
    _evidence(tmp_path, "unit", app="svc-a", feature="alpha")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["evidence_source"]["unit/svc-a"] == "alpha"


def test_no_match_reason_locates_fingerprint_and_scan(tmp_path):
    """无命中 -> missing，理由含指纹前 7 位与已扫描 feature 目录数（可定位）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-other-1", feature="d1")
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-other-2", feature="d2")
    r = _judge(tmp_path)
    assert r["per_layer"]["unit"] == "missing"
    reason = " ".join(r["reasons"])
    assert FP[:7] in reason
    assert "已扫描 2 个" in reason
    assert r["evidence_source"] == {}


def test_no_plan_no_evidence_blocks_without_tier(tmp_path):
    """无计划即阻断：无计划、无证据 -> 全层 missing，且输出不再含 tier。"""
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert "tier" not in r
    assert set(r["per_layer"]) == {"unit", "systest", "e2e"}
    assert all(v == "missing" for v in r["per_layer"].values())
    assert any("测试计划缺失" in reason for reason in r["reasons"])
    assert r["plan_source"] is None


def test_tier_machinery_absent(tmp_path):
    """回潮守卫：档位机器不得重新出现在门禁引擎（合并 / rebase / 重取某侧都可能带回）。

    三处断言都落在定义形态与对外契约上，不做整份源码的子串匹配——
    注释与文档里正当提及「档位已退休」不属于残留。
    """
    # ① 模块内不存在档位符号的定义（def / 顶层赋值）——AST 视角
    src = Path(worktree_merge_check.__file__).read_text(encoding="utf-8")
    defined: set = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defined.add(node.name)
        elif isinstance(node, ast.Assign):
            defined.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            defined.add(node.target.id)
    residue = sorted(defined & TIER_SYMBOLS)
    assert residue == [], f"档位符号重新出现定义：{residue}"

    # ② judge 输出不含 tier / tier_basis / tier_trigger_files 键
    r = _judge(tmp_path)
    for key in ("tier", "tier_basis", "tier_trigger_files"):
        assert key not in r, f"judge 输出含档位键：{key}"

    # ③ --help 文本不含 --base（字节级匹配，规避 Windows 管道编码差异）
    engine = Path(worktree_merge_check.__file__)
    proc = subprocess.run([sys.executable, str(engine), "--help"], capture_output=True)
    assert proc.returncode == 0
    assert b"--base" not in proc.stdout + proc.stderr, "--help 仍暴露 --base 参数"


# ---------------- 静态检查（AGENTS-test.md §4.4 / AGENTS-deploy.md §10.1） ----------------

def _static(*specs):
    """拼 `static_checks` 段（受限形状；specs = [(name, cmd, unit)]）。"""
    lines = ["static_checks:"]
    for name, cmd, unit in specs:
        lines.append(f"  - name: {name}")
        lines.append(f"    cmd: {cmd}")
        lines.append(f"    unit: {unit}")
    return "\n".join(lines) + "\n"


def _declare_checks(root, *specs):
    """写声明面：test_units（svc-a unit / local）+ static_checks。"""
    body = _units(("svc-a", ["unit"])) + _static(*specs)
    _write(root, "deploy/project.yaml", body)


def _check_evidence(root, name, rc=0, fp=FP, unit="svc-a", feature="feature-x"):
    """在 dev-notes/test-reports/<feature>/latest/checks/<name>.json 写一份检查证据。"""
    payload = {
        "name": name,
        "unit": unit,
        "cmd": "bash -n a.sh",
        "rc": rc,
        "code_fingerprint": fp,
        "ts": "2026-11-04T00:00:00Z",
    }
    p = _write(root, f"dev-notes/test-reports/{feature}/latest/checks/{name}.json",
               json.dumps(payload, ensure_ascii=False))
    return p


_EXEMPT_PLAN = (("unit", "not_needed", "仅改文档"), ("systest", "not_needed", "无环境行为改动"),
                ("e2e", "not_needed", "无用户场景改动"))


def test_static_check_pass_allows(tmp_path):
    """① 合法声明 + 证据 rc=0 且指纹一致 -> per_check[name]=pass，allowed 不变。"""
    _declare_checks(tmp_path, ("shell-syntax", "bash -n a.sh", "svc-a"))
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    _check_evidence(tmp_path, "shell-syntax")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["reasons"] == []
    assert r["per_check"] == {"shell-syntax": "pass"}


def test_static_check_missing_evidence_blocks(tmp_path):
    """② 声明了但无证据 -> not_executed 且阻断（承诺未兑现）。"""
    _declare_checks(tmp_path, ("shell-syntax", "bash -n a.sh", "svc-a"))
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_check"] == {"shell-syntax": "not_executed"}
    assert any("shell-syntax" in reason and "未执行" in reason for reason in r["reasons"])


def test_static_check_rc_nonzero_blocks(tmp_path):
    """③ 证据 rc≠0 -> fail 且阻断（检查未通过）。"""
    _declare_checks(tmp_path, ("shell-syntax", "bash -n a.sh", "svc-a"))
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    _check_evidence(tmp_path, "shell-syntax", rc=2)
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_check"] == {"shell-syntax": "fail"}
    assert any("shell-syntax" in reason and "rc=2" in reason for reason in r["reasons"])


def test_static_check_stale_fingerprint_blocks(tmp_path):
    """证据指纹与当前代码不符 -> stale 且阻断（重跑即愈）。"""
    _declare_checks(tmp_path, ("shell-syntax", "bash -n a.sh", "svc-a"))
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    _check_evidence(tmp_path, "shell-syntax", fp="fp-old")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_check"] == {"shell-syntax": "stale"}
    assert any("指纹" in reason for reason in r["reasons"])


def test_static_checks_undeclared_notes_only(tmp_path):
    """④ 声明键缺失 -> 只进 notes，allowed 仍为 true（声明驱动而非缺失驱动）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_check"] == {}
    assert any("未声明静态检查" in note for note in r["notes"])


def test_static_checks_explicit_empty_allows_without_note(tmp_path):
    """`static_checks: []` = 显式声明无检查 -> 放行且不产生「未声明」备注。"""
    body = _units(("svc-a", ["unit"])) + "static_checks: []\n"
    _write(tmp_path, "deploy/project.yaml", body)
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_check"] == {}
    assert r["notes"] == []
    checks, err = worktree_merge_check.static_checks_of(tmp_path)
    assert (checks, err) == ([], None)


def test_parser_static_checks_valid_flat(tmp_path):
    """受限解析器：合法平铺 + `#` 注释 -> 解析出检查清单（形状与 test_units 同规则）。"""
    body = (
        "static_checks:   # 静态检查\n"
        "  - name: shell-syntax\n"
        "    cmd: bash -n scripts/*.sh\n"
        "    unit: svc-a\n"
    )
    _write(tmp_path, "deploy/project.yaml", body)
    checks, err = worktree_merge_check.static_checks_of(tmp_path)
    assert err is None
    assert checks == [{"name": "shell-syntax", "cmd": "bash -n scripts/*.sh", "unit": "svc-a"}]


def test_parser_static_checks_absent_returns_none(tmp_path):
    """未声明 -> (None, None)，由判定层记 notes（不阻断）。"""
    _write(tmp_path, "deploy/project.yaml", _units(("svc-a", ["unit"])))
    assert worktree_merge_check.static_checks_of(tmp_path) == (None, None)


def test_static_checks_malformed_fail_closed(tmp_path):
    """⑤ 畸形声明（未知键 / unit 引用不存在的单位 / 折叠标量 / 重名）-> fail-closed 且报行号。"""
    bodies = [
        "static_checks:\n  - name: x\n    cmd: bash -n a.sh\n    unit: svc-a\n    rc: 0\n",  # 未知键
        "static_checks:\n  - name: x\n    cmd: >\n    unit: svc-a\n",                        # 折叠指示符
        "static_checks: [{name: x, cmd: bash -n a.sh, unit: svc-a}]\n",                      # 整段流式
        "static_checks:\n  - name: x\n    cmd: bash -n a.sh\n",                              # 缺 unit
        "static_checks:\n  - name: x\n    unit: svc-a\n",                                    # 缺 cmd
        "static_checks:\n  - name: x\n    cmd: bash -n a.sh\n    unit: svc-a\n"
        "  - name: x\n    cmd: bash -n b.sh\n    unit: svc-a\n",                             # 检查名重复
    ]
    for body in bodies:
        root = tmp_path / hex(hash(body) & 0xFFFF)
        _write(root, "deploy/project.yaml", _units(("svc-a", ["unit"])) + body)
        checks, err = worktree_merge_check.static_checks_of(root)
        assert checks is None, body
        assert err and "行" in err, (body, err)

    # 引用不存在的单位：解析通过但判定层 fail-closed（需 test_units 上下文）
    root = tmp_path / "ghost"
    _declare_checks(root, ("shell-syntax", "bash -n a.sh", "ghost"))
    _write(root, PLAN, _plan(*_EXEMPT_PLAN))
    r = _judge(root)
    assert r["allowed"] is False
    assert r["per_check"] == {}
    assert any("unit" in reason and "fail-closed" in reason for reason in r["reasons"])
