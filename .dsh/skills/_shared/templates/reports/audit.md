# audit 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`。
- 消费者：人 / 流程。

## envelope

按 `report-contract.md` §三；`subject` = 被审计对象（规范 / 设计 / 实现 / change / 文章）。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：判定板 + findings + 结论。
- 交接面：findings 表固定列。
- 机器读面：无。

## sections（必填）

1. 定位与输入
2. 判定板（维度 / 结果）
3. findings（逐条证据）
4. 覆盖缺口
5. 结论

## tables

- 判定板：`维度 | 结果 | 依据`
- findings：`编号 | 维度 | 证据 | 判定 | 建议`

## enums

- 判定：`CRITICAL` / `SUGGESTION` / `INFO`
- 结果：`通过` / `存疑` / `失败`

## path

按各审计 skill 的 references；本 schema 只约定结构，不覆盖各自落点。

## lifecycle

`single`。

## source_template

`../design-audit-report.md` / `../implementation-audit-report.md` / `../norm-audit-report.md` / `../upstream-audit-report.md`（按审计类型选择；本 schema 是其公共 envelope）。

**最后更新**：2026-11-13
**版本**：2.0
