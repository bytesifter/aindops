# 单元测试证据 rework-installs-registry / andops

- 时间：2026-10-20 21:45:34 ~ 21:53:10
- 层：unit
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位）
- 分支：feature/rework-installs-registry
- 档位（profile）：delivery
- 代码指纹：25c50afb2b02
- 标准版本：verify-standards 1.8 / AGENTS-test 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 226 |
| 通过 | 226 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |
| 原因 | — |

> 计数口径沿用上一轮：pytest 用例数 + `node --test` 用例数 + shell 套件数（每个套件计 1）。shell 明细见下表。

## 用例数变化

- 相对上一轮：用例数与上一轮一致（226）；本轮为**第三次执行**——前两份证据分别因「新增测试计划」与「勾选 6.2」改变代码树指纹而失效，均保留在 `runs/` 下作历史。

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 91 passed / 0 failed（含 worktree 引擎与规范检查器） |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；machine 段 env 经 `.opencode/machines/101.env` + `norms/agents-defaults.yaml` 的 `machine` 段注入 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail（含本轮新增 38 个集成用例与 21 个单元用例） |

## 关键风险

- 15 个 shell 套件中 `observe-readonly.test.sh` 与 `provision-dag.test.sh` 依赖活的 101 目标机与 machine 段注入；注入不全时硬失败。属既有套件的外部依赖，非本 change 引入，已在准出记录中登记。
- 6.2「本机真实迁移核对」已执行：真实登记表已迁至 v2（5 项、`shiny-squid` 已清理）。在 master 合入并重建主 checkout 之前，全局 `and`（旧构建）会读不懂 v2 并报「版本不受支持」。
- 代码指纹口径只排除 `dev-notes/test-reports/`，不排除 `openspec/changes/` 与 `dev-notes/test-plans/`；本轮已因此重跑两次，建议后续收窄或扩大排除（已记入一致性核对报告 SUGGESTION）。
