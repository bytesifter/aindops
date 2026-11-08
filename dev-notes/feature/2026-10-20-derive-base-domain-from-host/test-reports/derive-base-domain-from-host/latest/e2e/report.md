# 端到端测试证据 derive-base-domain-from-host / 整个项目

- 时间：—
- 层：e2e
- 应用：整个项目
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
| 原因 | 已声明 `env: "skip"`（无部署域、无运行时产物）；端到端无对象 |

## 用例数变化

- 相对上一轮：不适用（该层从未执行）

## 关键风险

- 外部入口 host 的真实可达性依赖下游 `mynewapi` / `myagent` 的入口改造与重部署（已登记承接项），不在本仓端到端范围。
