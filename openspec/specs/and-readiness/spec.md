# and-readiness Specification

## Purpose
TBD - created by archiving change add-env-diagnosis. Update Purpose after archive.

## Requirements

### Requirement: 机器底座只读转述面

`and-readiness` 的机器面 SHALL 在"经入口就绪读面 `check --json` 观测环境就绪"之外，**只读转述**机器底座判定（`and-machine check` 的逐项结论），使"上游环境（如宿主供给）变化 → 目标机症状"在就绪度报告中可见。[必须] **只读、不抢判者**：机器底座就绪的权威仍归 `and-machine`；本 skill SHALL NOT 自行动机器（供给 / 修复 / 回收）、SHALL NOT 重新判定机器底座。

#### Scenario: 转述机器底座结论

- **WHEN** 执行 `and-readiness` 自检，且当前项目可用 `and-machine`（andops 本仓）
- **THEN** 机器面 SHALL 呈现机器底座的只读结论（含出网 / 解析等项），并按 绿 / 红 / 跳过 + 原因 计入就绪度报告

#### Scenario: 下游项目跳过

- **WHEN** 当前项目非 andops（`and-machine` 为「仅本仓」、不可用）
- **THEN** 机器底座转述面 SHALL 记**跳过（不适用）** + 原因，SHALL NOT 因此判红、SHALL NOT 报错中断

#### Scenario: 只读且不抢判者

- **WHEN** 机器底座结论与入口就绪读面结论不一致
- **THEN** 本 skill SHALL 仅**并列呈现**两者、SHALL NOT 自行改判、SHALL NOT 对目标机发起任何写动作
