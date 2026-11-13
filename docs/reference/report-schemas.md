# 报告 schema 索引

## 1. 定位与读者

- **本文**：8 类报告 schema 的查表；契约见 [`../architecture/contracts/report.md`](../architecture/contracts/report.md)。
- **读者**：流程作者、报告消费者。
- **不覆盖**：schema 正文见 `../../skills/_shared/templates/reports/`。

## 2. 索引

| 类型 | 缝 / 线 | 生产者 | 生命周期 |
|---|---|---|---|
| qualify | 交付内部 | `and-feature-qualify` | 单次 + 随分支提交 |
| integration | 交付 ↔ 环境 | `and-feature-admit` | T1 骨架 → T2 追加 |
| test | 交付 ↔ 环境 | 入口 `test` | 每次运行 |
| governance | 环境内部 | `and-env-tidy` | 总览 → 结果 |
| discard | 环境内部 | `and-feature-discard` | 总览 → 结果 |
| audit | 知识线 | 5 审计 | 单次 |
| machine | 环境 ↔ 机器 | `and-machine-manage` | 单次 |
| readiness | 环境 ↔ 项目 | `and-env-ready` | 单次 |

## 3. Envelope

`time` / `app` / `entry` / `profile` / `standard_version` / `audience_faces` / `status` / `subject`。

## 4. 边界

- 不建报告生成 skill；renderer/validator 是脚本。
- 不复制受众三面 / 产物必达。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../architecture/contracts/report.md](../architecture/contracts/report.md)、[../../skills/_shared/references/report-contract.md](../../skills/_shared/references/report-contract.md)
