# 测试计划 audit-qualify-admit-materials

- 时间：2026-11-05
- 应用：andops（纯文档审计 change，无部署面与运行时产物变更）
- 分支：feature/audit-qualify-admit-materials
- 档位（profile）：delivery

## 决策摘要

本 change 是只读审计：写入面仅 `dev-notes/` 迭代三方案与 `dev-notes/analysis/gate-material-alignment/` 报告及 change 自身产物，[禁止] 修改 `skills/`、`norms/`、引擎脚本。被测对象是材料链文本与引擎常量的一致性，审计取证本身（脚本只读解析、声明面逐条核对）不产生需要测试替身的实现代码，故三层均显式豁免。覆盖义务改由审计协议承担：五维逐维 finding 三态判定 + 双锚证据（需求 R-1 / R-2），等于把「验证」置换为「审计取证」，收敛点见下方覆盖取舍。

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "纯文档审计，零实现代码改动；不新增或修改任何可测函数，单元层无被测目标"
  - layer: systest
    stance: not_needed
    reason: "不触碰引擎与入口装配面，运行时行为无变化；取证用只读脚本不入库、不改变系统内行为"
  - layer: e2e
    stance: not_needed
    reason: "无部署面变更且不产生运行时产物，部署域演练无可验证差异；零工作负载项目无入口交互场景"
```

## 分层映射与通过标准

| 层 | stance | 豁免理由 | 替代收敛点 |
|----|--------|----------|-----------|
| 单元 | not_needed | 零代码改动，无被测目标 | 审计判定的可复核性由双锚证据 + 三态口径承担（R-1 / R-2） |
| 系统内 | not_needed | 引擎与装配面零触碰，系统内行为不变 | 维 1 机器比对即对引擎行为的只读核对（不作为测试证据，仅审计证据） |
| 端到端 | not_needed | 部署面与运行时产物零变更，演练无差异可验 | 收尾以 `git status` 只读边界核对留痕（R-4） |

## 覆盖取舍

- **表态段是唯一豁免通道**：三层 `not_needed` 且理由非空，显式声明，不走「散文未提及」的隐式路径（`norms/AGENTS-test.md` §1.3）。
- **审计不冒充测试**：审计取证（如喂引擎解析器样例）只产生审计证据，不产生测试证据；若后续修复 change 改动引擎，其测试义务由该 change 的计划自行声明。
- **本计划同时是种子 F2 的活体样本**：豁免通道若被门禁正确消费（三层 `not_needed` 畅通），说明当前树表态消费可用；若被拦，即为审计新证据。
