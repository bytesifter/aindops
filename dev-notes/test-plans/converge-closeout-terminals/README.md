# 测试计划 converge-closeout-terminals

- 时间：2026-10-20 23:40:00
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位，见 `./norms/AGENTS-test.md` §1.1 退化规则）
- 分支：feature/converge-closeout-terminals
- 档位（profile）：delivery

## 决策摘要

本变更只改 **skill 行为标准正文**（`skills/_shared/references/safety-redlines.md` 的回收判据与终态、`and-feature-admit` 的回收编排与归档裁定、`and-env-tidy` 的孤儿记录兜底）及其 `.opencode/skills/` 副本，不新增运行时逻辑。本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（无部署域、无运行时产物、无目标环境），因此本轮证据只有**单元层**一份；义务 2N+1 = 3 份中其余两份按「不适用」声明，理由见下。

## 分层映射与通过标准

| 层 × 应用 | 是否验证 | 通过标准 |
|-----------|---------|---------|
| 单元 × andops | 需要 | 仓库运行时用例全通过：pytest 两组（`skills/_shared/tests`、`skills/and-article-validate/tests`）、全部 shell 套件（`skills/*/tests/*.test.sh`）、CLI `cd cli && npm test`；零失败、零错误、无无理由跳过 |
| 系统内 × andops | 不适用（`.opencode/andops.yaml` 的 `env: "skip"`：无部署域 → 无运行时产物与目标环境） | — |
| 端到端 × 整个项目 | 不适用（同上；且浏览器级链路承接方在外仓） | — |

## 覆盖取舍

- 风险集中在两类：**判据措辞的可判定性**（可还原性三条 + 工具生成物例外、空壳三态、归档三态）与**副本一致性**（`skills/` ↔ `.opencode/skills/`）。前者由 `check_norms.py` / `check_no_action_verbs.py` / `check_skill_self_ref.py` 与 `worktree_classify` 用例守护，后者由 `check_skill_copy_sync.py` 守护；运行时缺陷面为零（未改代码路径）。
- 环境层无对象，不验证（按需豁免，不阻断闭环）。
- **静态检查不计入测试计数**：`check_*.py`、`bash -n`、`openspec validate` 判定的是「不运行程序即可判定的静态属性」，按 `./norms/AGENTS-test.md` §一 不计入 `summary.json` 计数桶，仅作为附加检查记入 `report.md`。
- 机器域 shell 套件（`and-machine-manage`、`and-env-ready`）需按声明面注入 env（`norms/agents-defaults.yaml` 的 `machine` 段 + `.opencode/machines/101.env`）；未注入会因缺 `DNS_SERVERS` / `LOCAL_PATH_DIR` 硬失败（非回归），本轮按声明面注入后运行。
- 本轮同步主干会带入 `converge-skill-contracts` 的新增守卫（`check_skill_contracts.py` 及其单测），单元层须一并跑通。

**最后更新**：2026-10-20 ｜ **版本**：1.0
