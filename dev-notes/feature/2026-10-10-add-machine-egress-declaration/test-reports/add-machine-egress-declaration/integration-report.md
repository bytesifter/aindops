# 系统内层测试报告 —— add-machine-egress-declaration

> 环境层适用性：本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（"本仓为规范 / 工具仓，无部署、无环境层测试"）。
> 分支：`feature/add-machine-egress-declaration`（含耦合 change `fix-and-machine-provision-cache-contract`）｜ 2026-10-10。

## 结果

系统内层（经**项目标准部署入口**驱动）**未执行** —— 本仓无 `deploy/` 标准入口，且声明 `env: skip`（`and-qualify` §五 不适用）。

**失败：0**（未执行，非失败）。

## 说明

本 change 交付物为 `and-machine` skill 的脚本与规范文本；仓库显式声明无环境层。因此本项目系统内层无对象，按「不适用」记「未执行」，不阻断闭环。

与本 change 相关的**真机行为**由 `and-machine` 在共享测试机 101 上实跑（见 e2e-report 附记与对应 change 的 tasks 证据），不计入本项目环境层。

## 准出门禁留痕（and-qualify）

- **执行入口门禁**：`worktree_ops_gate.py --dir <cwt>` → `allowed: true`（分支 `feature/add-machine-egress-declaration`，非 master）。
- **change 完整性前置门禁**：`worktree_merge_check.py --completeness-only` → `add-machine-egress-declaration` **10/10**、`fix-and-machine-provision-cache-contract` **12/12**，**均 complete** → 无需人判，直接放行。
- **同步主干**：`git merge master --no-edit` → 成功（无冲突；带入库新增 `and-doctor` 等）。
- **项目部署层**：无 `deploy/` 入口 + `env: skip` → 不适用（记「未执行」）。
- **分支名归属**：本 worktree 含两个耦合 change（`fix-…` 系为解除 egress 阻塞而立），经人选定以 `feature/add-machine-egress-declaration` 为分支名，两 change 改动一并提交。

**最后更新**：2026-10-10 ｜ **版本**：1.0
