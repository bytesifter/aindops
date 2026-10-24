# 测试计划 —— add-derived-residue-reconciliation

> 对象：机器域退出 ns（`act.sh` / `floor.lib.sh`）+ tidy 集群侧对账义务 + discard 载体/残留二分 + 治理报告新契约小节。
> 目标机：无（`env: "skip"`，`.opencode/andops.yaml` 声明；本仓为规范 / 工具仓，无部署、无环境层）。
> 目的：ns 选择性删除恒拒；派生残留有识别（tidy 只读）有回收（discard 经入口）；盲跑显性化。

## 分层

| 层 | 覆盖 | 手段 |
|----|------|------|
| 单元（需要） | 机器域 floor 判定（ns 恒拒四态 / 闭集无 delete-ns / invariants 属性 / provision DAG）+ `_shared` 契约检查器（skill-contracts / norms / copy-sync） | `skills/and-machine-manage/tests/*.test.sh`、`pytest skills/_shared/tests` |
| 系统内（不需要） | —— | **理由：已声明 `env: skip`，无标准入口、无运行时产物**（`AGENTS-deploy.md` §七①：无运行时产物 → 不适用） |
| 端到端（不需要） | —— | **理由：同上，无环境层可验** |

## 判定

单元层全绿（各 shell 套件失败=0、pytest 0 失败）即通过；系统内 / 端到端按声明「不需要」，证据记 `not_executed` + 原因。

**最后更新**：2026-10-24 ｜ **版本**：1.0
