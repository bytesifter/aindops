# 系统内测试报告 decouple-openspec-charter-andops

- 时间：2026-10-08 16:07:22
- 应用：338194
- 分支：feature/decouple-openspec-charter-andops
- 档位（profile）：delivery
- 标准版本：1.4

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：未测量
- 结论：未执行

## 关键风险

- 本仓未声明活跃环境（`.opencode/andops.yaml` 的 `active` 为占位符），且无标准部署入口 `deploy/deploy.sh`；本变更无运行时产物 → 系统内层「不适用」（记「未执行」，不阻断闭环）。
