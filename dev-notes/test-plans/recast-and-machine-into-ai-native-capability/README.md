# 测试计划 —— recast-and-machine-into-ai-native-capability

> 对象：`skills/and-machine/`（本 change 重定技能形态：能力单元 + observe/act + 不变量地板）。
> 分支/入口：本仓（`.opencode/skills/and-machine/` 部署副本由 `and update` 同步）。
> 目标机：测试机 `101`（`.opencode/machines/active`）。
> 编排机：Windows（`core.autocrlf=true`，脚本 CRLF 检出）。

## 一、范围与分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| **单元层** | 地板判定 / 观测只读性 / 供给 DAG / 不变量属性；脚本语法；契约校验 | 本地零基础设施（`tests/*.test.sh`、`bash -n`、`openspec validate`） |
| **系统内层（integration）** | 观测面在真机的域/owner 判定；act 护栏拒绝路径 | 对 `101` **只读/受控**驱动 |
| **端到端（e2e）** | 意图驱动回收（含日志）+ 意图驱动供给/修复；幂等；集群/就绪 | 对 `101` 实跑 `observe` / `act` / `provision` |

## 二、用例（对应 tasks）

- 单元：`tests/floor.test.sh`（G1–G6）、`tests/observe-readonly.test.sh`、`tests/provision-dag.test.sh`、`tests/invariants.test.sh`。
- 系统内：`observe`（域含 git/应用/未归类；owner 标签）；`act`（应用域/组件数据/不可逆 **拒绝**；worktree 有主拒绝）。
- e2e：`act service vacuum-journal`（日志回收 + 幂等）；`provision` 连跑两次（供给收敛 + 就绪判定）。

## 三、判定与证据落点

- 每层出报告：`dev-notes/test-reports/recast-and-machine-into-ai-native-capability/{unit,integration,e2e}-report.md`。
- 失败=0 且关键不变量成立方为通过；供给侧幂等以"连跑收敛到同一就绪态"判定。

## 四、说明（存量环境）

目标机 `101` 与供给 payload 存在**既有缺陷/漂移**（与本 change 形态重构无因果关系），验证过程中被暴露并在 e2e 报告如实记载（部分已修、部分建议另立 change）。

**最后更新**：2026-10-16 ｜ **版本**：1.0
