# 报告契约

## 1. 定位与读者

- **本文**：报告契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/report-contract.md`](../../../skills/_shared/references/report-contract.md)。
- **读者**：流程作者、报告消费者、审计者。
- **不覆盖**：报告 schema 正文、renderer 实现、具体报告内容。

## 2. 报告 = envelope + schema + content + renderer + lifecycle

- **Envelope**：时间 / 应用 / 入口 / 档位 / 标准版本 / 受众三面 / 状态；共享契约。
- **Schema**：小节 / 表格列 / 必填字段 / 状态闭集；按报告类型（缝）定义，见 `../../../skills/_shared/templates/reports/`。
- **Content**：事实、判定、理由、取舍；归流程。
- **Renderer/Validator**：`../../../skills/_shared/report.py` 只做机械渲染与结构校验。
- **Lifecycle**：单次 / T1-T2 / 总览-结果；提交推送、归档冻结、失败即证据。

## 3. 八类报告

qualify / integration / test / governance / discard / audit / machine / readiness；逐类 schema 见 `../../../skills/_shared/templates/reports/`。

## 4. 边界

- 不建报告生成 skill；渲染/校验是机械层，正文判断归流程。
- 不复制受众三面与产物必达；只引用 `norms/AGENTS-writing.md` §11.1 与 `skills/_shared/references/base-definition.md` §二。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[README.md](README.md)（契约族导航）、[../system-model.md](../system-model.md)（系统模型）
