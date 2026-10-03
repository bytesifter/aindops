# worktree-governance Specification

## Purpose

本项目采用 `and-worktree-governance` skill（项目级 worktree 治理）。治理行为的**唯一权威标准**为 skill 内部文件 `skills/and-worktree-governance/references/governance-standards.md`（随 skill 分发，双信号模型：代码对象由 git 状态驱动、会话对象由闲置时间驱动；固化无条件、合并 feature→master 门禁自动执行、git 拒绝即停、报告落盘）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

治理 skill `and-worktree-governance` 的行为标准唯一权威为 skill 内部文件 `references/governance-standards.md`（随 skill 分发）。本项目采用该 skill，本 spec 不再重复行为正文，仅保留本采用声明与指针。行为标准与 skill 运行时的变更 SHALL 同步维护 `references/governance-standards.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 and-worktree-governance 治理能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/governance-standards.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（references/governance-standards.md）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
