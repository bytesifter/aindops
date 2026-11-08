# 端到端测试报告 extend-machine-observability-and-cpu-cap

- 时间：2026-10-18 17:31:13
- 应用：andops
- 分支：feature/extend-machine-observability-and-cpu-cap
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.7

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：不适用
- 结论：不适用（已声明 skip）

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| — | 不适用 | 本仓 `.opencode/andops.yaml` 声明 `env: skip`（规范 / 工具仓，无环境层） |

## 关键风险

- 不适用原因：andops 为规范 / 工具仓，`.opencode/andops.yaml` 的 `env: skip` 声明**无环境层**，无标准部署入口 `deploy/deploy.sh`；本 change 亦无应用运行时产物。
- 记「不适用（已声明 skip）」，按 `references/verify-standards.md` §五与 `./norms/AGENTS-deploy.md` 不阻断闭环。
- 注：本 change 的「谁在吃机器」端到端取证（`7.2` / `7.3`）与归因可行性（`3.1` / `3.4`）须在 `101` 维护窗口内跑一次构建，证据将并入 `unit-report.md`（与既有机器域取证口径一致）。
