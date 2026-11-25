# 报告契约

## 1. 定位与读者

- **本文**：报告契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/report-contract.md`](../../../skills/_shared/references/report-contract.md)。
- **读者**：流程作者、报告消费者、审计者。
- **不覆盖**：报告 schema 正文、renderer 实现、具体报告内容。

## 2. 报告 = envelope + schema + content + renderer + lifecycle

- **Envelope**：时间 / 应用 / 入口 / 档位 / 标准版本 / 受众三面 / 状态。
- **Schema**：小节 / 表格列 / 必填字段 / 状态闭集；按报告类型（环 / 缝）定义，见 `../../../skills/_shared/templates/reports/`。
- **Content**：事实、判定、理由、取舍；归流程。
- **Renderer/Validator**：`../../../skills/_shared/report.py` 只做机械渲染与结构校验。
- **执行点**：`report.py validate` 只校验 JSON 报告；markdown 正文骨架由 [`../../../skills/_shared/tests/check_report_schema.py`](../../../skills/_shared/tests/check_report_schema.py) 的 `--type <type>` 校验（准出前置）。
- **Lifecycle**：单次 / T1-T2 / 总览-结果；提交推送、归档冻结、失败即证据。

## 3. 报告类型与环

| 类型 | 环 | 缝 / 位置 | 生产者 | 状态 |
|---|---|---|---|---|
| qualify | 实现 | 实现内部 | `and-feature-qualify` | 已建 |
| integration | 实现 | 实现 ↔ 环境 | `and-feature-admit` | 已建 |
| test | 实现 | 实现 ↔ 环境 | 入口 `test` | 已建 |
| governance | 环境 | 环境内部 | `and-env-tidy` | 已建 |
| discard | 环境 | 环境内部 | `and-feature-discard` | 已建 |
| audit | 全环 | 传感器 | 5 审计 | 已建 |
| machine | 环境 / 基础设施 | 基础设施内部 | `and-machine-provision` | 已建 |
| readiness | 环境 / 项目环境 | 项目环境就绪 | `and-env-diagnose` | 已建 |
| definition | 定义 | 定义内部 | 待定 | **待 schema** |
| release | 发布 | 实现 ↔ 发布 ↔ 运营 | 发布能力（未实现） | **待 schema / 未实现** |
| operations | 运营 | 发布 ↔ 运营 | 待定 | **待 schema / 未建** |

## 4. 1.3 目标新增

- `definition`：需求 / 方案 / 能力升级的接受、拒绝、暂缓与证据；schema 待后续 change 补齐。
- `release`：候选制品、审批、生产验证、回滚；发布环未建，先登记目标。
- `operations`：监控、事故、反馈、复盘；运营环未建，先登记目标。

新增类型 [必须] 在 `reference/report-schemas.md` 登记；未建类型的报告 [禁止] 伪造成已产出。

## 5. 边界

- 不建报告生成 skill；渲染 / 校验是机械层，正文判断归流程。
- 不复制受众三面与产物必达；只引用 `norms/core/AGENTS-writing.md` §11.1 与 `skills/_shared/references/base-definition.md` §二。
- 报告类型与环的映射是唯一的一份；其他页只指针引用本表。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）、[../report-schemas.md](../report-schemas.md)（报告 schema 索引）
