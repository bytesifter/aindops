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
- 结论：未执行

## 明细（smoke 档可省略）

| 用例 | 结果 | 备注 |
|------|------|------|
| — | 未执行 | 本仓无标准部署入口 `deploy/deploy.sh`（`AGENTS-deploy.md` §七①） |

## 关键风险

- 未执行原因：**本 change 为规范 / skill 文本与机器脚本变更，无应用运行时产物**；andops 仓无标准部署入口，系统内层无对象。
- 记「未执行」，按 `./norms/AGENTS-deploy.md` §七不阻断闭环。
