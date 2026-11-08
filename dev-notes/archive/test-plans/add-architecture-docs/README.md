# 测试计划 —— add-architecture-docs

> 日期：2026-10-24；档位（profile）：`delivery`；执行机：Windows；环境层已声明 skip（`.opencode/andops.yaml` → `env: "skip"`），不运行目标机部署。

## 一、对象与范围

- **被测单位**：andops（本仓未启用部署域，整项目视为 **1 个单位**）。
- **范围**：`docs/architecture/` 架构文档族五篇（business / application / deployment / data / technology）、README 导航 v2.0、迁移完整性（对照清单逐节勾销）、openspec change `add-architecture-docs` 产物自洽。
- **非目标**：`cli/` 与 `skills/` 代码行为变更（本轮零触碰）；unit 跑既有全量回归作保护性验证。

## 二、层 × 应用

| 层 | 应用 | 声明 | 理由 |
|----|------|------|------|
| 单元 | andops | 需要 | 文档结构确定性约束（相对路径 / `§` 锚 / 格式 / 枚举分篇声明）由检查器与既有回归覆盖；文档变更须证明未破坏规范与 skill 契约的机器可判定地板 |
| 环境层 | — | 不需要 | `.opencode/andops.yaml` 声明 `env: "skip"`；本仓无部署域与运行时产物 |

> 本计划按测试规范对环境层作「不适用」声明，故不产出环境层证据；unit 仍须产出并绑定代码指纹。

## 三、通过标准

- `python -m pytest skills/_shared/tests -q` 全绿，且无新增失败。
- 10 项确定性检查（`check_norms` / `check_base_definition` / `check_declaration_keys` / `check_no_action_verbs` / `check_no_loose_defaults` / `check_ns_normalization` / `check_skill_residue` / `check_skill_self_ref` / `check_skill_copy_sync` / `check_verification_pipeline`）均为 0 违规。
- 六文件互引路径与 `§` 锚自检 0 断链（脚本核验）。
- `openspec validate add-architecture-docs --strict` 通过。

## 四、用例与证据

| 用例 | 方法 | 证据 |
|------|------|------|
| 全量共享模块回归 | `python -m pytest skills/_shared/tests -q` | `latest/unit/andops/` |
| 规范与契约一致性 | 10 项 `check_*.py` | 报告附加检查表 |
| 文档互引完整性 | 相对路径 + `§` 锚脚本核验 | 报告附加检查表 |
| change 自洽 | `openspec validate --strict` + 迁移对照清单勾销复核 | `consistency-report.md` |

**证据落点**：`dev-notes/test-reports/add-architecture-docs/latest/unit/andops/`（`summary.json` + `report.md`）；一致性核对报告落 `dev-notes/test-reports/add-architecture-docs/consistency-report.md`。

**最后更新**：2026-10-24
**版本**：1.0
