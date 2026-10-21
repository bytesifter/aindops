# 测试计划 scope-cli-deploy-to-main-worktree

- 时间：2026-10-21
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/scope-cli-deploy-to-main-worktree
- 档位（profile）：delivery

## 决策摘要

本变更改 **CLI 的部署目标域**：`init` / `update` 在 linked worktree 内拒绝、`update --all` 默认跳过并迁移登记表项、参数面由 `--skip-worktrees` 反转为 `--include-worktrees`。它含代码实现（`cli/src/*.ts`），按档位 2 判据需要 G3 测试完整性。

本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无 `deploy/deploy.sh` 标准入口、无运行时产物），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、全部 shell 套件（`skills/*/tests/*.test.sh`，按机器声明面注入 env）、CLI `cd cli && npm test`；零失败、零错误、无无理由跳过 |
| 系统内 × andops | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |
| 端到端 × 整个项目 | 不适用（同上；且浏览器级链路承接方在外仓） | — |

## 覆盖取舍

- 风险集中在三处：**目标侧准入判定**（init/update 拒绝、`--all` 跳过）、**登记表迁移**（与 `missing` / `not-installed` 同口径、幂等、`--no-register` 抑制）、**参数面反转**（旧参数报错、新参数仅 `--all`）。三者均有 CLI 级用例，且断言「零写入」时用目录快照而非仅看退出码。
- 迁移会把本机 2 个真实 worktree 登记项移出登记表，属**预期行为**；本 change 用 `--dry-run` 验证，不执行真实迁移（执行归收口后的运维动作）。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`check_norms.py`、`tsc`、`openspec validate` 判定「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 不计入 `summary.json` 计数桶，仅作为附加检查记入 `report.md`。
- 机器域 shell 套件需按声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；未注入会因缺 `DNS_SERVERS` / `LOCAL_PATH_DIR` 硬失败（非回归）。`observe-readonly` 需 ssh 目标机，历史上有超时抖动，失败时隔离重跑并如实记入报告。
- 用例数预期：master 基线 242（`skills/_shared` 107 + article 26 + CLI 94 + shell 15）；本 change 新增 6 个 CLI 用例 → 预期 248。

**最后更新**：2026-10-21 ｜ **版本**：1.0
