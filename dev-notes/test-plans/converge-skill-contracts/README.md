# 测试计划 —— converge-skill-contracts

> 对象：`norms/retired-names.yaml`、`skills/_shared/tests/check_skill_contracts.py`、6 份 skill spec、根 `AGENTS.md` / `norms/` / `docs/` 旧名。
> 分支：`feature/converge-skill-contracts`；应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `AGENTS-test.md` §1.1 退化规则）。
> 档位（profile）：delivery。

## 决策摘要

本变更改 6 份 skill spec 的契约形态（行为正文 → 采用声明与指针）、旧名台账、契约守卫；`.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境）。因此本轮证据只有**单元层**一份；其余义务按「不适用」声明。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 受本 change 影响的 Python 套件：`pytest skills/_shared/tests`（107）+ `pytest skills/and-article-validate/tests`（26）= 133；零失败、零错误、无空理由跳过 |
| 环境层（其余两份义务） | 不适用（`env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 风险集中在 spec 契约形态（6 份）、旧名台账与守卫；由新增 6 类 guard fixture、既有 article 套件与 `_shared` 套件覆盖。
- shell 15 个套件与 CLI 94 用例：本 change 未改动 `skills/*/tests/*.test.sh` 与 `cli/`，不激活；本 worktree 亦无 Git Bash 与 `cli/node_modules`（`tsc` 缺失），在 `report.md` 记 `not_executed` + 原因。
- 静态检查（`check_norms.py`、`check_skill_contracts.py`、`openspec validate`、副本同步）不计入 `summary.json` 计数，作为附加检查记入 `report.md` 的「关键风险」。
- `and update` 在源仓库跳过 `AGENTS.md`，`agentsMdSha256` 按设计保持 `null`。

**最后更新**：2026-10-20 ｜ **版本**：1.1
