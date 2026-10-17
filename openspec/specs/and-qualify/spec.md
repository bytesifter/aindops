# and-qualify Specification

## Purpose
TBD - created by archiving change embed-change-code-consistency-in-qualify. Update Purpose after archive.

## Requirements

### Requirement: 一致性核对时机与对象

`and-qualify` SHALL 在准出闭环中，于**同步主干与冲突解决之后**、**部署之前**，对前置门禁已判定的「分支携带的 changes」执行 change 声明与代码的一致性核对。核对对象 SHALL 由宿主逐个喂入，SHALL NOT 在核对内部交互式选择 change。当 change 列表为空时，SHALL 记「不适用（无关联 change）」并继续闭环，SHALL NOT 以空列表阻断。

#### Scenario: 代码定型后、部署前执行

- **WHEN** 准出闭环已完成同步主干（merge master）与冲突解决
- **THEN** skill SHALL 在部署步骤之前执行 change 声明与代码的一致性核对，使核对对象为最终要合并的内容

#### Scenario: 多 change 逐个核对

- **WHEN** 前置门禁判定的分支携带 changes 多于一个
- **THEN** skill SHALL 逐个喂入核对，SHALL NOT 交互式提示选择 change

#### Scenario: 无关联 change 判不适用

- **WHEN** 前置门禁判定的分支携带 changes 列表为空
- **THEN** skill SHALL 记「不适用（无关联 change）」并继续后续步骤，SHALL NOT 阻断闭环

### Requirement: 一致性核对判定与停止

一致性核对 SHALL 按 finding 的**证据强度**判定：仅**引用了具体 `<file>:<lines>` 证据的 CRITICAL** 判为停下（目标塌）；其余 finding（含无位置证据的 CRITICAL、WARNING、SUGGESTION）SHALL 记账并继续闭环。停下时 skill SHALL 停 + 报告 + 不推送分支 + 交人消解，SHALL NOT 自动修改代码或 change 产物。

#### Scenario: 带位置的 CRITICAL 停下

- **WHEN** 核对报出引用了具体 `<file>:<lines>` 的 CRITICAL finding
- **THEN** skill SHALL 停下并报告该位置、交人消解，SHALL NOT 推送分支

#### Scenario: 无位置证据的 finding 记账继续

- **WHEN** 核对报出的 CRITICAL 未引用具体位置，或仅报出 WARNING / SUGGESTION
- **THEN** skill SHALL 将其记账进核对报告并继续后续步骤，SHALL NOT 因此停下

#### Scenario: 人消解后重跑准出

- **WHEN** 因带位置的 CRITICAL 停下后人工完成消解
- **THEN** skill SHALL 允许重新执行整个准出闭环，SHALL NOT 提供跳过一致性核对的路径

### Requirement: 一致性核对报告产物

一致性核对 SHALL 产出报告，落 `dev-notes/test-reports/<feature>/`，并随准出产物一并提交推送。该报告 SHALL NOT 作为 `and-admit` 合并门禁（G3 测试完整性）的输入。

#### Scenario: 报告随准出产物提交

- **WHEN** 一致性核对执行完成
- **THEN** `dev-notes/test-reports/<feature>/` 下 SHALL 存在核对报告，且于准出产物提交时一并提交并推送

#### Scenario: 不进合并门禁

- **WHEN** `and-admit` 判定 G3 测试完整性
- **THEN** SHALL 只消费既有的分层测试报告，SHALL NOT 消费一致性核对报告
