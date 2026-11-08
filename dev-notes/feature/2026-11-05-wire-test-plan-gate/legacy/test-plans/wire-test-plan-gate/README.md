# 测试计划 wire-test-plan-gate

- 时间：2026-11-04
- 应用：andops（声明面 `deploy/project.yaml` 的 `test_units`：andops / cli，义务 4 份；e2e 恒项目一份）
- 分支：feature/wire-test-plan-gate
- 档位（profile）：delivery
- 补写说明：本计划为事后补写（change 落地早于计划出生），通过标准从已产证据（`dev-notes/test-reports/wire-test-plan-gate/latest/`，指纹 `16e4d30`）反推——qualify 实跑四层全 pass 在先，本计划如实表态，不写事后豁免。

## 决策摘要

本 change 只改**门禁与准出的机制面**：`skills/_shared/worktree_merge_check.py` 的 `FINGERPRINT_EXCLUDES` 由仅 `dev-notes/test-reports/` 扩展为追加 `dev-notes/test-plans/` 与 `dev-notes/governance/`（测试计划与治理报告入库不再使既有证据指纹过期，解除「补计划必须重跑三层」的死结），以及 `and-feature-qualify` 前置门禁新增**计划读面**（查计划与表态段、按表态装配本轮验证层），配套 `verify-standards.md` / `SKILL.md` / `norms/AGENTS-test.md` §3.2 同步。

风险集中在两处：**排除面扩展不能放走真正被测代码的变更**（只放三类非被测产物，任何代码变更仍使证据过期），以及**表态段机械解析的 fail-closed 行为**（段或层缺失视同 `needed`、空 `reason` 视同 `needed`、未知层名从严）。两者都在单元层可穷举覆盖。

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 分层映射与通过标准

| 层 × 被测单位 | stance | 通过标准（反推自 latest/ 证据，指纹 `16e4d30`） |
|---------------|--------|-----------------------------------------------|
| 单元 × andops | needed | `pytest skills/_shared/tests` 全量通过：185 例全过、0 失败（`latest/unit/andops/summary.json`，carrier `shared-runner`） |
| 单元 × cli | needed | CLI 单元 100 例：98 过、2 跳过（跳过理由合法，0 失败 0 错误）（`latest/unit/cli/summary.json`，carrier `shared-runner`） |
| 系统内 × andops | needed | 入口装配与分层取证链路 17 例全过（`latest/systest/andops/summary.json`，carrier `shared-runner`） |
| 端到端 | needed | 部署域全动词演练（build / up / test / smoke / recycle）存活快判 pass；套件级执行无原子计数，计数五桶记 `null` 合规（§3.2 计数口径） |

静态检查不在表态段（归声明面 `static_checks`），随声明面义务对账。

## 覆盖取舍

- **穷举单元层**：排除面扩展的判定语义（放什么 / 不放什么）与表态段 fail-closed 解析（缺失 / 空 reason / 未知层 / 段矛盾）全部在 `pytest skills/_shared/tests` 穷举——门禁既有判定维度零改动是硬约束，新增维度不得改变既有语义。
- **系统内只保装配**：systest 只覆盖入口装配与取证链路连通（17 例），不复做单元层已穷举的解析矩阵——避免双层重复同一断言。
- **e2e 即演练**：零工作负载项目，e2e 以部署域全动词演练承载（入口唯一可观测行为面），不做额外场景设计。
- **历史债不留痕对象**：已归档 change 的计划缺口不在本计划范围（归档冻结，见 proposal 非目标）。
