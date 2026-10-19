# 测试计划 derive-base-domain-from-host

- 时间：2026-10-19 23:25:00
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/derive-base-domain-from-host
- 档位（profile）：delivery

## 决策摘要

本变更改机器域基域名派生 / 机器寻址清单 / 消费方核对 / 规范措辞。`.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、15 个 shell 套件、CLI `node --test` 全通过；零失败、零错误、无空理由跳过 |
| 环境层（其余两份义务） | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |

## 覆盖取舍

- 风险集中在**派生 / 清单一致性判定**与**消费方 fail-closed 核对**：`addressing.test.sh` 覆盖缺 HOST / 退役键 / 清单缺位 / 清单与派生或映射不一致；`read-face-contract.test.sh` 覆盖 M0 一致 / 不一致 / 缺位三态。规范侧由 `check_norms.py` 与副本同步检查守护。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`skills/_shared/tests/check_*.py`、`bash -n`、`openspec validate` 判定「不运行程序即可判定」的属性，按 `./norms/AGENTS-test.md` §一 不作测试断言；作为附加检查记入 `report.md`，不计入 `summary.json` 计数桶。
- 机器域 shell 套件按声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）后运行。

**最后更新**：2026-10-19 ｜ **版本**：1.0
