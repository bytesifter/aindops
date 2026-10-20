# 测试计划 rework-installs-registry

- 时间：2026-10-20 09:30:00
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/rework-installs-registry
- 档位（profile）：delivery

## 决策摘要

本变更改 `cli/`：安装登记表 v1→v2（顶层全局源）、`and update --all` 的失效项清理与状态汇总、全局源 seed / pin / 门禁、`and list` 报告形状。本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、15 个 shell 套件、CLI `npm test`（`tsc` 构建 + `node --test`）；零失败、零错误、无空理由跳过 |
| 环境层（其余两份义务） | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 按「验证成本 × 风险」：本变更的风险集中在**登记表迁移**（v1→v2、首条有效且非 worktree 的源）、**清理边界**（只清 `missing` / `not-installed`，保留 `unreachable` / `blocked` / `skipped`）、**源写入**（seed / pin / none 与主 checkout 门禁）、**退出码口径**（`--strict` 只对 blocked / partial / unreachable / failed 失败）。四块都在单元层可覆盖，`cli` 侧新增 38 个集成用例与 21 个单元用例。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`skills/_shared/tests/check_*.py`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界，[禁止] 充当测试断言；它们作为附加检查记入 `report.md` 的「关键风险」区，不计入 `summary.json` 的计数桶。
- 机器域 shell 套件（`and-machine-manage`、`and-env-ready`）需要机器声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；未注入时它们因缺环境变量而硬失败（非代码回归），故本轮按声明面注入后运行。
- **本机真实迁移核对**（change 任务 6.2）的写入半步经人判留到**合并并在主 checkout 重建后**执行：此刻把真实登记表迁到 v2 会让旧构建的 `and` 命令在重建前一直报「版本不受支持」。该步骤不在本轮证据范围内。

**最后更新**：2026-10-20 ｜ **版本**：1.0
