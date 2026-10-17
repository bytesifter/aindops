# 集成测试报告 align-skill-naming

- 时间：2026-10-17 13:50:15
- 应用：andops
- 分支：feature/align-skill-naming
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：0
- 通过：0
- 失败：0
- 覆盖率：—
- 结论：未执行

## 明细

（未执行，无明细。）

## 关键风险

- 本仓 `.opencode/andops.yaml` 声明 **`env: "skip"`**（规范 / 工具仓，无部署、无环境层测试）；且**无标准入口** `deploy/deploy.sh` → 就绪三态①「未声明」→ **不适用**。故系统内 / 集成层无环境可跑，按「未执行」记账（不阻断闭环）。
