# 测试计划 relocate-app-artifacts-out-of-machine

- 时间：2026-10-09 23:05:00
- 应用：andops
- 分支：feature/relocate-app-artifacts-out-of-machine
- 档位（profile）：delivery

## 决策摘要

本变更为**机器域 / 应用域归属收敛**：把应用制品（构建基础镜像 seed、应用镜像清理）移出 `and-machine`；三方 skill 职责调整（`and-qualify`/`and-admit` 加可选预热、`and-tidy` 加制品/缓存占用分析与经入口清理）；同步规范 `AGENTS-deploy` / `glossary` / `safety-redlines` / 治理报告模板与机器声明面。**无应用运行时产物、本仓无标准部署入口**（`deploy/deploy.sh` 不存在）。

## 分层映射与通过标准

| 层 | 是否验证 | 通过标准 |
|----|---------|---------|
| 单元（unit） | 需要 | 全量共享单测套件通过（`pytest skills/_shared/tests`）；规范一致性检查器 `check_norms.py` errors=0；副本同步 `check_skill_copy_sync.py` 0 不一致；机器 skill 脚本 `bash -n` 全通过；精确 grep 无 `BASE_IMAGES` / `基础镜像`；101 只读 `check.sh` 全 PASS |
| 环境相关层 | 不适用（本仓 `.opencode/andops.yaml` 声明 `env: skip`，无环境层） | — |

## 覆盖取舍

- 按「验证成本 × 风险」：本变更风险集中在**规范与 skill 行为标准的一致性**（机器面是否仍含应用制品、规范是否自洽、副本是否同步），用单元层（共享检查器 + 单测 + grep + 只读校验）覆盖；
- 环境相关层无对象（本仓无应用运行时产物、无标准部署入口），按需豁免，不阻断闭环；
- 101 只读校验（`check.sh`）作为**机器脚本变更**的旁证，只读、无写操作。
