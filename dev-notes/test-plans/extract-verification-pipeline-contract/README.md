# 测试计划 —— extract-verification-pipeline-contract

> 日期：2026-10-19；档位（profile）：`delivery`；执行机：Windows；不运行目标机部署。

## 一、对象与范围

- **被测单位**：andops（本仓未启用部署域，整项目视为 **1 个单位**）。
- **范围**：新增验证流水线契约、`and-feature-qualify` / `and-feature-admit` 的验证编排、规范归属、引用声明与检查器。
- **非目标**：证据定义副本（2N+1 / `summary.json` 字段）、deploy 规范点名 skill、spec 第四段定义、清理流程副本；均另立 change。

## 二、层 × 应用

| 层 | 应用 | 声明 | 理由 |
|----|------|------|------|
| 单元 | andops | 需要 | 验证契约 / 检查器 / skill 编排的确定性约束；以 pytest + 静态检查覆盖 |
| 环境层 | — | 不需要 | `.opencode/andops.yaml` 声明 `env: skip`；本仓无部署域与运行时产物 |

> 本计划按测试规范 §1.3 对环境层作「不适用」声明，故不产出环境层证据；unit 仍须产出并绑定代码指纹。

## 三、通过标准

- `python -m pytest skills/_shared/tests -q` 全绿，且无新增失败。
- 10 项确定性检查（`check_norms` / `check_base_definition` / `check_declaration_keys` / `check_no_action_verbs` / `check_no_loose_defaults` / `check_ns_normalization` / `check_skill_residue` / `check_skill_self_ref` / `check_skill_copy_sync` / `check_verification_pipeline`）均为 0 违规。
- 三轴复核（norm↔norm、norm↔skill、skill↔skill）无 CRITICAL；旧缺陷走查确认 unit `fail` 不进入 build。
- `openspec validate extract-verification-pipeline-contract --strict` 通过。

## 四、用例与证据

| 用例 | 方法 | 证据 |
|------|------|------|
| 契约结构 / 步骤覆盖 / 旧顺序句 / 引用基准 | `check_verification_pipeline.py` + 单测 | `latest/unit/andops/` |
| 全量共享模块回归 | `python -m pytest skills/_shared/tests -q` | `latest/unit/andops/` |
| 规范一致性 | `check_norms.py . --format text` | 报告附加检查表 |
| 副本同步 | `check_skill_copy_sync.py` | 报告附加检查表 |
| 三轴复核与旧缺陷走查 | 人工只读复核 | `pipeline-review.md` |

**证据落点**：`dev-notes/test-reports/extract-verification-pipeline-contract/latest/unit/andops/`（`summary.json` + `report.md`）。

**最后更新**：2026-10-19
**版本**：1.0
