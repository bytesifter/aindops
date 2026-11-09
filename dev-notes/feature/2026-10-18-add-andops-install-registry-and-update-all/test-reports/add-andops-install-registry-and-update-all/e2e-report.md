# 端到端测试报告 —— add-andops-install-registry-and-update-all

- **层**：端到端（本地手工 smoke；目标环境不适用）
- **档位（profile）**：delivery
- **标准版本**：1.7
- **分支**：feature/add-andops-install-registry-and-update-all
- **执行方式**：临时目录 + 临时 `ANDOPS_HOME` 手工执行（真实 CLI 进程）
- **用例数**：1
- **通过**：1
- **失败**：0
- 失败：0（门禁解析字段）
- **跳过**：0
- **覆盖率**：不适用（手工场景 smoke）
- **结论**：通过（本地 smoke）

## 环境说明

本仓 `.opencode/andops.yaml` 声明 `env: "skip"`（规范 / 工具仓，无部署、无目标环境）。本层以临时目录中的完整用户旅程作为本地 e2e smoke，验证命令衔接与副作用边界；目标环境 e2e 不适用（已声明 skip）。真实 `D:\code` 多项目迁移按 change 边界不在本次执行。

## 明细

| 步骤 | 结果 | 断言 |
|------|------|------|
| `and init --repo <临时源> --yes` | PASS | 部署成功并写入登记表；AGENTS / command / skills / manifest 落地 |
| `and update --yes` | PASS | 已登记项目更新成功；`registeredAt` 保留、`lastUpdatedAt` 刷新 |
| `and list` | PASS | 列出登记项与安装状态；零写入 |
| `and forget <project>` | PASS | 只移除登记索引，项目文件保留 |
| 重新 `and update --yes` | PASS | 已装未登记项目自动重新登记 |
| `and update --all --dry-run --json` | PASS | 输出可解析 JSON；项目树与登记表不变；不创建 `ANDOPS_HOME` |
| `and update --all --yes` | PASS | 批量更新成功；汇总计数正确；登记时间戳刷新 |
| 第二次 `and update --yes` | PASS | 项目文件不变（幂等）；退出码 0 |

## 关键风险

- 手工 smoke 只覆盖单机临时目录，不覆盖真实 `D:\code` 项目的旧命名、脏工作区、worktree 与自定义 AGENTS；这些由迁移步骤与 `--all --dry-run` 复核承担。
- 目标环境（部署、跨机、权限）不适用（`env: "skip"`）；本地 smoke 不构成目标环境 e2e。
- 交互确认的真实 TTY 文案不在 smoke 范围；取消路径已由系统内用例覆盖。

**最后更新**：2026-10-18 ｜ **版本**：1.1
