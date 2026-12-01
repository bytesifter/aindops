# qualify 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`；正文骨架见 `../qualify-report.md`。
- 消费者：`aind-feature-admit` / 人。

## envelope

按 `report-contract.md` §三；`subject` = 分支 / 迭代。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：要点 + 门禁判定 + 验证下一步 + 偏差记账 + 内容面审计。
- 交接面：门禁判定表、验证步骤表、偏差表的固定列语义。
- 机器读面：无。

## sections（必填）

1. 要点
2. 门禁判定
3. 验证闭环步骤
4. 偏差记账
5. 三件套语义对齐结论
6. 内容面审计
7. 实施发现 + 去向 / 待登记清单

## sections（可选）

- 阶段耗时与目标（optional）
- 图例（optional）
- 三件套内容指纹（optional）

> 可选节 [可] 缺；出现时 [必须] 位于全部必填节之后（校验器按「必填顺序」判定，不约束可选节位置）。

## tables

- 门禁判定：`项 | 判定 | 理由`
- 验证闭环步骤：`步骤 | 结局 | 结果 / 理由`
- 偏差记账：`位置 | 偏差 | 判定依据`
- 三件套语义对齐：`迭代 | 链覆盖 | 结论 | 理由`
- 内容面审计：`迭代 | 内容面 | 审计 skill | 结论 | 报告路径`

## enums

- 判定：`pass` / `fail` / `skipped` / `not_executed` / `undecidable`
- 步骤结局：`执行` / `不适用` / `阻塞`

## path

迭代内 `dev-notes/feature/<迭代>/test-reports/`。

## lifecycle

`single`；随验证产物提交并推送；后续更正只追加「更正」行。

## source_template

`../qualify-report.md`。

**最后更新**：2026-11-13
**版本**：2.0
