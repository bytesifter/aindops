# readiness 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`。
- 消费者：项目接入者 / 人。

## envelope

按 `report-contract.md` §三；`subject` = 项目 / 五面。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：五面结论 + 修复 / 整备建议。
- 交接面：面 / 状态 / 原因表。
- 机器读面：无。

## sections（必填）

1. 要点
2. 五面诊断（配置 / skill / 机器 / 项目实现 / 制品）
3. 修复（仅配置问题）
4. 整备（经入口）
5. 复检
6. 结论

## tables

- 五面：`面 | 状态 | 原因 | 修复 / 引导`

## enums

- 面状态：`green` / `red` / `skipped`
- 结论：`就绪` / `未就绪` / `部分就绪`

## path

按 `aind-env-diagnose` 的就绪报告落点；本 schema 只约定结构。

## lifecycle

`single`；修复后复检为绿才算完成。

## source_template

无独立正文模板；本 schema 即骨架。

**最后更新**：2026-11-13
**版本**：2.0
