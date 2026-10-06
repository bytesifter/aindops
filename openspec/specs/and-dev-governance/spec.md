# and-dev-governance Specification

## Purpose
本项目采用 `and-dev-governance` skill（项目级开发环境看管 + 游离态固化）。其行为标准唯一权威为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

开发环境看管 skill `and-dev-governance` 的行为标准唯一权威为 skill 内部文件 `references/governance-standards.md`（随 skill 分发，双信号模型：代码对象由 git 状态驱动、会话对象由闲置时间驱动；清理/回收仅针对干净对象、游离态固化（落分支保工作）、git 拒绝即停、报告落盘）。本项目采用该 skill，其职责范围为**开发环境看管 + 游离态固化**（盘点 / 游离态固化 / 清理 / 回收 / 报告，含派生 ns 兜底回收）：feature 态固化归 `and-verify`、feature→master 合并与 master 收口提交（M 链）与变更归档归 `and-integrate`。本 spec 不再重复行为正文，仅保留本采用声明与指针。行为标准与 skill 运行时的变更 SHALL 同步维护 `references/governance-standards.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 and-dev-governance 开发环境看管能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/governance-standards.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（references/governance-standards.md）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

#### Scenario: 职责范围

- **WHEN** 查看本能力与 feature→master 合并能力的关系
- **THEN** 本 spec SHALL 声明范围为开发环境看管与游离态固化（含派生 ns 兜底回收），feature 态固化归 `and-verify`、合并/归档/M 链归 `and-integrate`，SHALL NOT 声明 feature 态固化或合并能力

#### Scenario: 游离态固化限非当前会话

- **WHEN** 判定一个游离态（`detached`）worktree 的固化归属
- **THEN** 当前会话所在的游离态 SHALL 归 `and-verify`（落分支后验证）；本能力 SHALL 只固化其他会话 / 无会话的游离态残留
