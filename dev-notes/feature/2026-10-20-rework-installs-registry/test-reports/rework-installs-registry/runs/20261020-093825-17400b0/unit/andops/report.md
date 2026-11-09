# 单元测试证据 rework-installs-registry / andops

- 时间：2026-10-20 09:31:36 ~ 09:38:25
- 层：unit
- 应用：andops（未启用部署域 → 整个项目视为 1 个单位）
- 分支：feature/rework-installs-registry
- 档位（profile）：delivery
- 代码指纹：17400b01ca14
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

- 相对上一轮：首轮（同一分支的上一份证据因新增测试计划改变代码树指纹而作废重跑，见 `runs/20261020-092848-fb0d305`）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | 通过 | 91 passed / 0 failed（含 worktree 引擎与规范检查器） |
| `python -m pytest skills/and-article-validate/tests -q` | 通过 | 26 passed / 0 failed |
| shell 套件 15 个（`skills/*/tests/*.test.sh`） | 通过 | 15/15 rc=0；machine 段 env 经 `.opencode/machines/101.env` + `norms/agents-defaults.yaml` 的 `machine` 段注入 |
| `cd cli && npm test`（`tsc` 构建 + `node --test`） | 通过 | 94 tests / 94 pass / 0 fail（含本轮新增 38 个集成用例与 21 个单元用例） |

## 关键风险

- 15 个 shell 套件中 `observe-readonly.test.sh` 与 `provision-dag.test.sh` 依赖活的 101 目标机与 machine 段注入；注入不全时硬失败。属既有套件的外部依赖，非本 change 引入，已在准出记录中登记。
- 6.2「本机真实迁移核对」的写入半步经人判留到合并并在主 checkout 重建后执行；本证据不覆盖该操作步骤。
- 本证据绑定的是含 `dev-notes/test-plans/rework-installs-registry/` 的代码树（指纹不排除 test-plans）；上一份以 `fb0d3052` 为指纹的证据因此失效并已重跑。
