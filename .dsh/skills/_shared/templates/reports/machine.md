# machine 报告 schema

- 类型：报告 schema（按缝）
- 权威：本文件定义本节 schema；envelope / 生命周期 / 校验见 `../../references/report-contract.md`。
- 消费者：`aind-env-diagnose` / 人。

## envelope

按 `report-contract.md` §三；`subject` = 机器名。

## audience

**受众面**：人读面 / 交接面 / 机器读面（三面定义见 `norms/core/AGENTS-writing.md` §11.1）。

- 人读面：结果摘要 + 关键观测。
- 交接面：机器可读 JSON。
- 机器读面：JSON。

## sections（必填）

1. 结果（action / machine / rc）
2. 能力单元 / 拓扑序
3. 观测（域 / owner / 建议机制）
4. 执行（机制 / 操作 / 目标）
5. 异常 / 未归类对象

## tables

- 能力单元：`单元 | pre | risk | 结果`
- 观测：`对象 | 域 | owner | 建议机制 | 可逆性`

## enums

- `status`：`pass` / `fail` / `skip` / `blocked`
- action：`provision` / `repair` / `observe` / `act` / `retire`

## path

按 `aind-machine-provision` 的机器结果落点；本 schema 只约定结构。

## lifecycle

`single`；每个动作一份机器可读结果，写动作留痕。

## source_template

无独立正文模板；本 schema 即骨架。

**最后更新**：2026-11-13
**版本**：2.0
