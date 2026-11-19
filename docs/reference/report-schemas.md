# 报告 schema 索引

## 1. 定位与读者

- **本文**：11 类报告 schema 的查表；契约见 [`../architecture/contracts/report.md`](../architecture/contracts/report.md)。
- **读者**：流程作者、报告消费者。
- **不覆盖**：schema 正文见 `../../skills/_shared/templates/reports/`。

## 2. 索引

| 类型 | 环 | 缝 / 位置 | 生产者 | 生命周期 | 状态 |
|---|---|---|---|---|---|
| qualify | 实现 | 实现内部 | `and-feature-qualify` | 单次 + 随分支提交 | 已建 |
| integration | 实现 | 实现 ↔ 环境 | `and-feature-admit` | T1 骨架 → T2 追加 | 已建 |
| test | 实现 | 实现 ↔ 环境 | 入口 `test` | 每次运行 | 已建 |
| governance | 环境 | 环境内部 | `and-env-tidy` | 总览 → 结果 | 已建 |
| discard | 环境 | 环境内部 | `and-feature-discard` | 总览 → 结果 | 已建 |
| audit | 全环 | 传感器 | 5 审计 | 单次 | 已建 |
| machine | 环境 / 基础设施 | 基础设施内部 | `and-machine-provision` | 单次 | 已建 |
| readiness | 环境 / 项目环境 | 项目环境就绪 | `and-env-diagnose` | 单次 | 已建 |
| definition | 定义 | 定义内部 | 待定 | 单次 / 台账 | **待 schema** |
| release | 发布 | 实现 ↔ 发布 ↔ 运营 | `and-version-release` | 单次 / 审批 → 结果 | **待 schema / 未实现** |
| operations | 运营 | 发布 ↔ 运营 | 待定 | 单次 / 事故 → 复盘 | **待 schema / 未建** |

## 3. Envelope

`time` / `app` / `entry` / `profile` / `standard_version` / `audience_faces` / `status` / `subject`。

## 4. 边界

- 不建报告生成 skill；renderer/validator 是脚本。
- 不复制受众三面 / 产物必达。
- `definition` / `release` / `operations` 为目标类型；未建类型 [禁止] 伪造成已产出。
- 类型与环的映射以本表与 [`../architecture/contracts/report.md`](../architecture/contracts/report.md) 为准，两处必须一致。

**最后更新**：2026-11-17
**版本**：3.0
**相关文件**：[../architecture/contracts/report.md](../architecture/contracts/report.md)、[../architecture/system-model.md](../architecture/system-model.md)、[../../skills/_shared/references/report-contract.md](../../skills/_shared/references/report-contract.md)
