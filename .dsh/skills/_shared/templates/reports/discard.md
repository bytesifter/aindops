# discard 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`。
- 消费者：人 / `aind-feature-discard` 自身。

## envelope

按 `report-contract.md` §三；`subject` = 候选清单 / 废弃轮次。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：候选归纳 + 人挑选 + 删除结果。
- 交接面：候选 / 授权 / 复验 / 删除表的固定列。
- 机器读面：无。

## sections（必填）

1. 要点
2. 候选清单
3. 逐个归纳（主要内容 + 丢失清单 + 是否已被取代）
4. 人挑选 / 授权
5. 逐对象复验
6. 删除结果
7. 异常

## tables

- 候选：`对象 | 类型 | 主要内容 | 丢失清单 | 是否已被取代`
- 授权：`对象 | 授权人 | 理由 | 档位`
- 复验 / 删除：`对象 | 复验结果 | 结果 | 备注`

## enums

- 授权档：`甲` / `乙` / `丙`
- 结果：`已删` / `保留` / `跳过(原因)`

## path

`dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md`。

## lifecycle

`overview-then-result`：候选与总览先落，结果补落。

## source_template

无独立正文模板；本 schema 即骨架，复杂正文可借用 `../governance-report.md` 的表格体例。

**最后更新**：2026-11-13
**版本**：2.0
