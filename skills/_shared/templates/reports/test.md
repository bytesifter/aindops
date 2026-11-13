# test 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`；正文骨架见 `../test-report.md`。
- 消费者：`and-feature-admit` 门禁 / 人。

## envelope

按 `report-contract.md` §三；`subject` = 分支 / 迭代 + 层 + 被测单位。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/AGENTS-writing.md` §11.1）。

- 人读面：`report.md`（通过 / 失败 / 跳过、命令、环境）。
- 交接面：`summary.json`（机器读）。
- 机器读面：`summary.json`。

## sections（必填）

1. `summary.json`：`status` / `counts` / `carrier` / `code_fingerprint` / `timestamp` / `layer` / `unit`
2. `report.md`：执行命令、环境、通过 / 失败 / 跳过清单

## tables

- 层 × 被测单位：`层 | 单位 | status | counts | carrier | fingerprint`
- 失败明细：`用例 | 错误 | 证据路径`

## enums

- `status`：`pass` / `fail` / `skipped` / `not_executed`
- 层：`unit` / `systest` / `e2e` / `static`

## path

迭代内 `dev-notes/feature/<迭代>/test-reports/latest/<层>/<被测单位>/`；master 证据随 admit 档案袋 `evidence/`；回落根 `dev-notes/test-reports/<feat_dir>/latest/`。

## lifecycle

`single`，每次运行一份；证据由入口 `test --collect` 派生，[禁止] 手写 `summary.json`。

## source_template

`../test-report.md`。

**最后更新**：2026-11-13
**版本**：2.0
