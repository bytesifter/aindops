# 系统内测试证据 derive-base-domain-from-host / andops

- 时间：—
- 层：systest
- 应用：andops
- 分支：feature/derive-base-domain-from-host
- 档位（profile）：delivery
- 代码指纹：5acc741aa858
- 标准版本：verify-standards 1.8 / AGENTS-test 2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | — |
| 通过 | — |
| 失败 | — |
| 错误 | — |
| 跳过 | — |
| 未执行 | 全部 |
| 结论 | not_executed |
| 原因 | 已声明 `env: "skip"`（无部署域、无标准入口、无运行时产物），环境层不适用 |

## 用例数变化

- 相对上一轮：不适用（该层从未执行）

## 关键风险

- 本仓为规范 / 工具仓，无 `deploy/deploy.sh` 与应用运行时；环境层证据按「不适用」记账，不阻断准出闭环。
