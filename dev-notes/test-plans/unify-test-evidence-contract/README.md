# 测试计划 unify-test-evidence-contract

- 时间：2026-10-18 23:32:27
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/unify-test-evidence-contract
- 档位（profile）：delivery

## 决策摘要

本变更只改**规范体系与共享引擎**：测试义务与证据契约（`norms/AGENTS-test.md` 2.0）、入口契约（`norms/AGENTS-deploy.md` 3.2）、合并门禁实现（`skills/_shared/worktree_merge_check.py`）与其用例、证据体例模板、两个 skill 的 `references/`。本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、15 个 shell 套件、CLI `node --test`；零失败、零错误、无空理由跳过 |
| 环境层（其余两份义务） | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 按「验证成本 × 风险」：本变更的风险集中在**门禁判定逻辑**（证据状态 × 代码指纹 × 计划声明）与**规范措辞的可判定性**，两者都在单元层可覆盖——门禁 22 个用例覆盖四态（pass / fail / not_executed / stale）、`invalid_skips`、指纹排除、计划按 feature 限定；规范侧由 `check_norms.py` 与副本同步检查守护。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`skills/_shared/tests/check_*.py`（9 个）、`bash -n`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 的测试对象边界，[禁止] 充当测试断言；它们作为**附加检查**记入 `report.md` 的「关键风险 / 附加检查」区，不计入 `summary.json` 的计数桶。
- 机器域 shell 套件（`and-machine-manage`、`and-env-ready`）需要机器声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/<名>.env`）；未注入时它们因缺环境变量而硬失败（非代码回归），故本轮按声明面注入后运行。

**最后更新**：2026-10-18 ｜ **版本**：1.0
