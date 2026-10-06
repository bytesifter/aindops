# and-integrate Specification

## Purpose

本项目采用 `and-integrate` skill（master 侧集成收口）。集成行为的唯一权威标准为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 集成 skill 采用声明

本项目采用 `and-integrate` skill：在 master worktree 内完成变更收口闭环——合并门禁判定、feature→master 合并、推送 master、change 归档、固化 master（M 链收口提交）。它是唯一写主干的 skill。执行上下文门禁、合并门禁判据与执行细则的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文，仅保留采用声明与指针。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 master 侧集成收口能力
- **THEN** 本 spec 存在且声明采用 `and-integrate` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: 执行上下文门禁

`and-integrate` 的执行入口为 **master worktree**，操作对象为 feature 分支（合并）、master（M 链收口）、change（归档）。当前会话位于非 master worktree 时 SHALL 拒绝执行并报告。

#### Scenario: 非 master worktree 拒绝

- **WHEN** 在非 master worktree 的会话中调用 and-integrate
- **THEN** skill SHALL 停下并报告「集成须在 master worktree 执行」

#### Scenario: master worktree 放行

- **WHEN** 在 master worktree 的会话中调用 and-integrate
- **THEN** skill SHALL 继续执行集成流程

### Requirement: 合并门禁消费验证证据

`and-integrate` SHALL 在 feature→master 合并前执行合并门禁判定，判据数据源为 `and-verify` 产出的测试报告（`dev-notes/test-reports/<feature>/`）与测试计划（`dev-notes/test-plans/<feature>/`）。门禁未通过 SHALL NOT 合并，且 SHALL 将未通过原因记入报告。

#### Scenario: 门禁通过才合并

- **WHEN** feature 分支的合并门禁判定通过
- **THEN** skill SHALL 执行 feature→master 合并

#### Scenario: 门禁未过不合并

- **WHEN** 合并门禁判定未通过（如测试报告缺失 / 有失败）
- **THEN** skill SHALL NOT 合并，并记录未合并原因

### Requirement: master 收口提交（M 链）

`and-integrate` SHALL 在 feature→master 合并与 change 归档完成后，对 master 工作区执行收口提交（M 链）：master 工作区存在未提交改动且项目级无 in-progress change（存在 complete/archived change 锚点）时，SHALL 提交 master 工作区并推送 master。

#### Scenario: 归档后 master 收口

- **WHEN** 合并与归档完成、master 工作区有未提交改动、且项目无 in-progress change
- **THEN** skill SHALL 提交 master 工作区并推送 master

#### Scenario: 有 in-progress change 不收口

- **WHEN** 项目存在 in-progress change（迭代在飞）
- **THEN** skill SHALL NOT 提交 master 主干，并记录不收口原因

### Requirement: 合并后归档

`and-integrate` SHALL 在 feature 分支合并进 master 后执行 change 归档（openspec 归档流程）；合并未完成 SHALL NOT 归档。

#### Scenario: 合并后归档

- **WHEN** feature 分支已合并进 master
- **THEN** skill SHALL 执行该 change 的归档流程

#### Scenario: 未合并不归档

- **WHEN** feature 分支尚未合并进 master
- **THEN** skill SHALL NOT 归档该 change
