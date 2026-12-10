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
  - 证据寻址：按 code_fingerprint 在迭代内 dev-notes/feature/<迭代>/test-reports/latest/**
    内定位（回落收容面已退役，不进门禁寻址），
    目录名只是标签；只扫 latest/ 不扫 runs/；
    迭代外（其他迭代 / 根面）证据不寻址；无命中 -> missing 且理由含指纹前缀与扫描数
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
    docs / articles（交付内容非被验证对象）亦排除（F-27）；三方案文档变更仍改变
    指纹（留在树内）
  - docs_triad（AGENTS-docs.md §1.8 机械判据）：全齐放行 / 缺一 missing 阻断（含补课路径）/
    空壳 hollow 阻断 / 互引断 broken 阻断 / 全缺三项 missing 阻断
  - branch_binding（AGENTS-workbench.md §六绑定判定机械面）：1:1 / 基数 0 放行 /
    堆叠 fail-closed（reasons 含逐字 change 清单）/ 纯文档豁免不覆盖绑定 /
    merge master 后三点 diff 无 master 侧污染（关联集恒等自身）
  - 静态检查（AGENTS-test-flow.md §2.4）：声明 + 证据 rc=0 -> per_check=pass；
    声明后证据缺失 -> not_executed 阻断；rc≠0 -> fail 阻断；指纹不符 -> stale 阻断；
    声明键缺失 -> 只进 notes 不阻断；`[]` = 显式无检查；
    畸形声明（未知键 / 缺字段 / 折叠 / 流式 / 重名 / unit 引用不存在的单位）fail-closed
  - reverify 指引块（add-g3-reverify-guidance，D1-D7）：阻断时四字段齐备
    （expected_fingerprint 与判定同源 / needed_layers 与表态+声明面同构 /
    machine_pointer 读装配面 / master_ahead_commits 数值）、放行 null、
    迭代解析失败早退路径同样填充
"""

import ast
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import worktree_merge_check  # noqa: E402


def _write(tmp_path, rel, content=""):
    """在 tmp_path 下写相对路径文件并返回其 Path。"""
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if content:
        p.write_text(content, encoding="utf-8")
    return p


PLAN = "dev-notes/feature/2026.11.08-feature-x/test-plan.md"
EVIDENCE = "dev-notes/feature/2026.11.08-feature-x/test-reports/latest"
ITER = "2026.11.08-feature-x"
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


_LATEST_SCHEME = object()


def _evidence(root, layer, status="pass", app=None, fp=FP, counts=None, reason="", carrier=None,
              feature=None, scheme=_LATEST_SCHEME):
    """写一份层证据。

    `feature=None` -> 迭代内路径 `dev-notes/feature/<迭代>/test-reports/latest/<layer>[/<app>]/summary.json`；
    给定 `feature` -> 根布局 `dev-notes/test-reports/<feature>/latest/...`（回落收容面，
    已退役——仅用于证明其不再被寻址）。
    `feature` 只是组织标签（模型 B：判定按 code_fingerprint 寻址，不认目录名）；
    carrier 模拟存量：缺省不写字段。
    `scheme` 模拟口径字段：缺省写当前口径（新证据形态）；显式 `None` 模拟旧证据
    （无口径，判定应记 missing）。
    """
    if feature is None:
        rel = f"dev-notes/feature/{ITER}/test-reports/latest/{layer}"
    else:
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
    if scheme is _LATEST_SCHEME:
        scheme = worktree_merge_check.fingerprint_scheme()
    if scheme is not None:
        payload["fingerprint_scheme"] = scheme
    target.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return target


def _plan(*stances):
    """拼含 test-stances fence 的测试计划文本（AGENTS-test.md §1.3；stances = [(layer, stance[, reason])]）。

    形如迭代 `test-plan.md` 模板骨架（覆盖取舍 / 分层表态 / 通过标准），使 docs_triad
    结构判据同时可判；散文行刻意不含任何层关键词——激活只认机器读表态段（散文不参与判定）。
    """
    lines = [
        "# 迭代测试计划：feature-x",
        "",
        "## 覆盖取舍",
        "",
        "覆盖 R-1。按验证成本与风险决定各层范围。",
        "",
        "## 分层表态",
        "",
        "```test-stances",
        "layer_stances:",
    ]
    for entry in stances:
        layer, stance = entry[0], entry[1]
        lines.append(f"  - layer: {layer}")
        lines.append(f"    stance: {stance}")
        if len(entry) > 2:
            lines.append(f'    reason: "{entry[2]}"')
    lines.append("```")
    lines += ["", "## 通过标准", "", "- 各层命令全绿。", ""]
    return "\n".join(lines)


def _judge(root, change_dir=None, fp=FP, triad=True, scheme=None):
    """judge 包装（迭代固定 `ITER`；默认先写齐备三件套，使既有用例聚焦 G3/表态/证据路径）。

    `triad=False` 供 docs_triad 用例自建三件套形态（先 `_triad` 再变异再判定）。
    `scheme` 供指纹口径三态用例注入期望口径（`None` = 由判定器现算）。
    """
    if triad:
        _triad(root)
    return worktree_merge_check.judge(root, iteration=ITER, change_dir=change_dir,
                                      expected_fingerprint=fp, expected_scheme=scheme,
                                      engine_check=False)


def _triad(root, feature="feature-x"):
    """写齐备三件套（AGENTS-docs.md §1.8 机械判据）：迭代目录内三固定文件 + 互引可检。

    结构按执行引擎旁模板骨架（H2 齐 + 每节去占位后非空）；requirements 带 R-1 标识、
    test-plan 以 R-1 引用其覆盖的需求项。已存在的文件不覆盖——既有用例先写的
    测试计划（含表态段）不被冲掉。
    """
    readme = (
        f"# 迭代：{feature}\n\n"
        f"## 迭代目标\n\n样例迭代。\n\n"
        f"**分支**：feature/{feature}\n"
        f"**批次**：2026.11.08\n"
    )
    docs = {
        "README.md": readme,
        "requirements.md": (
            f"# 迭代需求：{feature}\n\n"
            f"- 分支：feature/{feature}\n- 批次：2026.11.08\n\n"
            "## 需求清单\n\n- R-1 样例需求\n\n"
            "## 优先级\n\n| 序号 | 优先级 | 依据 |\n|---|---|---|\n| R-1 | P1 | 样例依据 |\n\n"
            "## 判据摘要\n\n- R-1：样例判据\n\n"
            "## 下游承接项\n\n| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |\n"
            "|---|---|---|---|\n| 无 | 无 | 否 | 无 |\n"
        ),
        "design.md": (
            f"# 迭代技术方案：{feature}\n\n"
            f"- 分支：feature/{feature}\n- 批次：2026.11.08\n\n"
            "## 背景与约束\n\n- 样例背景\n\n"
            "## 决策摘要\n\n| 序号 | 决策 | 理由 | 备选与否决原因 |\n|---|---|---|---|\n"
            "| D1 | 样例决策 | 样例理由 | 样例备选 |\n\n"
            "## 关键取舍\n\n- 样例取舍\n\n"
            "## 下游承接项\n\n| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |\n"
            "|---|---|---|---|\n| 无 | 无 | 否 | 无 |\n"
        ),
        "test-plan.md": _plan(("unit", "not_needed", "样例：无单元改动"),
                              ("systest", "not_needed", "样例：无系统内改动"),
                              ("e2e", "not_needed", "样例：无用户场景改动")),
        "lifecycle.json": json.dumps({
            "iteration": ITER,
            "branch": f"feature/{feature}",
            "run_id": "20261108-000000",
            "objects": [{
                "object_id": "sample-commit",
                "object_type": "commit",
                "identity_value": "0" * 40,
                "lifetime": "ephemeral",
                "owner": "repo",
                "stage": "qualify",
                "state": "created",
                "last_action": "commit",
                "next_action": "push",
                "evidence": "样例",
                "blocked": None,
                "skip_reason": None,
                "skip_authority": None,
            }],
        }, ensure_ascii=False),
    }
    for filename, content in docs.items():
        rel = f"dev-notes/feature/{ITER}/{filename}"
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
        "unit/svc-a": ITER,
        "systest/svc-a": ITER,
        "e2e": ITER,
    }
    assert r["plan_source"] == ITER
    assert r["iteration"] == ITER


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


def test_stance_reason_contradicted_by_declaration_blocks(tmp_path):
    """理由称「未声明该层」而声明面确有单位负该层义务 -> 阻断（F-149 D1）。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "test_units 未声明 systest 层"), ("e2e", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert any("与声明面矛盾" in x for x in r["reasons"])


def test_stance_legit_waiver_noted_not_blocked(tmp_path):
    """合法豁免（理由不含否定声明）-> 放行；声明面覆盖时只记 notes，不改 allowed。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "本轮无运行时改动，无环境对象"), ("e2e", "not_needed", "无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["per_layer"]["systest"] == "skipped"
    assert any("systest" in n and "not_needed" in n for n in r["notes"])


def test_stance_undeclared_layer_no_note(tmp_path):
    """声明面不含该层 -> 既不阻断也无声明面提示（理由不受声明面约束）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "本轮无环境对象"), ("e2e", "not_needed", "无用户场景")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert not any("systest" in n and "not_needed" in n for n in r["notes"])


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


def test_plan_text_scoped_to_iteration(tmp_path):
    """计划只读本迭代的 test-plan.md，其他迭代的计划不得改变本迭代的判定。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "not_needed", "无环境行为改动"), ("e2e", "not_needed", "无用户场景改动")))
    _write(tmp_path, "dev-notes/feature/2026.11.08-other-feature/test-plan.md", "端到端测试\n")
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
        "  - name: aindops\n"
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
        {"name": "aindops", "layers": ["unit", "systest"], "carrier": "local"},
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
    """FINGERPRINT_EXCLUDES 按路径段排除治理报告与证据目录；
    三件套文档仍留在树内——变更 requirements / design / test-plan 均改变指纹。"""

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

    # 治理报告 / 迭代内证据变更：不影响指纹（路径段排除）
    _write(tmp_path, "dev-notes/governance/2026-11/report.md", "# 治理报告\n")
    _write(tmp_path, f"{EVIDENCE}/unit/svc-a/summary.json", "{}")
    git("add", "-A")
    git("commit", "-m", "governance+evidence")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    # 三件套变更：影响指纹（被验证对象的一部分，证据指纹必须覆盖含计划的树）
    _write(tmp_path, f"dev-notes/feature/{ITER}/design.md",
           (tmp_path / f"dev-notes/feature/{ITER}/design.md").read_text(encoding="utf-8")
           + "\n修订：样例决策补充。\n")
    git("add", "-A")
    git("commit", "-m", "design")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp1


def test_code_fingerprint_ignores_docs_and_articles(tmp_path):
    """FINGERPRINT_EXCLUDES 含 docs / articles 段（F-27）：交付内容（规划文档 / 文章）
    非被验证对象，变更不影响指纹；同轮改代码仍变；三件套（test-plan）仍覆盖。"""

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
    _write(tmp_path, "src/a.py", "x = 1\n")
    _write(tmp_path, "docs/charter.md", "# 路线图\n")
    _write(tmp_path, "articles/lead/01.md", "# 文章\n")
    plan_rel = PLAN
    plan_text = "# 测试计划\n\n```test-stances\nunit: needed\n```\n"
    _write(tmp_path, plan_rel, plan_text)
    git("add", "-A")
    git("commit", "-m", "init")

    fp1 = worktree_merge_check.code_fingerprint(tmp_path)

    # ① docs-only 变更：不影响指纹（交付内容非被验证对象）
    _write(tmp_path, "docs/charter.md", "# 路线图\n\n- 已交付 x\n")
    git("add", "-A")
    git("commit", "-m", "docs")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    # ② articles-only 变更：不影响指纹
    _write(tmp_path, "articles/lead/01.md", "# 文章\n\n修订。\n")
    git("add", "-A")
    git("commit", "-m", "articles")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    # ③ 同轮 docs + 代码变更：指纹变
    _write(tmp_path, "docs/charter.md", "# 路线图\n\n- 已交付 x\n- 已交付 y\n")
    _write(tmp_path, "src/a.py", "x = 2\n")
    git("add", "-A")
    git("commit", "-m", "docs+code")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp1

    # 回归：三件套（test-plan）变更仍变指纹（被验证对象，留树内判据不变）
    fp2 = worktree_merge_check.code_fingerprint(tmp_path)
    _write(tmp_path, plan_rel,
           (tmp_path / plan_rel).read_text(encoding="utf-8") + "\n修订：覆盖取舍补充。\n")
    git("add", "-A")
    git("commit", "-m", "plan")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp2


def test_fingerprint_excludes_nested_test_reports_segment(tmp_path):
    """排除口径按路径段：任意层级的 `test-reports` 段（如 `x/test-reports/y/z.md`）均排除。"""

    def git(*args):
        subprocess.run(
            ["git", "-C", str(tmp_path), *args],
            check=True, capture_output=True, text=True,
        )

    git("init")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    _write(tmp_path, "src/a.py", "x = 1\n")
    _write(tmp_path, "x/test-reports/y/z.md", "证据\n")
    git("add", "-A")
    git("commit", "-m", "init")
    fp1 = worktree_merge_check.code_fingerprint(tmp_path)

    _write(tmp_path, "x/test-reports/y/z.md", "证据 2\n")
    git("add", "-A")
    git("commit", "-m", "evidence")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1


def test_fingerprint_excludes_parity_with_defaults():
    """① parity 守卫（design D2）：排除段闭集只在 `norms/agents-defaults.yaml`
    `fingerprint.excludes` 手写一份，`FINGERPRINT_EXCLUDES` 是它的实现投影，
    分叉即红。默认值文件缺失 / 缺段 / 解析失败 -> 跳过（兜底行为由其余
    指纹用例覆盖：临时树无 norms/ 时走内置兜底）。"""
    root = Path(__file__).resolve().parents[3]
    loaded = worktree_merge_check.load_fingerprint_excludes(root)
    if loaded is None:
        pytest.skip("norms/agents-defaults.yaml 无 fingerprint.excludes（兜底形态，parity 无对象）")
    assert tuple(loaded) == tuple(worktree_merge_check.FINGERPRINT_EXCLUDES)


def test_code_fingerprint_loads_excludes_from_defaults(tmp_path):
    """① 补充：默认值段被实现消费——tmp 树内 `norms/agents-defaults.yaml` 声明
    `fingerprint.excludes: [zzz-seg]`，`data/zzz-seg/f.txt` 变更不影响指纹（读取路径生效）。"""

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
    _write(tmp_path, "src/a.py", "x = 1\n")
    _write(tmp_path, "norms/agents-defaults.yaml",
           "fingerprint:\n  excludes:\n    - zzz-seg\n")
    _write(tmp_path, "data/zzz-seg/f.txt", "自定义排除段\n")
    git("add", "-A")
    git("commit", "-m", "init")
    fp1 = worktree_merge_check.code_fingerprint(tmp_path)

    _write(tmp_path, "data/zzz-seg/f.txt", "自定义排除段 2\n")
    git("add", "-A")
    git("commit", "-m", "custom-segment")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1


def test_code_fingerprint_ignores_bookkeeping_files(tmp_path):
    """② 记账面出树（F-93 / F-79）：`tasks.md`（进度勾选）/ `lifecycle.json`（C 表
    运行时清单）/ `issues.md` / `backlog.md`（治理台账）变更不影响指纹；被测与
    一致性面（`skills/` / `norms/`）变更必变——记账面各有自己的守卫面
    （completeness 判定 / `check_lifecycle_object_list.py` / ledger checker），指纹只守被测面。"""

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
    _write(tmp_path, "src/a.py", "x = 1\n")
    _write(tmp_path, "skills/x.py", "y = 1\n")
    _write(tmp_path, "norms/z.md", "# 规范\n")
    _write(tmp_path, "openspec/changes/active-change/tasks.md", "# Tasks\n\n- [ ] 1.1 实现\n")
    _write(tmp_path, "dev-notes/feature/2026.11.23-demo/lifecycle.json", "{}\n")
    _write(tmp_path, "dev-notes/issues.md", "# 问题台账\n")
    _write(tmp_path, "dev-notes/backlog.md", "# 需求台账\n")
    git("add", "-A")
    git("commit", "-m", "init")
    fp1 = worktree_merge_check.code_fingerprint(tmp_path)

    # ① 记账面变更：不影响指纹（勾任务 / C 表对齐 / 台账派发提交）
    _write(tmp_path, "openspec/changes/active-change/tasks.md", "# Tasks\n\n- [x] 1.1 实现\n")
    _write(tmp_path, "dev-notes/feature/2026.11.23-demo/lifecycle.json", "{\"c\": 1}\n")
    _write(tmp_path, "dev-notes/issues.md", "# 问题台账\n\n| F-93 | 样例行 |\n")
    _write(tmp_path, "dev-notes/backlog.md", "# 需求台账\n\n| D-32 | 样例行 |\n")
    git("add", "-A")
    git("commit", "-m", "bookkeeping")
    assert worktree_merge_check.code_fingerprint(tmp_path) == fp1

    # ② 被测与一致性面变更：必变
    _write(tmp_path, "skills/x.py", "y = 2\n")
    _write(tmp_path, "norms/z.md", "# 规范\n\n修订。\n")
    git("add", "-A")
    git("commit", "-m", "code+norm")
    assert worktree_merge_check.code_fingerprint(tmp_path) != fp1


def test_docs_triad_all_present_passes(tmp_path):
    """三件套全齐（结构 ⊇ 骨架 + 每节已填 + 互引）-> docs_triad 全 ok 且无阻断 reasons。"""
    _triad(tmp_path)
    t = worktree_merge_check.docs_triad(tmp_path, ITER)
    assert {k: v for k, v in t.items() if k != "reasons"} == {
        "requirements": "ok",
        "design": "ok",
        "test-plan": "ok",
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


def test_docs_triad_missing_file_blocks(tmp_path):
    """缺文件（design.md 缺）-> design=missing，门禁阻断且 reasons 给补课路径。"""
    _triad(tmp_path)
    (tmp_path / f"dev-notes/feature/{ITER}/design.md").unlink()
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["design"] == "missing"
    assert r["docs_triad"]["cross_refs"] == "ok"
    assert any("design" in x and "补课" in x for x in r["reasons"])


def test_docs_triad_missing_includes_producer_hint(tmp_path):
    """缺件时 reasons 追加补课方式（生产者 = aind-iteration-draft）（F-77 D1）。"""
    _triad(tmp_path)
    (tmp_path / f"dev-notes/feature/{ITER}/requirements.md").unlink()
    t = worktree_merge_check.docs_triad(tmp_path, ITER)
    assert any("aind-iteration-draft" in x and "人确认分层表态" in x for x in t["reasons"])


def test_docs_triad_complete_has_no_producer_hint(tmp_path):
    """三件套齐备时不得出现补课指引（防「已齐备也提示缺件」）。"""
    _triad(tmp_path)
    t = worktree_merge_check.docs_triad(tmp_path, ITER)
    assert t["reasons"] == []
    assert not any("aind-iteration-draft" in x for x in t["reasons"])


def test_docs_triad_placeholder_only_blocks(tmp_path):
    """只剩占位（照抄模板未填）-> requirements=unfilled，阻断且 reasons 可见。"""
    _triad(tmp_path)
    sk, err = worktree_merge_check.layout.parse_skeleton(
        worktree_merge_check.layout.template_path("requirements").read_text(encoding="utf-8")
    )
    assert err is None
    _write(tmp_path, f"dev-notes/feature/{ITER}/requirements.md", sk)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "unfilled"
    assert any("未填" in x for x in r["reasons"])


def test_docs_triad_missing_skeleton_section_blocks(tmp_path):
    """骨架缺节（删掉「判据摘要」）-> requirements=structure，阻断且 reasons 可见。"""
    _triad(tmp_path)
    text = (tmp_path / f"dev-notes/feature/{ITER}/requirements.md").read_text(encoding="utf-8")
    _write(tmp_path, f"dev-notes/feature/{ITER}/requirements.md", text.replace("## 判据摘要", "## 其他"))
    _declare(tmp_path, ("svc-a", ["unit"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "structure"
    assert any("缺少骨架小节" in x for x in r["reasons"])


def test_docs_triad_template_broken_blocks(tmp_path, monkeypatch):
    """模板不可用作判据（读不到执行引擎旁模板）-> template-broken，fail-closed 且阻断。"""
    _triad(tmp_path)
    monkeypatch.setattr(
        worktree_merge_check.layout, "template_path",
        lambda key: tmp_path / "no-such-template.md",
    )
    _declare(tmp_path, ("svc-a", ["unit"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "template-broken"
    assert any("模板不可用作判据" in x for x in r["reasons"])


def test_docs_triad_engine_side_template_wins(tmp_path):
    """worktree 内放「放宽骨架」的同名模板不改变判定（模板只读执行引擎旁）。"""
    _triad(tmp_path)
    worktree_merge_check.layout.TEMPLATE_DIR  # 引擎旁模板目录
    widened = tmp_path / "skills" / "_shared" / "templates" / "dev-notes"
    widened.mkdir(parents=True)
    (widened / "requirements.md").write_text(
        "```markdown\n# 放宽\n## 只要这一节\n```\n", encoding="utf-8")
    # 生效模板仍是引擎旁三节骨架：删掉「判据摘要」仍应判 structure
    text = (tmp_path / f"dev-notes/feature/{ITER}/requirements.md").read_text(encoding="utf-8")
    _write(tmp_path, f"dev-notes/feature/{ITER}/requirements.md", text.replace("## 判据摘要", "## 其他"))
    t = worktree_merge_check.docs_triad(tmp_path, ITER)
    assert t["requirements"] == "structure"


def test_docs_triad_broken_cross_refs_block(tmp_path):
    """互引断（test-plan 引用 requirements 中不存在的需求项）-> cross_refs=broken。"""
    _triad(tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    doc = _plan(("unit", "needed")).replace("覆盖 R-1。按验证成本与风险决定各层范围。", "覆盖 R-9。")
    _write(tmp_path, PLAN, doc)
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["test-plan"] == "ok"
    assert r["docs_triad"]["cross_refs"] == "broken"
    assert any("互引断裂" in x and "R-" in x for x in r["reasons"])


def test_docs_triad_all_missing_blocks(tmp_path):
    """迭代目录不存在 / 三件套全缺 -> 三项全 missing，阻断且三条补课路径。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["docs_triad"]["requirements"] == "missing"
    assert r["docs_triad"]["design"] == "missing"
    assert r["docs_triad"]["test-plan"] == "missing"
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
    stances, _reasons, err = worktree_merge_check.extract_declared_stances(text)
    assert err is None
    assert stances == {"unit": "needed", "systest": "not_needed"}
    assert "e2e" not in stances  # 未表态层缺失，由装配层视同 needed


def test_stances_parser_no_fence_means_all_needed():
    """无表态段（空文本 / 无 fence）-> ({}, None)：全层视同 needed。"""
    stances, _reasons, err = worktree_merge_check.extract_declared_stances("")
    assert err is None and stances == {}
    stances, _reasons, err = worktree_merge_check.extract_declared_stances("# 只有散文，无表态段\n")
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
        stances, _reasons, err = worktree_merge_check.extract_declared_stances(text)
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
    _evidence(tmp_path, "unit", app="svc-a")  # 迭代内
    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "unit", "svc-a", FP,
                                                       iteration=ITER)
    assert path is not None and path.name == "summary.json"
    assert "test-reports" in str(path)
    assert diag["scanned"] == 1 and diag["candidates"] == 1

    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "unit", "svc-a", "fp-nope",
                                                       iteration=ITER)
    assert path is None
    assert diag["candidates"] == 1 and diag["mismatched"] == 1


def test_resolve_evidence_e2e_single_file_form(tmp_path):
    """e2e 恒项目一份：路径形态为 latest/e2e/summary.json。"""
    _evidence(tmp_path, "e2e")  # 迭代内
    path, diag = worktree_merge_check.resolve_evidence(tmp_path, "e2e", None, FP,
                                                       iteration=ITER)
    assert path is not None
    assert path.parts[-2] == "e2e" and path.parts[-3] == "latest"
    assert diag["scanned"] == 1


def test_evidence_outside_iteration_not_addressed(tmp_path):
    """寻址面收窄为迭代内单路径（retire-fallback-evidence-face）：其他迭代目录内的
    同指纹证据不被采信（目录名降为组织标签，跨迭代不进门禁寻址面）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence_at(tmp_path, "dev-notes/feature/2026.11.08-other/test-reports/latest/unit/svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"
    assert r["evidence_source"] == {}


def test_evidence_units_resolved_in_iteration(tmp_path):
    """各层/各单位的证据在本迭代内逐单位解析各自命中（单路径寻址面）。"""
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed"), ("e2e", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    _evidence(tmp_path, "systest", app="svc-a")
    _evidence(tmp_path, "e2e")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["evidence_source"] == {
        "unit/svc-a": ITER,
        "systest/svc-a": ITER,
        "e2e": ITER,
    }


def test_evidence_runs_dir_ignored(tmp_path):
    """只扫 latest/，不扫 runs/（历史留档不得充当当前面）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence_at(tmp_path, f"dev-notes/feature/{ITER}/test-reports/runs/2026-11-01T00-00-00/unit/svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"


def test_no_match_reason_locates_fingerprint_and_scan(tmp_path):
    """无命中 -> missing，理由含指纹前 7 位与已扫描证据根数（可定位）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a", fp="fp-other-1")
    r = _judge(tmp_path)
    assert r["per_layer"]["unit"] == "missing"
    reason = " ".join(r["reasons"])
    assert FP[:7] in reason
    assert "已扫描 1 个" in reason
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


# ---------------- 静态检查（AGENTS-test-flow.md §2.4 / AGENTS-deploy.md §10.1） ----------------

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


def _check_evidence(root, name, rc=0, fp=FP, unit="svc-a"):
    """在迭代内 latest/checks/<name>.json 写一份检查证据（权威寻址面）。

    口径字段缺省写当前口径（新证据形态），使静态检查用例聚焦 rc 与指纹语义。
    """
    payload = {
        "name": name,
        "unit": unit,
        "cmd": "bash -n a.sh",
        "rc": rc,
        "code_fingerprint": fp,
        "fingerprint_scheme": worktree_merge_check.fingerprint_scheme(),
        "ts": "2026-11-04T00:00:00Z",
    }
    p = _write(root, f"dev-notes/feature/{ITER}/test-reports/latest/checks/{name}.json",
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


def test_static_checks_batch_missing_one_blocks(tmp_path):
    """六检查器批量声明（F-167）：任一缺证据 -> 该项 not_executed 且阻断，其余仍判 pass。"""
    specs = [
        ("check-norms", "python3 skills/_shared/tests/check_norms.py .", "svc-a"),
        ("check-norm-map", "python3 skills/_shared/tests/check_norm_map.py", "svc-a"),
        ("check-core-snapshot", "python3 skills/_shared/tests/check_core_snapshot.py", "svc-a"),
        ("check-skill-contracts", "python3 skills/_shared/tests/check_skill_contracts.py", "svc-a"),
        ("check-docs", "python3 skills/_shared/tests/check_docs.py", "svc-a"),
        ("check-skill-copy-sync", "python3 skills/_shared/tests/check_skill_copy_sync.py", "svc-a"),
    ]
    _declare_checks(tmp_path, *specs)
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    for name, _cmd, _unit in specs[:-1]:
        _check_evidence(tmp_path, name)
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_check"]["check-skill-copy-sync"] == "not_executed"
    assert all(r["per_check"][name] == "pass" for name, _c, _u in specs[:-1])
    assert any("check-skill-copy-sync" in reason for reason in r["reasons"])


def test_static_checks_batch_rc_nonzero_blocks(tmp_path):
    """六检查器批量声明：单检查 rc≠0 -> 该项 fail 且阻断（其余 pass 不掩盖失败）。"""
    specs = [
        ("check-norms", "python3 skills/_shared/tests/check_norms.py .", "svc-a"),
        ("check-norm-map", "python3 skills/_shared/tests/check_norm_map.py", "svc-a"),
        ("check-core-snapshot", "python3 skills/_shared/tests/check_core_snapshot.py", "svc-a"),
        ("check-skill-contracts", "python3 skills/_shared/tests/check_skill_contracts.py", "svc-a"),
        ("check-docs", "python3 skills/_shared/tests/check_docs.py", "svc-a"),
        ("check-skill-copy-sync", "python3 skills/_shared/tests/check_skill_copy_sync.py", "svc-a"),
    ]
    _declare_checks(tmp_path, *specs)
    _write(tmp_path, PLAN, _plan(*_EXEMPT_PLAN))
    for name, _cmd, _unit in specs:
        _check_evidence(tmp_path, name, rc=(3 if name == "check-docs" else 0))
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert r["per_check"]["check-docs"] == "fail"
    assert any("check-docs" in reason and "rc=3" in reason for reason in r["reasons"])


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
    # 显式 `static_checks: []` 不得产生「未声明静态检查」备注；其他 notes（如声明面覆盖提示）不受本用例约束
    assert not any("未声明静态检查" in note for note in r["notes"])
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


# ---- 任务 3.1：迭代解析（目录名快路径 + 页脚确认，四态）----

def _iter_readme(root, rel, branch, batch="2026.11.08"):
    _write(root, f"{rel}/README.md",
           f"# 迭代\n\n## 迭代目标\n\n样例。\n\n**分支**：{branch}\n**批次**：{batch}\n")


def test_resolve_iteration_ok_by_suffix_and_footer(tmp_path):
    """目录名后缀命中 + 页脚全 ref 一致 -> ok。"""
    _iter_readme(tmp_path, "dev-notes/feature/2026.11.08-feature-x", "feature/feature-x")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/feature-x")
    assert r["status"] == "ok"
    assert Path(r["dir"]).name == "2026.11.08-feature-x"


def test_resolve_iteration_declaration_form_without_branch_footer(tmp_path):
    """声明制形态：页脚无 `**分支**`、目录名唯一 + `**change 清单**` -> ok（F-02 引擎侧落地）。"""
    _write(tmp_path, "dev-notes/feature/2026.11.08-feature-x/README.md",
           "# 迭代：feature-x\n\n**批次**：2026.11.08\n**change 清单**：a, b\n")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/feature-x")
    assert r["status"] == "ok"
    assert Path(r["dir"]).name == "2026.11.08-feature-x"
    assert "声明制形态" in r["reason"]


def test_resolve_iteration_without_branch_and_declaration_is_mismatch(tmp_path):
    """页脚既无 `**分支**` 也无 `**change 清单**` -> mismatch（身份不可确认，fail-closed）。"""
    _write(tmp_path, "dev-notes/feature/2026.11.08-feature-x/README.md",
           "# 迭代\n\n无身份声明。\n")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/feature-x")
    assert r["status"] == "mismatch"
    assert "无 **change 清单** 声明" in r["reason"]


def test_identity_chain_requires_feature_prefix(tmp_path):
    """DSH 建树补步必要：`feature/<change>` 全 ref -> ok；裸 `<change>`（未 switch）-> missing。"""
    _iter_readme(
        tmp_path,
        "dev-notes/feature/2026.11.08-add-dsh-state-reader",
        "feature/add-dsh-state-reader",
    )
    ok = worktree_merge_check.resolve_iteration(tmp_path, "feature/add-dsh-state-reader")
    assert ok["status"] == "ok"
    assert Path(ok["dir"]).name == "2026.11.08-add-dsh-state-reader"

    bare = worktree_merge_check.resolve_iteration(tmp_path, "add-dsh-state-reader")
    assert bare["status"] == "missing"
    assert bare["dir"] is None
    assert "feature/" in bare["reason"]


def test_resolve_iteration_missing_without_candidate(tmp_path):
    """无任何后缀匹配的迭代目录 -> missing。"""
    _iter_readme(tmp_path, "dev-notes/feature/2026.11.08-other", "feature/other")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/nope")
    assert r["status"] == "missing"
    assert r["dir"] is None


def test_resolve_iteration_slash_branch_not_confused(tmp_path):
    """`feature/a/b` 与 `feature/a-b` 派生同名：靠页脚全 ref 消歧，不混。"""
    _iter_readme(tmp_path, "dev-notes/feature/2026.11.08-a-b", "feature/a/b")
    ok = worktree_merge_check.resolve_iteration(tmp_path, "feature/a/b")
    assert ok["status"] == "ok"
    other = worktree_merge_check.resolve_iteration(tmp_path, "feature/a-b")
    assert other["status"] == "mismatch"
    assert "不符" in other["reason"]


def test_resolve_iteration_ambiguous_across_batches(tmp_path):
    """跨受理日批次同名目录且页脚均声明同一分支 -> ambiguous（不猜）。"""
    _iter_readme(tmp_path, "dev-notes/feature/2026.11.08-feature-x", "feature/feature-x")
    _iter_readme(tmp_path, "dev-notes/feature/2026.11.09-feature-x", "feature/feature-x", batch="2026.11.09")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/feature-x")
    assert r["status"] == "ambiguous"
    assert r["dir"] is None


def test_resolve_iteration_footer_missing_is_mismatch(tmp_path):
    """唯一候选但页脚缺 `**分支**` -> mismatch（身份不可确认即不采信）。"""
    _write(tmp_path, "dev-notes/feature/2026.11.08-feature-x/README.md", "# 迭代\n\n无页脚。\n")
    r = worktree_merge_check.resolve_iteration(tmp_path, "feature/feature-x")
    assert r["status"] == "mismatch"
    assert "页脚" in r["reason"]


def test_iter_footer_rejects_month_batch(tmp_path):
    """批次粒度已细化到日（adjust-iteration-batch-granularity）：月粒度批次页脚不再被采信。"""
    d = tmp_path / "dev-notes" / "feature" / "2026.11.08-feature-x"
    d.mkdir(parents=True)
    (d / "README.md").write_text(
        "# 迭代\n\n**分支**：feature/feature-x\n**批次**：2026.11\n", encoding="utf-8"
    )
    branch, batch = worktree_merge_check.read_iter_footer(d)
    assert branch == "feature/feature-x"
    assert batch is None   # 月粒度 `2026.11` 不匹配日粒度批次正则（缺省即 None）


def test_judge_resolution_failure_blocks_fail_closed(tmp_path):
    """分支解析失败不再直接阻断：记提示，结构违规由迭代绑定与三件套判定承担。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    r = worktree_merge_check.judge(tmp_path, branch="feature/feature-x",
                                   expected_fingerprint=FP)
    assert r["iteration_status"] == "missing"
    assert any("迭代未按分支解析" in x for x in r["notes"])
    assert r["allowed"] is False  # 非 git 目录无迭代声明 -> 三件套 missing


# ---- 任务 3.4：--change 可选（缺省时任务完整性置空且不影响 allowed）----

def test_judge_without_change_dir_has_null_task_completeness(tmp_path):
    """不带 --change：任务完整性置空，其余判定与带 --change 一致。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "not_needed", "仅改文档"),
                                 ("systest", "not_needed", "无环境行为改动"),
                                 ("e2e", "not_needed", "无用户场景改动")))
    _triad(tmp_path)  # test-plan 已存在不覆盖；补 requirements / design
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [x] 1.1 完成\n", encoding="utf-8")

    without = worktree_merge_check.judge(tmp_path, iteration=ITER, expected_fingerprint=FP)
    with_ch = worktree_merge_check.judge(tmp_path, iteration=ITER, change_dir=change_dir,
                                         expected_fingerprint=FP)
    assert without["allowed"] is True
    assert without["task_completeness"] is None
    assert with_ch["allowed"] is True
    assert with_ch["task_completeness"] == {"total": 1, "done": 1, "incomplete": 0}
    for key in ("per_layer", "per_check", "docs_triad", "evidence_source", "plan_source"):
        assert without[key] == with_ch[key]


def test_judge_with_change_dir_only_adds_report(tmp_path):
    change_dir = tmp_path / "openspec" / "changes" / "c1"
    change_dir.mkdir(parents=True)
    (change_dir / "tasks.md").write_text("- [ ] 1.1 未完成\n", encoding="utf-8")
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "not_needed", "仅改文档"),
                                 ("systest", "not_needed", "无环境行为改动"),
                                 ("e2e", "not_needed", "无用户场景改动")))
    _triad(tmp_path)  # 补齐三件套（test-plan 已存在不覆盖）
    r = worktree_merge_check.judge(tmp_path, iteration=ITER, change_dir=change_dir,
                                   expected_fingerprint=FP)
    assert r["task_completeness"]["incomplete"] == 1
    assert r["allowed"] is True  # 任务未完成只报数，不阻断


# ---- 证据寻址面：迭代内单路径 + 标签 + 路径段排除（回落收容已退役）----

def test_evidence_hit_in_iteration_dir(tmp_path):
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a")  # 迭代内
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["evidence_source"] == {"unit/svc-a": ITER}


def test_evidence_in_root_fallback_dir_not_addressed(tmp_path):
    """回落收容退役（retire-fallback-evidence-face）：根 test-reports 证据不再进门禁寻址面——
    寻址面收窄为迭代内单路径；无主证据不再进门禁扫描面（F-04 退役语义）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), *_ALL_SKIPPED))
    _evidence(tmp_path, "unit", app="svc-a", feature="contract-sandbox")  # 根布局（收容批次）
    r = _judge(tmp_path)
    assert r["allowed"] is False
    assert "contract-sandbox" not in (r.get("evidence_source") or {})


def test_feature_label_both_directions():
    """`test-reports` 后段是 latest -> 取前一段；根布局（回落收容）已退役 -> 返回 None。"""
    it = worktree_merge_check._feature_label(
        Path("dev-notes/feature/2026.11.08-feature-x/test-reports/latest/unit/svc-a/summary.json"))
    root = worktree_merge_check._feature_label(
        Path("dev-notes/test-reports/contract-sandbox/latest/unit/svc-a/summary.json"))
    assert it == "2026.11.08-feature-x"
    assert root is None


# ---------------- 纯文档迭代豁免（AGENTS-docs.md §1.8「纯文档迭代豁免」） ----------------

_PURE_DOC_README = (
    "# 迭代：pure-doc\n\n"
    "## 迭代目标\n\n只改文档。\n\n"
    "**分支**：feature/pure-doc\n"
    "**批次**：2026.11.08\n"
    "**形态**：纯文档\n"
)


def _git_repo(tmp_path):
    """tmp_path 就地建 git 仓库（master 分支、最小基线提交），返回 git 闭包。"""
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
        )
    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/master")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    git("config", "core.autocrlf", "false")
    _write(tmp_path, "deploy/project.yaml", _units(("svc-a", ["unit"])))
    _write(tmp_path, "docs/note.md", "# 文档\n")
    git("add", "-A")
    git("commit", "-q", "-m", "init")
    return git


def _pure_doc_commit(git, tmp_path, readme=_PURE_DOC_README, extra=None):
    """切 feature/pure-doc 分支并提交一轮纯文档改动（README 页脚含形态声明）。"""
    git("checkout", "-q", "-b", "feature/pure-doc")
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    _write(tmp_path, "dev-notes/feature/2026.11.08-pure-doc/README.md", readme)
    for rel, content in (extra or {}).items():
        _write(tmp_path, rel, content)
    git("add", "-A")
    git("commit", "-q", "-m", "docs-only")


def test_parse_form_declaration_values():
    """形态声明解析：全角 / 半角冒号均认；未声明返回 None。"""
    layout = worktree_merge_check.layout
    assert layout.parse_form_declaration("**形态**：纯文档") == "纯文档"
    assert layout.parse_form_declaration("**形态**: 纯文档") == "纯文档"
    assert layout.parse_form_declaration("# 迭代\n\n无声明。\n") is None
    assert layout.parse_form_declaration("") is None


def test_pure_doc_declared_whitelisted_exempt(tmp_path):
    """声明纯文档且本轮 diff ⊆ 白名单 -> docs_triad 全 exempt、per_layer not_applicable、放行。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path)
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is True
    assert r["pure_doc"] == {"declared": "纯文档", "review": "passed", "violations": []}
    assert r["docs_triad"] == {"requirements": "exempt", "design": "exempt",
                               "test-plan": "exempt", "cross_refs": "exempt"}
    assert r["per_layer"] == {"unit": "not_applicable", "systest": "not_applicable",
                              "e2e": "not_applicable"}
    assert r["plan_source"] is None
    assert any("纯文档豁免成立" in n for n in r["notes"])


def test_pure_doc_declared_out_of_whitelist_blocks(tmp_path):
    """声明纯文档但已提交改动触及白名单外路径 -> 阻断并列出违例路径；豁免撤销从严。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path,
                     extra={"skills/_shared/rogue.py": "x = 1\n"})
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is False
    assert r["pure_doc"]["review"] == "failed"
    assert "skills/_shared/rogue.py" in r["pure_doc"]["violations"]
    assert any("纯文档豁免复核未通过" in x and "skills/_shared/rogue.py" in x
               for x in r["reasons"])
    # 豁免撤销：三件套照旧从严（missing 阻断）
    assert r["docs_triad"]["requirements"] == "missing"


def test_pure_doc_uncommitted_outside_whitelist_blocks(tmp_path):
    """已提交部分纯文档、工作区尚有白名单外未提交文件 -> 复核未通过（未提交也在本轮 diff 内）。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path)
    _write(tmp_path, "skills/_shared/late.py", "y = 2\n")  # 未提交、未跟踪
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is False
    assert r["pure_doc"]["review"] == "failed"
    assert "skills/_shared/late.py" in r["pure_doc"]["violations"]


def test_pure_doc_undeclared_stays_strict(tmp_path):
    """diff ⊆ 白名单但未声明形态 -> 从严：不自动豁免，三件套与测试计划照旧阻断。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path, readme=_PURE_DOC_README.replace("**形态**：纯文档\n", ""))
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is False
    assert r["pure_doc"] == {"declared": None, "review": "not_declared", "violations": []}
    assert r["docs_triad"]["requirements"] == "missing"
    assert any("测试计划缺失" in x for x in r["reasons"])


def test_pure_doc_unknown_form_value_strict(tmp_path):
    """声明取值非「纯文档」-> 不构成豁免：报未知取值并从严阻断。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path, readme=_PURE_DOC_README.replace("纯文档", "混合"))
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is False
    assert r["pure_doc"]["review"] == "unknown_value"
    assert any("形态声明取值未知" in x for x in r["reasons"])
    assert r["docs_triad"]["requirements"] == "missing"


def test_pure_doc_review_unverifiable_blocks(tmp_path):
    """base 分支不存在（无法复核）-> fail-closed 阻断，不静默放行。"""
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path)
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant",
                                   review_base="nonexistent/base")
    assert r["allowed"] is False
    assert r["pure_doc"]["review"] == "failed"
    assert any("无法复核纯文档声明" in x for x in r["reasons"])


# ---------------- 分支绑定基数（norms/flow/AGENTS-workbench.md §六「幂等键与绑定判定」机械面） ----------------

_YAML = "schema: spec-driven\ncreated: 2026-11-08\n"


def _feature_change_commit(git, tmp_path, name="feature-x"):
    """切 feature/<name> 分支，提交该 change 目录与三件套（齐备形态，使判定聚焦绑定块）。"""
    _write(tmp_path, f"openspec/changes/{name}/.openspec.yaml", _YAML)
    git("checkout", "-q", "-b", f"feature/{name}")
    _triad(tmp_path)
    git("add", "-A")
    git("commit", "-q", "-m", f"change {name}")


def _declare_changes(tmp_path, changes, feature="feature-x", sep=", "):
    """给迭代 README 追加 change 清单声明（A1 声明制；旧页脚分支行读入忽略）。

    `sep` 供分隔符口径用例注入（合法闭集 `,` / `，` / `、`；非法 `/`、`|` 应被拒）。
    """
    readme = tmp_path / "dev-notes" / "feature" / f"2026.11.08-{feature}" / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = text.rstrip() + "\n**change 清单**：" + sep.join(changes) + "\n"
    readme.write_text(text, encoding="utf-8")


def test_iteration_binding_one_change_passes(tmp_path):
    """携带 1 个 change，迭代清单声明它 -> ok。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare_changes(tmp_path, ["feature-x"]);
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    assert r["allowed"] is True
    b = r["iteration_binding"]
    assert b["status"] == "ok"
    assert b["carried"] == ["feature-x"]


def test_iteration_binding_declared_stacked_passes(tmp_path):
    """一条分支实现多个 change（全部被同一迭代清单声明）-> 不再违规。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _write(tmp_path, "openspec/changes/other-change/.openspec.yaml", _YAML)
    _declare_changes(tmp_path, ["feature-x", "other-change"]);
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    b = r["iteration_binding"]
    assert b["status"] == "ok"
    assert b["carried"] == ["feature-x", "other-change"]
    assert not any("孤儿 change" in x for x in r["reasons"])


def test_iteration_binding_invalid_separator_blocks(tmp_path):
    """页脚清单含非法分隔符（`/`）-> 声明面畸形：fail-closed 且 reason 可读（F-150）。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _write(tmp_path, "openspec/changes/other-change/.openspec.yaml", _YAML)
    _declare_changes(tmp_path, ["feature-x", "other-change"], sep="/")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    b = r["iteration_binding"]
    assert b["status"] == "violated"
    assert any("非法分隔符" in x for x in r["reasons"])


def test_iteration_binding_scoped_to_current_iteration(tmp_path):
    """历史迭代被触碰不影响当前迭代判定（change scope-iteration-gates D1）。

    场景：本迭代 + 另一历史迭代（其 README 声明一条未携带的历史 change，
    且其 lifecycle.json 被本轮修改）——旧行为会把历史迭代拉入判定面 → 假「声明了没做」；
    收窄后判定面 = 当前迭代，binding 保持 ok。
    """
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare_changes(tmp_path, ["feature-x"])
    _write(
        tmp_path,
        "dev-notes/feature/2026.11.08-old/README.md",
        "# 迭代：old\n\n**批次**：2026.11.08\n**change 清单**：legacy-change\n",
    )
    _write(tmp_path, "dev-notes/feature/2026.11.08-old/lifecycle.json", "{}\n")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    b = r["iteration_binding"]
    assert b["iterations"] == [ITER]
    assert b["status"] == "ok"
    assert b["undeclared"] == []


def test_iteration_binding_orphan_change_blocks(tmp_path):
    """清单声明的 change 之外还有携带项 -> 孤儿 change，fail-closed。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _write(tmp_path, "openspec/changes/other-change/.openspec.yaml", _YAML)
    _declare_changes(tmp_path, ["feature-x"]);
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    assert r["allowed"] is False
    assert r["iteration_binding"]["status"] == "violated"
    assert r["iteration_binding"]["orphans"] == ["other-change"]
    assert any("孤儿 change" in x for x in r["reasons"])


def test_iteration_binding_zero_and_pure_doc_form_ok(tmp_path):
    """基数 0（非 git 目录）与纯文档迭代形态均不触发结构违规。"""
    b = worktree_merge_check.iteration_binding(tmp_path)
    assert b["status"] == "ok"
    assert b["carried"] == []
    git = _git_repo(tmp_path)
    _pure_doc_commit(git, tmp_path)
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["allowed"] is True
    assert r["iteration_binding"]["carried"] == []


def test_iteration_binding_merge_master_no_master_side_pollution(tmp_path):
    """分支合入 master 后，master 侧新 change 不进三点 diff（携带集恒等分支自身）。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    git("checkout", "-q", "master")
    _write(tmp_path, "openspec/changes/master-side/.openspec.yaml", _YAML)
    git("add", "-A")
    git("commit", "-q", "-m", "master-side change")
    git("checkout", "-q", "feature/feature-x")
    git("merge", "-q", "--no-edit", "master")
    b = worktree_merge_check.iteration_binding(tmp_path)
    assert b["carried"] == ["feature-x"]
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    assert r["allowed"] is True


# ---------------------------------------------------------------------------
# reverify 指引块（change add-g3-reverify-guidance，design D1-D7）：
# 阻断时输出重验事实基座（指纹 / 义务面 / 机器指针 / 主干落后数），放行时为 null；
# 不参与判定、不是豁免通道——allowed / reasons 仍是唯一阻断权威。
# ---------------------------------------------------------------------------

def _machine_active(tmp_path, value="m-101\n"):
    """写装配面机器指针声明（D4：声明面根由 aindops.yaml（旧名兼容）判定，指针为 `<宿主目录>/machines/active`）。"""
    _write(tmp_path, ".opencode/aindops.yaml", "env: auto\n")
    _write(tmp_path, ".opencode/machines/active", value)


def test_reverify_populated_when_blocked(tmp_path):
    """阻断场景：reverify 四字段齐备且与判定输入同源。

    unit needed 且证据缺失 -> missing 阻断；此时 reverify [必须] 给出：
    expected_fingerprint 与判定默认路径同源（code_fingerprint 现算）、
    needed_layers 只含激活层（systest / e2e 显式 not_needed 不进块）、
    machine_pointer 读装配面声明、master_ahead_commits 为数值（master 前进 1 提交 -> 1）。
    """
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    git("checkout", "-q", "master")
    _write(tmp_path, "docs/note.md", "# 文档\n\nmaster 前进。\n")
    git("add", "-A")
    git("commit", "-q", "-m", "master forward")
    git("checkout", "-q", "feature/feature-x")
    _machine_active(tmp_path)
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    rv = r["reverify"]
    assert rv["expected_fingerprint"] == worktree_merge_check.code_fingerprint(tmp_path)
    assert rv["needed_layers"] == {"unit": ["svc-a"]}
    assert rv["machine_pointer"] == "m-101"
    assert rv["master_ahead_commits"] == 1


def test_reverify_none_when_allowed(tmp_path):
    """放行场景：reverify 为 null（pass 场景的重验指引是噪音且暗示误导，D2）。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _machine_active(tmp_path)
    _declare(tmp_path, ("svc-a", ["unit", "systest"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"), ("systest", "needed"),
                                 ("e2e", "needed")))
    fp = worktree_merge_check.code_fingerprint(tmp_path)
    _evidence(tmp_path, "unit", app="svc-a", fp=fp)
    _evidence(tmp_path, "systest", app="svc-a", fp=fp)
    _evidence(tmp_path, "e2e", fp=fp)
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is True
    assert r["reverify"] is None


def test_reverify_early_exit_populated(tmp_path):
    """迭代解析失败（早退）路径同样填充 reverify（allowed=false 唯一权威，D2）。

    无表态信息（迭代未解析到，计划读不到）-> 全层视同 needed（fail-closed 同向投影，
    D3）；义务单位按声明面推导（_git_repo 声明 svc-a 仅负 unit）。
    """
    git = _git_repo(tmp_path)
    _machine_active(tmp_path)
    r = worktree_merge_check.judge(tmp_path, branch="feature/feature-x")
    assert r["allowed"] is False
    rv = r["reverify"]
    assert rv is not None
    assert rv["expected_fingerprint"] == worktree_merge_check.code_fingerprint(tmp_path)
    assert rv["needed_layers"] == {"unit": ["svc-a"], "systest": [], "e2e": None}
    assert rv["machine_pointer"] == "m-101"
    assert isinstance(rv["master_ahead_commits"], int)


def test_reverify_machine_pointer_missing_degrades_to_null(tmp_path):
    """无装配面文件（缺失）：machine_pointer is None + notes 降级提示，判定面零影响。

    对照同场景写入合法指针：allowed 判定不变（指引字段 fail-open，不新增阻断，D4）。
    """
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    assert r["reverify"]["machine_pointer"] is None
    assert any("机器指针" in n for n in r["notes"])
    _machine_active(tmp_path)
    r2 = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r2["allowed"] == r["allowed"]
    assert r2["reverify"]["machine_pointer"] == "m-101"
    assert not any("机器指针" in n for n in r2["notes"])


def test_reverify_machine_pointer_malformed_degrades_to_null(tmp_path):
    """装配面畸形（空文件 / 多行）：machine_pointer is None + notes，判定面零影响。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    for value in ("", "m-101\nm-102\n"):
        _machine_active(tmp_path, value)
        r = worktree_merge_check.judge(tmp_path, iteration=ITER)
        assert r["allowed"] is False
        assert r["reverify"]["machine_pointer"] is None
        assert any("机器指针" in n for n in r["notes"])


# ---------------------------------------------------------------------------
# 机器指针文件格式（change align-machine-active-format，design D1-D3）：
# `#` 开头行整行忽略（注释，指针含义自述）；其余唯一非空行即机器名；
# 空 / 全注释 / 多非空行 = 畸形（fail-open note，不参与判定）。
# ---------------------------------------------------------------------------

def test_machine_pointer_with_comment_lines_resolves_value(tmp_path):
    """带注释行的指针文件：注释整行忽略，唯一非空行即机器名（myagent 现网形态）。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _machine_active(tmp_path, "# 当前目标机（机器层指针）\n# 内容为机器名；消费方据此选目标机。\n# 见 norms/flow/AGENTS-deploy.md 声明面。\n115\n")
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    assert r["reverify"]["machine_pointer"] == "115"
    assert not any("机器指针" in n for n in r["notes"])


def test_machine_pointer_single_line_unchanged(tmp_path):
    """单行无注释（aindops 现状）：解析行为不变（回归锚）。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _machine_active(tmp_path, "101")
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    assert r["reverify"]["machine_pointer"] == "101"
    assert not any("机器指针" in n for n in r["notes"])


def test_machine_pointer_malformed_including_all_comments(tmp_path):
    """畸形三态（空 / 全注释 / 多非空行）：None + 畸形 note 且含格式修复指引。"""
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    # " "（仅空白）落盘后 strip 为空 = 空文件畸形（_write 对空串不落盘，缺失形态
    # 已由 test_reverify_machine_pointer_missing_degrades_to_null 覆盖）。
    for value in (" ", "# 只有注释行\n# 没有机器名\n", "m-101\nm-102\n"):
        _machine_active(tmp_path, value)
        r = worktree_merge_check.judge(tmp_path, iteration=ITER)
        assert r["allowed"] is False
        assert r["reverify"]["machine_pointer"] is None
        notes = [n for n in r["notes"] if "机器指针" in n and "畸形" in n]
        assert notes, f"缺畸形提示：{value!r} -> {r['notes']}"
        assert any("唯一非空行" in n for n in notes), f"缺格式修复指引：{notes}"


def _orphan_repo(tmp_path):
    """tmp_path 建只有 feature 分支的 git 仓库（无 master ref），返回 git 闭包。"""
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
        )
    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/feature/orphan")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    git("config", "core.autocrlf", "false")
    _write(tmp_path, "docs/note.md", "# 文档\n")
    git("add", "-A")
    git("commit", "-q", "-m", "init")
    return git


def test_reverify_master_ahead_null_without_master_ref(tmp_path):
    """无 master ref（仓库只有 feature 分支）：master_ahead_commits is None（D5 fail-open）。

    其他指引字段照常填充（机器指针 / 义务面 / 指纹）——单字段降级不拖垮整块。
    """
    git = _orphan_repo(tmp_path)
    _machine_active(tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    rv = r["reverify"]
    assert rv["master_ahead_commits"] is None
    assert rv["machine_pointer"] == "m-101"
    assert rv["needed_layers"] == {"unit": ["svc-a"], "systest": [], "e2e": None}
    assert rv["expected_fingerprint"] == worktree_merge_check.code_fingerprint(tmp_path)


def test_reverify_master_ahead_null_on_non_git_dir(tmp_path):
    """非 git 目录：_git_ok 失败 -> master_ahead_commits is None（expected_fingerprint 亦 None）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    rv = r["reverify"]
    assert rv["master_ahead_commits"] is None
    assert rv["expected_fingerprint"] is None
    assert rv["needed_layers"] == {"unit": ["svc-a"], "systest": [], "e2e": None}


def test_reverify_pure_doc_exempt_projects_empty_needed_layers(tmp_path):
    """纯文档豁免成立 + 其他拦点（静态检查无证据）-> needed_layers 全空但仍非 null。

    豁免撤销测试义务（per_layer 全 not_applicable），指引面如实投影「无测试义务」
    （D3：与判定路径同构）；allowed=False 由静态检查独立触发（豁免不豁免静态检查），
    重验指向非测试拦点，修复动作唯一权威仍是 reasons。
    """
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], check=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
        )
    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/master")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "test")
    git("config", "core.autocrlf", "false")
    _write(tmp_path, "deploy/project.yaml",
           _units(("svc-a", ["unit"]))
           + "\nstatic_checks:\n  - name: lint\n    cmd: echo lint\n    unit: svc-a\n")
    _write(tmp_path, "docs/note.md", "# 文档\n")
    git("add", "-A")
    git("commit", "-q", "-m", "init")
    git("checkout", "-q", "-b", "feature/pure-doc")
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    _write(tmp_path, "dev-notes/feature/2026.11.08-pure-doc/README.md",
           "# 迭代：pure-doc\n\n## 迭代目标\n\n只改文档。\n\n"
           "**分支**：feature/pure-doc\n**批次**：2026.11.08\n**形态**：纯文档\n")
    git("add", "-A")
    git("commit", "-q", "-m", "docs-only")
    r = worktree_merge_check.judge(tmp_path)
    assert r["allowed"] is False
    assert r["pure_doc"]["review"] == "passed"  # 豁免成立
    assert r["per_layer"] == {"unit": "not_applicable", "systest": "not_applicable",
                              "e2e": "not_applicable"}
    assert r["reverify"]["needed_layers"] == {}  # 全空：无测试义务（非 null，仍有拦点）


def test_reverify_malformed_stance_projects_all_layers_needed(tmp_path):
    """表态段畸形（fail-closed 全层阻断）-> 指引面全层视同 needed（D3 与 fail-closed 同向）。

    判定面 per_layer 全 fail 与指引面全层键同构：义务单位按声明面推导
    （svc-a 仅负 unit -> systest 空清单、e2e 恒一份 null）。
    """
    git = _git_repo(tmp_path)
    _feature_change_commit(git, tmp_path)
    _declare(tmp_path, ("svc-a", ["unit"]))
    bad_plan = _plan(("unit", "needed")).replace("    stance: needed", "    stance: bogus")
    _write(tmp_path, PLAN, bad_plan)
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    assert r["per_layer"] == {"unit": "fail", "systest": "fail", "e2e": "fail"}
    assert any("stance 取值非法" in x for x in r["reasons"])
    assert r["reverify"]["needed_layers"] == {"unit": ["svc-a"], "systest": [], "e2e": None}


def test_reverify_missing_declaration_projects_degraded_unit(tmp_path):
    """声明面缺失（无 deploy/project.yaml）-> 退化单位投影（D3：与判定循环同构）。

    未表态层视同 needed（沉默从严）：unit / systest 均退化单位对账，证据缺失 ->
    per_layer missing 与 needed_layers 的 [_project] 同构。
    """
    _triad(tmp_path)
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    r = worktree_merge_check.judge(tmp_path, iteration=ITER)
    assert r["allowed"] is False
    assert r["per_layer"]["unit"] == "missing"
    assert r["reverify"]["needed_layers"] == {
        "unit": [worktree_merge_check.DEGRADED_UNIT],
        "systest": [worktree_merge_check.DEGRADED_UNIT],
        "e2e": None,
    }


# ---------------------------------------------------------------------------
# 机器取值声明面化信号 machine_pinning（change add-machine-pinning-guard，
# design D2/D3）：机械只出原始信号（条目 + dated 标注），「将来时指令 vs 过去时
# 事实」的合规判定交 aind-feature-assess（gate-rubric）；白名单豁免指针主题 change
# （名含 machine/rebind/repoint）；fail-open：独立字段，不进 reasons / notes、
# 不改 allowed。判据权威：./norms/flow/AGENTS-deploy.md §九 三态口径。
# ---------------------------------------------------------------------------

def _pin_change(tmp_path, git, name="close-qualify-gaps", tasks_text=None):
    """建含 change 工件的 feature 分支（迭代清单声明之，聚焦 machine_pinning）。"""
    _write(tmp_path, f"openspec/changes/{name}/proposal.md", "# Proposal\n\n无机器。\n")
    _write(tmp_path, f"openspec/changes/{name}/tasks.md",
           tasks_text or "- [ ] 1 普通任务，不含机器式数字\n")
    git("checkout", "-q", "-b", f"feature/{name}")
    _triad(tmp_path)
    _declare_changes(tmp_path, [name])
    git("add", "-A")
    git("commit", "-q", "-m", f"change {name}")


def test_machine_pinning_reports_pinned_lines(tmp_path):
    """① 机器式数字 + 机器关键词同行 -> 条目；④ 纯机制表述不报。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git, tasks_text=(
        "- [ ] 1.1 目标机 = 101\n"
        "- [ ] 1.2 目标机取声明面 active\n"
        "- [ ] 1.3 部署机看 host 表（150 个任务）\n"
    ))
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    mp = r["machine_pinning"]
    assert [(i["file"].replace("\\", "/").rsplit("/", 1)[-1], i["line"])
            for i in mp["items"]] == [("tasks.md", 1), ("tasks.md", 3)]
    assert all(i["change"] == "close-qualify-gaps" for i in mp["items"])
    assert all(i["dated"] is False for i in mp["items"])


def test_machine_pinning_dated_flag(tmp_path):
    """② 行内日期锚 -> dated=True（历史事实形态，语义层从宽）。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git, tasks_text=(
        "- [x] 2.1 在目标机上探内容源可达性（本轮记录：101 @ 2026-11-13）\n"
    ))
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    items = r["machine_pinning"]["items"]
    assert len(items) == 1
    assert items[0]["dated"] is True


def test_machine_pinning_whitelists_pointer_theme(tmp_path):
    """③ 指针主题 change（名含 machine / rebind / repoint）豁免——机器名即其主题。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git, name="rebind-machine-115",
                tasks_text="- [ ] 1.1 目标机指针翻至 115\n")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    mp = r["machine_pinning"]
    assert mp["items"] == []
    assert mp["exempted_changes"] == ["rebind-machine-115"]


def test_machine_pinning_fail_open(tmp_path):
    """⑤ 无命中：items 空；字段不写 reasons / notes（fail-open 通道隔离）。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git)
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    assert r["machine_pinning"]["items"] == []
    assert not any("机器取值" in x or "machine_pinning" in x
                   for x in r["reasons"] + r["notes"])

# ---------------------------------------------------------------------------
# 历史层过滤（change exempt-legacy-iterations-from-triad-gate；判据 AGENTS-docs.md §1.8）
# ---------------------------------------------------------------------------

def test_split_legacy_iterations_three_forms():
    kept, excluded = worktree_merge_check.split_legacy_iterations([
        '2026-10-24-upgrade-buildkit-aind-realign-gc-policy',   # 考古（横线月日）
        '2026-11-07-recast-worktree-audit-report-for-human-reading',
        '2026.11.20-ledger-systemization',                     # 活跃（点分月日）
        '2026.11.08-restore-executor-quota-aind-dash-idle-semantics',
    ])
    assert kept == [
        '2026.11.08-restore-executor-quota-aind-dash-idle-semantics',
        '2026.11.20-ledger-systemization',
    ]
    assert excluded == [
        {'dir': '2026-10-24-upgrade-buildkit-aind-realign-gc-policy', 'reason': 'legacy-archaeology'},
        {'dir': '2026-11-07-recast-worktree-audit-report-for-human-reading', 'reason': 'legacy-archaeology'},
    ]


def test_split_legacy_iterations_empty_and_order():
    kept, excluded = worktree_merge_check.split_legacy_iterations(set())
    assert kept == [] and excluded == []
    kept, excluded = worktree_merge_check.split_legacy_iterations(
        {'2026-01-02-a', '2026.01.02-b'}
    )
    assert kept == ['2026.01.02-b'] and len(excluded) == 1


# ---- 指纹口径三态（make-fingerprint-scheme-comparable 设计 D1/D2）---------------------


def test_fingerprint_scheme_stable_and_sensitive():
    """口径哈希：同输入稳定且 12 位；改排除面必然变。"""
    first = worktree_merge_check.fingerprint_scheme()
    second = worktree_merge_check.fingerprint_scheme()
    assert first == second and len(first) == 12
    narrowed = worktree_merge_check.fingerprint_scheme(excludes=("test-reports",))
    assert narrowed != first


def test_evidence_without_scheme_marked_missing(tmp_path):
    """旧证据无 `fingerprint_scheme` -> 记 missing（不得按指纹一致就通过）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a", scheme=None)  # 旧证据：无口径字段
    r = _judge(tmp_path, scheme=worktree_merge_check.fingerprint_scheme())
    assert r["allowed"] is False
    assert "未记录口径" in " ".join(r["reasons"])


def test_incomparable_scheme_reported(tmp_path):
    """证据口径 ≠ 现算口径 -> 不可比（第三态），报错含双方口径与指纹前缀。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a", scheme="deadbeef0000")
    r = _judge(tmp_path, scheme=worktree_merge_check.fingerprint_scheme())
    assert r["allowed"] is False
    joined = " ".join(r["reasons"])
    assert "不可比" in joined
    assert "deadbeef0000" in joined


def test_comparable_scheme_same_fp_pass(tmp_path):
    """口径一致且指纹一致 -> 通过（三态不改变 pass 语义）。"""
    scheme = worktree_merge_check.fingerprint_scheme()
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a", scheme=scheme)
    r = _judge(tmp_path, scheme=scheme)
    assert r["allowed"] is True


# ---- 判定器身份（make-fingerprint-scheme-comparable 设计 D4）------------------------


def test_engine_self_check_detects_dirty_detector(tmp_path):
    """判定器工作区内容 ≠ HEAD blob -> 自校验失败并给出复核理由。"""
    git = _git_repo(tmp_path)
    rel = "skills/_shared/worktree_merge_check.py"
    _write(tmp_path, rel, "# 基线\nVALUE = 1\n")
    git("add", "-A")
    git("commit", "-q", "-m", "engine")
    engine = tmp_path / rel
    ok, reason = worktree_merge_check.engine_self_check(dirpath=tmp_path, engine_path=engine)
    assert ok is True and reason is None
    _write(tmp_path, rel, "# 未提交改动\nVALUE = 2\n")
    ok2, reason2 = worktree_merge_check.engine_self_check(dirpath=tmp_path, engine_path=engine)
    assert ok2 is False and "判定器与 HEAD 不一致" in reason2


def test_engine_self_check_fail_open_on_non_git(tmp_path):
    """非 git 目录（tmp 测试面）fail-open：不阻断判定。"""
    rel = "skills/_shared/worktree_merge_check.py"
    _write(tmp_path, rel, "# 任意内容\n")
    ok, reason = worktree_merge_check.engine_self_check(engine_path=tmp_path / rel)
    assert ok is True and reason is None


# ---- bootstrap 触发面（make-fingerprint-scheme-comparable 设计 D3）--------------------


def test_bootstrap_state_detects_gate_rule_file(tmp_path):
    """改动门禁规则文件 -> required=True 且列出触碰文件。"""
    _git_repo(tmp_path)
    rel = "skills/_shared/worktree_merge_check.py"
    _write(tmp_path, rel, "# 未提交改判定器\n")
    st = worktree_merge_check.bootstrap_state(tmp_path)
    assert st["required"] is True
    assert rel in st["touched"]


def test_bootstrap_state_ignores_unrelated_files(tmp_path):
    """改非规则文件 -> required=False（不误触发）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    st = worktree_merge_check.bootstrap_state(tmp_path)
    assert st["required"] is False and st["touched"] == []


# ---- 形态读取 ref 化（make-fingerprint-scheme-comparable 设计 D5）---------------------


def test_read_iter_form_at_matches_worktree_for_committed_ref(tmp_path):
    """提交后 ref=master 读到的是提交版本；未提交改动只影响工作树口径（design D5）。"""
    git = _git_repo(tmp_path)
    it = "2026.11.08-pure-doc"
    rel = f"dev-notes/feature/{it}/README.md"
    _write(tmp_path, rel, _PURE_DOC_README)
    git("add", "-A")
    git("commit", "-q", "-m", "iter")
    assert worktree_merge_check.read_iter_form(tmp_path, it) == "纯文档"
    assert worktree_merge_check.read_iter_form_at(tmp_path, it, "master") == "纯文档"
    _write(tmp_path, rel, "# 迭代：pure-doc\n\n**形态**：纯代码\n")
    assert worktree_merge_check.read_iter_form(tmp_path, it) == "纯代码"
    assert worktree_merge_check.read_iter_form_at(tmp_path, it, "master") == "纯文档"


# ---- 完整性窗口类（make-fingerprint-scheme-comparable 设计 D6）------------------------


def _change_dir(tmp_path, tasks_text):
    d = tmp_path / "openspec" / "changes" / "c1"
    d.mkdir(parents=True, exist_ok=True)
    (d / "tasks.md").write_text(tasks_text, encoding="utf-8")
    return d


def test_completeness_windowed_when_all_pending_are_window(tmp_path):
    """未完成项全为 window 标注 -> windowed（放行）。"""
    d = _change_dir(tmp_path,
                    "# Tasks\n\n## 1\n\n- [x] 1.1 已实现\n"
                    "- [ ] 1.2 部署验证 <!-- window -->\n")
    v = worktree_merge_check.completeness_verdict(d)
    assert v["verdict"] == "windowed"
    assert len(v["window"]) == 1


def test_completeness_cross_domain_by_keyword(tmp_path):
    """无标注但正文命中目标机关键词 -> cross-domain（不阻断 + 交接留痕）。"""
    d = _change_dir(tmp_path,
                    "# Tasks\n\n## 1\n\n- [x] 1.1 已实现\n"
                    "- [ ] 1.2 在 101 目标机取证\n")
    v = worktree_merge_check.completeness_verdict(d)
    assert v["verdict"] == "cross-domain"
    assert len(v["cross_domain"]) == 1


def test_completeness_incomplete_preserved(tmp_path):
    """普通未完成项 -> incomplete（既有语义不变）。"""
    d = _change_dir(tmp_path,
                    "# Tasks\n\n## 1\n\n- [x] 1.1 已实现\n"
                    "- [ ] 1.2 普通未完成任务\n")
    v = worktree_merge_check.completeness_verdict(d)
    assert v["verdict"] == "incomplete"

# ---------- C 实例表门禁（F-161 / change create-lifecycle-json-at-qualify） ----------


def test_lifecycle_instance_present_passes(tmp_path):
    """本轮实例存在且结构合法 -> lifecycle_instance=ok，不阻断。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert r["lifecycle_instance"]["status"] == "ok"
    assert r["lifecycle_instance"]["iterations"][ITER] == "ok"


def test_lifecycle_instance_missing_blocks(tmp_path):
    """本轮缺 lifecycle.json -> violated + 阻断，reason 指 F-161 修复路径。"""
    _triad(tmp_path)
    (tmp_path / f"dev-notes/feature/{ITER}/lifecycle.json").unlink()
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["lifecycle_instance"]["status"] == "violated"
    assert r["lifecycle_instance"]["iterations"][ITER] == "missing"
    assert any("C 实例表" in x and "F-161" in x for x in r["reasons"])


def test_lifecycle_instance_broken_structure_blocks(tmp_path):
    """实例缺 objects 键 -> broken + 阻断。"""
    _triad(tmp_path)
    (tmp_path / f"dev-notes/feature/{ITER}/lifecycle.json").write_text(
        json.dumps({"iteration": ITER, "branch": "feature/x"}, ensure_ascii=False),
        encoding="utf-8")
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed")))
    _evidence(tmp_path, "unit", app="svc-a")
    r = _judge(tmp_path, triad=False)
    assert r["allowed"] is False
    assert r["lifecycle_instance"]["iterations"][ITER] == "broken"
    assert any("结构非法" in x for x in r["reasons"])


def test_lifecycle_instance_legacy_iteration_not_judged(tmp_path):
    """历史迭代缺实例不入判定面（只判本轮被触碰迭代）。"""
    _declare(tmp_path, ("svc-a", ["unit"]))
    _write(tmp_path, PLAN, _plan(("unit", "needed"),
                                 ("systest", "not_needed", "样例：无系统内改动"),
                                 ("e2e", "not_needed", "样例：无用户场景改动")))
    _evidence(tmp_path, "unit", app="svc-a")
    _write(tmp_path, "dev-notes/feature/2026.01.01-legacy/README.md", "# 历史迭代\n")
    r = _judge(tmp_path)
    assert r["allowed"] is True
    assert list(r["lifecycle_instance"]["iterations"]) == [ITER]


# ---- 程序面路径集与改动性质判定（D-16 / change skip-tests-for-non-program）----

_GATE_DEFAULT_PROGRAM = ("skills/", "norms/", "cli/", "deploy/", "scripts/", "AGENTS.md")
_GATE_DEFAULT_NON_PROGRAM = ("docs/", "articles/", "dev-notes/", "openspec/")


def _gate_paths_yaml(program, non_program):
    """拼 `gate.paths` 段（受限形状，与 agents-defaults.yaml 同体例）。"""
    lines = ["gate:", "  paths:", "    program:"]
    lines.extend(f"      - {p}" for p in program)
    lines.append("    non_program:")
    lines.extend(f"      - {p}" for p in non_program)
    return "\n".join(lines) + "\n"


def _declared_gate_repo(tmp_path, program, non_program):
    """建仓库并把 `gate.paths` 声明提交入库（声明面 = 仓库根，与真实布局同构）。"""
    git = _git_repo(tmp_path)
    _write(tmp_path, "norms/agents-defaults.yaml", _gate_paths_yaml(program, non_program))
    git("add", "-A")
    git("commit", "-q", "-m", "declare gate paths")
    return git


def test_program_surface_docs_only_is_non_program(tmp_path):
    """(a) 仅 docs/ 改动 -> non_program（可短路）。"""
    _declared_gate_repo(tmp_path, _GATE_DEFAULT_PROGRAM, _GATE_DEFAULT_NON_PROGRAM)
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "non_program"
    assert r["judged_by"] == "declaration"
    assert "docs/note.md" in r["paths"]


def test_program_surface_code_change_is_program(tmp_path):
    """(b) 含 skills/ 代码改动 -> program（照旧全跑）。"""
    _declared_gate_repo(tmp_path, _GATE_DEFAULT_PROGRAM, _GATE_DEFAULT_NON_PROGRAM)
    _write(tmp_path, "skills/_shared/rogue.py", "x = 1\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "program"
    assert "skills/_shared/rogue.py" in r["paths"]


def test_program_surface_unregistered_path_is_program(tmp_path):
    """(c) 未登记路径（foo/）-> program（fail-closed：未登记一律视为程序面）。"""
    _declared_gate_repo(tmp_path, _GATE_DEFAULT_PROGRAM, _GATE_DEFAULT_NON_PROGRAM)
    _write(tmp_path, "foo/bar.txt", "x\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "program"
    assert "foo/bar.txt" in r["paths"]


def test_program_surface_overlapping_sets_undetermined(tmp_path):
    """(d) program / non_program 交集非空 -> undetermined（声明面自相矛盾，fail-closed）。"""
    _declared_gate_repo(tmp_path, ("skills/", "docs/"), ("docs/", "dev-notes/"))
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "undetermined"
    assert "交集" in r["reason"]


def test_program_surface_fallback_when_declaration_missing(tmp_path):
    """声明面缺 `gate.paths` -> 内置兜底同值并记因（judged_by=fallback，不阻断判定）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "non_program"
    assert r["judged_by"] == "fallback"


def test_judge_exposes_program_surface(tmp_path):
    """judge 输出含 `program_surface` 四态字段（advisory 一阶：不改 allowed）。

    前置须为 `eligible`（否则按 D6 顺序不变量跳过 program_surface），故本轮含程序面改动。
    """
    _declared_gate_repo(tmp_path, _GATE_DEFAULT_PROGRAM, _GATE_DEFAULT_NON_PROGRAM)
    _write(tmp_path, "docs/note.md", "# 文档\n\n修订。\n")
    _write(tmp_path, "skills/_shared/rogue.py", "x = 1\n")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert "program_surface" in r
    assert r["program_surface"]["state"] in (
        "program", "non_program", "ambiguous", "undetermined"
    )
    assert r["program_surface"]["judged_by"] in ("declaration", "fallback")


def test_program_surface_behavior_surface_only_is_ambiguous(tmp_path):
    """仅行为载体（程序面内 `.md`）改动 -> ambiguous（交 AI 复核，缺省照旧全跑）。"""
    _declared_gate_repo(tmp_path, _GATE_DEFAULT_PROGRAM, _GATE_DEFAULT_NON_PROGRAM)
    _write(tmp_path, "norms/core/AGENTS-extra.md", "# 说明\n\n措辞级修订。\n")
    r = worktree_merge_check.program_surface_state(tmp_path)
    assert r["state"] == "ambiguous"
    assert r["behavior_surfaces"] == ["norms/core/AGENTS-extra.md"]
    assert "AI" in r["reason"]


def _t2_repo(tmp_path, code=False):
    """建 master + feature/t2 并完成一次 --no-ff 合并（T2 短路用例的现场）。"""
    git = _git_repo(tmp_path)
    git("checkout", "-q", "-b", "feature/t2")
    _write(tmp_path, "docs/note.md", "# 文档\n\n分支改动。\n")
    if code:
        _write(tmp_path, "skills/x.py", "x = 1\n")
    git("add", "-A")
    git("commit", "-q", "-m", "branch work")
    git("checkout", "-q", "master")
    git("merge", "--no-ff", "-q", "feature/t2", "-m", "merge feature/t2")
    return git


def test_t2_short_circuit_single_branch_clean(tmp_path):
    """单分支轮 + master↔分支尖端无被测面改动 + 两侧指纹相等 -> covered-by-qualify。"""
    _t2_repo(tmp_path)
    fp = worktree_merge_check.code_fingerprint(tmp_path)
    r = worktree_merge_check.t2_short_circuit_state(
        tmp_path, merged_objects=1, branch_ref="feature/t2", expected_fingerprint=fp)
    assert r["state"] == "covered-by-qualify"
    assert r["branch_fp"] == fp and r["master_fp"] == fp


def test_t2_short_circuit_single_branch_with_code_still_covered(tmp_path):
    """单分支含代码且树指纹相等 -> 仍 covered：T2 重测同一指纹树无新信息（design D4 前提）。"""
    _t2_repo(tmp_path, code=True)
    fp = worktree_merge_check.code_fingerprint(tmp_path)
    r = worktree_merge_check.t2_short_circuit_state(
        tmp_path, merged_objects=1, branch_ref="feature/t2", expected_fingerprint=fp)
    assert r["state"] == "covered-by-qualify"


def test_t2_short_circuit_dual_branch_is_none(tmp_path):
    """多分支轮（合并对象数 ≠ 1）-> none（照旧全跑）。"""
    _t2_repo(tmp_path)
    fp = worktree_merge_check.code_fingerprint(tmp_path)
    r = worktree_merge_check.t2_short_circuit_state(
        tmp_path, merged_objects=2, branch_ref="feature/t2", expected_fingerprint=fp)
    assert r["state"] == "none"
    assert "合并对象数" in r["reason"]


def test_t2_short_circuit_fingerprint_mismatch_is_none(tmp_path):
    """两侧指纹不等 -> none（master 侧树已变，须重测）。"""
    _t2_repo(tmp_path)
    r = worktree_merge_check.t2_short_circuit_state(
        tmp_path, merged_objects=1, branch_ref="feature/t2", expected_fingerprint="deadbeef")
    assert r["state"] == "none"
    assert "指纹不等" in r["reason"]


def test_t2_short_circuit_master_side_code_change_is_none(tmp_path):
    """master 侧合并后再改被测面 -> none（diff 触被测面）。"""
    git = _t2_repo(tmp_path)
    _write(tmp_path, "skills/y.py", "y = 2\n")
    git("add", "-A")
    git("commit", "-q", "-m", "master-side code")
    fp = worktree_merge_check.code_fingerprint(tmp_path)
    r = worktree_merge_check.t2_short_circuit_state(
        tmp_path, merged_objects=1, branch_ref="feature/t2", expected_fingerprint=fp)
    assert r["state"] == "none"
    assert "被测面" in r["reason"]


# ---- 三件套内容指纹与承继对拍（D-18 / change skip-tests-for-non-program）----

def _triad_dir(tmp_path, feature=None):
    """写本迭代三件套（存在即可；内容不参与指纹语义）。"""
    base = f"dev-notes/feature/{feature or ITER}"
    _write(tmp_path, f"{base}/requirements.md", "# 需求\n\nR-1 样例需求\n")
    _write(tmp_path, f"{base}/design.md", "# 设计\n\nD1 样例决策\n")
    _write(tmp_path, f"{base}/test-plan.md", "# 计划\n\n样例\n")
    return base


def test_triad_inheritance_equal_is_inherited(tmp_path):
    """(a) 三文件指纹相等 -> inherited（承继准出结论，仅复核机械面）。"""
    _triad_dir(tmp_path)
    fp = worktree_merge_check.triad_fingerprint(tmp_path, ITER)["files"]
    r = worktree_merge_check.triad_inheritance(tmp_path, ITER, fp)
    assert r["state"] == "inherited"
    assert r["computed"] == fp


def test_triad_inheritance_changed_file_is_fresh(tmp_path):
    """(b) 改 design.md 一字节 -> fresh（全量复判）。"""
    _triad_dir(tmp_path)
    fp = worktree_merge_check.triad_fingerprint(tmp_path, ITER)["files"]
    _write(tmp_path, f"dev-notes/feature/{ITER}/design.md", "# 设计\n\nD1 样例决策（改）\n")
    r = worktree_merge_check.triad_inheritance(tmp_path, ITER, fp)
    assert r["state"] == "fresh"
    assert "design.md" in r["reason"]


def test_triad_inheritance_deleted_file_is_missing(tmp_path):
    """(c) 删 requirements.md -> missing（不许承继，防准出后删文档）。"""
    base = _triad_dir(tmp_path)
    fp = worktree_merge_check.triad_fingerprint(tmp_path, ITER)["files"]
    (tmp_path / base / "requirements.md").unlink()
    r = worktree_merge_check.triad_inheritance(tmp_path, ITER, fp)
    assert r["state"] == "missing"
    assert "requirements.md" in r["reason"]


def test_triad_inheritance_without_baseline_is_no_baseline(tmp_path):
    """(d) 准出报告未留痕指纹 -> no-baseline（照旧全量复判）。"""
    _triad_dir(tmp_path)
    r = worktree_merge_check.triad_inheritance(tmp_path, ITER, None)
    assert r["state"] == "no-baseline"


def test_load_gate_paths_tolerates_inline_comments(tmp_path):
    """声明面行内注释（`program:  # 说明`）不影响解析（真实文件即此形态）。"""
    _write(tmp_path, "norms/agents-defaults.yaml",
           "gate:\n"
           "  paths:\n"
           "    program:              # 程序面说明\n"
           "      - skills/\n"
           "      - norms/\n"
           "    non_program:          # 非程序面说明\n"
           "      - docs/\n"
           "      - dev-notes/\n")
    data = worktree_merge_check.load_gate_paths(tmp_path)
    assert data == {"program": ("skills/", "norms/"),
                    "non_program": ("docs/", "dev-notes/")}


# ---- 散落未跟踪件（F-171 / change wire-temp-hygiene-into-closeout-gate）----

def test_stray_files_detects_untracked(tmp_path):
    """(a) 未跟踪且不在受管面 -> violation 并列出路径。"""
    _git_repo(tmp_path)
    _write(tmp_path, "stray.txt", "x\n")
    r = worktree_merge_check.stray_files_state(tmp_path)
    assert r["state"] == "violation"
    assert "stray.txt" in r["paths"]


def test_stray_files_temp_dir_allowed(tmp_path):
    """(b) temp/ 内件不违规（§5.2 声明临时根）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "temp/stray.txt", "x\n")
    assert worktree_merge_check.stray_files_state(tmp_path)["state"] == "ok"


def test_stray_files_gitignored_allowed(tmp_path):
    """(c) .gitignore 覆盖件不违规（工具生成忽略物本就不在 porcelain 面）。"""
    git = _git_repo(tmp_path)
    _write(tmp_path, ".gitignore", "*.log\n")
    git("add", "-A")
    git("commit", "-q", "-m", "ignore")
    _write(tmp_path, "debug.log", "x\n")
    assert worktree_merge_check.stray_files_state(tmp_path)["state"] == "ok"


def test_stray_files_managed_faces_allowed(tmp_path):
    """(d) 受管装配面（.dsh/）内件不违规。"""
    _git_repo(tmp_path)
    _write(tmp_path, ".dsh/skills/x.md", "x\n")
    assert worktree_merge_check.stray_files_state(tmp_path)["state"] == "ok"


def test_stray_files_judge_note_not_blocking(tmp_path):
    """一阶形态：违规进 notes、不改 allowed（阻断形态见 rubric §一 的 stage 说明）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "stray.txt", "x\n")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert r["stray_files"]["state"] == "violation"
    assert any("散落未跟踪件" in n for n in r["notes"])


def test_stray_files_consumers_wired():
    """接线断言：两处消费点与引擎字段指向**同一**判据实现（F-179 教训：工具交付即终态）。"""
    root = Path(worktree_merge_check.__file__).resolve().parents[2]
    vs = (root / "skills/aind-feature-qualify/references/verify-standards.md").read_text(encoding="utf-8")
    ia = (root / "skills/aind-feature-admit/references/integration-standards.md").read_text(encoding="utf-8")
    assert "check_stray_files.py" in vs and "stray_files" in vs
    assert "check_stray_files.py" in ia and "stray_files" in ia
    r = worktree_merge_check.stray_files_state(root)
    assert r["judged_by"] == "check_stray_files"


# ---- 入口资格判定（F-132 / change add-closeout-entry-eligibility）----

def _repo_with_remote(tmp_path):
    """建仓库并配置 origin 到空 bare 仓（远程探测可通、但目标分支 ref 不存在）。"""
    git = _git_repo(tmp_path)
    bare = tmp_path.parent / f"{tmp_path.name}-remote.git"
    subprocess.run(["git", "init", "--bare", "-q", str(bare)], check=True)
    git("remote", "add", "origin", str(bare))
    return git


def test_eligibility_empty_carrier_is_no_object(tmp_path):
    """(a) 空载体（无提交 / 无未提交 / 远端无 ref）-> no-closeout-object。"""
    _repo_with_remote(tmp_path)
    r = worktree_merge_check.closeout_eligibility(
        tmp_path, carried=[], review_base="master", branch="feature/x")
    assert r["state"] == "no-closeout-object"


def test_eligibility_evidence_only_is_evidence_refresh(tmp_path):
    """(b) 仅有证据 / 文书面改动 -> evidence-refresh（轻路径）。"""
    _git_repo(tmp_path)
    _write(tmp_path, f"dev-notes/feature/{ITER}/test-reports/latest/unit/svc-a/summary.json",
           "{}\n")
    r = worktree_merge_check.closeout_eligibility(tmp_path, carried=[], review_base="master")
    assert r["state"] == "evidence-refresh"


def test_eligibility_code_change_is_eligible(tmp_path):
    """(c) 含程序面改动 -> eligible（走原闭环）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "skills/_shared/rogue.py", "x = 1\n")
    r = worktree_merge_check.closeout_eligibility(tmp_path, carried=[], review_base="master")
    assert r["state"] == "eligible"


def test_eligibility_remote_probe_unavailable_is_eligible(tmp_path):
    """(d) 远端探测不可得（无 origin）-> eligible（fail-closed：宁可多走一轮）。"""
    _git_repo(tmp_path)
    r = worktree_merge_check.closeout_eligibility(
        tmp_path, carried=[], review_base="master", branch="feature/x")
    assert r["state"] == "eligible"
    assert "不可得" in r["reason"]


def test_eligibility_active_change_is_eligible(tmp_path):
    """(e) 携带 ≥1 活跃 change -> eligible（哪怕 diff 全在文书面）。"""
    _git_repo(tmp_path)
    r = worktree_merge_check.closeout_eligibility(
        tmp_path, carried=["some-change"], review_base="master")
    assert r["state"] == "eligible"


def test_eligibility_follows_declared_gate_paths(tmp_path):
    """可减面复用声明面（`gate.paths`）：把 foo/ 登记为非程序面后由 eligible 转 evidence-refresh。"""
    _declared_gate_repo(tmp_path, ("skills/", "norms/"), ("docs/", "dev-notes/", "foo/"))
    _write(tmp_path, "foo/note.txt", "x\n")
    r = worktree_merge_check.closeout_eligibility(tmp_path, carried=[], review_base="master")
    assert r["state"] == "evidence-refresh"
    assert r["judged_by"] == "declaration"


def test_eligibility_mixed_evidence_and_code_is_eligible(tmp_path):
    """硬边界（design D4）：证据面与程序面混存 -> eligible（轻路径作废）。"""
    _git_repo(tmp_path)
    _write(tmp_path, f"dev-notes/feature/{ITER}/test-reports/latest/unit/svc-a/summary.json", "{}\n")
    _write(tmp_path, "skills/_shared/rogue.py", "x = 1\n")
    r = worktree_merge_check.closeout_eligibility(tmp_path, carried=[], review_base="master")
    assert r["state"] == "eligible"
    assert "skills/_shared/rogue.py" in r["substantive"]


def test_eligibility_ledger_carried_on_branch_blocks(tmp_path):
    """台账写产物随 feature 分支承载 -> 冲突 finding，judge 记阻断（design D5）。"""
    _git_repo(tmp_path)
    _write(tmp_path, "dev-notes/issues.md", "# 问题台账\n")
    r = worktree_merge_check.closeout_eligibility(tmp_path, carried=[], review_base="master")
    assert r["ledger_conflict"] == ["dev-notes/issues.md"]
    j = worktree_merge_check.judge(tmp_path, expected_fingerprint="fp-irrelevant")
    assert any("master 侧独立提交" in x for x in j["reasons"])


def test_eligibility_skips_program_surface_when_not_eligible(tmp_path):
    """顺序不变量（design D6）：资格非 eligible 时不计算 program_surface（标 skipped）。"""
    _repo_with_remote(tmp_path)
    r = worktree_merge_check.judge(tmp_path, iteration=ITER, branch="feature/x",
                                    expected_fingerprint="fp-irrelevant")
    assert r["eligibility"]["state"] == "no-closeout-object"
    assert r["program_surface"]["state"] is None
    assert r["program_surface"]["judged_by"] == "skipped"


# ---- F-173 分发面取根（change align-fingerprint-scheme-replica-root）----


def _load_module(path: Path, name: str):
    """按文件路径加载模块（副本 import 面真实复现 `__file__` 位置）。"""
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return mod


def _mirror_repo(tmp_path: Path, *, excludes=("zzz-mirror",)) -> Path:
    """临时 git 仓 + 把 `skills/_shared/` 镜像到 `<repo>/.dsh/skills/_shared/`。"""
    import shutil

    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    (repo / "norms").mkdir()
    text = "fingerprint:\n  excludes:\n" + "".join(f"    - {item}\n" for item in excludes)
    (repo / "norms" / "agents-defaults.yaml").write_text(text, encoding="utf-8")
    shutil.copytree(Path(__file__).resolve().parents[1], repo / ".dsh" / "skills" / "_shared")
    return repo


def test_fingerprint_excludes_resolve_from_mirror_root(tmp_path):
    """分发副本读取临时仓的声明清单，而不是内置兜底（原缺陷：parents[2] 取到 `.dsh/`）。"""
    repo = _mirror_repo(tmp_path)
    mirrored = repo / ".dsh" / "skills" / "_shared" / "worktree_merge_check.py"
    mod = _load_module(mirrored, "wmc_mirror_f173")
    assert tuple(mod.FINGERPRINT_EXCLUDES) == ("zzz-mirror",)
    assert mod.fingerprint_scheme() == worktree_merge_check.fingerprint_scheme(
        excludes=("zzz-mirror",))

def test_machine_pinning_scans_specs(tmp_path):
    """specs 持久条目纳入扫描面（source=spec），本仓无 specs 时不产生信号。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git)
    _write(tmp_path, "openspec/specs/target-binding/spec.md",
           "# 目标绑定\n\n- 目标机 = 115\n- 另有一条纯机制表述：目标机取声明面 active\n")
    git("add", "-A")
    git("commit", "-q", "-m", "spec")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    items = r["machine_pinning"]["items"]
    assert [(i["source"], i["change"], i["line"]) for i in items] == [("spec", "", 3)]


def test_machine_pinning_declaration_exempts(tmp_path):
    """`.openspec.yaml` 的 machine_scope: pointer 声明优先于名字正则豁免。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git, tasks_text="- [ ] 1.1 目标机 = 115\n")
    _write(tmp_path, "openspec/changes/close-qualify-gaps/.openspec.yaml",
           "schema: spec-driven\ncreated: 2026-12-09\nskip_specs: true\nmachine_scope: pointer\n")
    git("add", "-A")
    git("commit", "-q", "-m", "declare")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    mp = r["machine_pinning"]
    assert mp["items"] == []
    assert mp["exempted_changes"] == ["close-qualify-gaps"]
    assert mp["exempted_via"] == {"close-qualify-gaps": "declaration"}


def test_machine_pinning_name_fallback_records_via(tmp_path):
    """名字兜底豁免记 via=name，供 assess 复核。"""
    git = _git_repo(tmp_path)
    _pin_change(tmp_path, git, name="rebind-machine-115",
                tasks_text="- [ ] 1.1 目标机指针翻至 115\n")
    r = worktree_merge_check.judge(tmp_path, expected_fingerprint=FP)
    assert r["machine_pinning"]["exempted_via"] == {"rebind-machine-115": "name"}
