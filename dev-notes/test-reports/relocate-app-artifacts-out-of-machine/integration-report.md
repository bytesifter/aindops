# 系统内测试报告 relocate-app-artifacts-out-of-machine

- 时间：2026-10-09 23:01:47
- 应用：andops
- 分支：feature/relocate-app-artifacts-out-of-machine
- 档位（profile）：delivery
- 标准版本：references/verify-standards.md 1.5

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

- 不适用原因：andops 为规范 / 工具仓，`.opencode/andops.yaml` 的 `env: skip` 声明**无环境层**；本 change 亦无应用运行时产物。
- 记「不适用（已声明 skip）」，按 `references/verify-standards.md` §五与 `./norms/AGENTS-deploy.md` 不阻断闭环。
