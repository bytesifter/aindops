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

#### Scenario: 合并能力作为采用范围

- **WHEN** 行为标准（references/governance-standards.md）增加 feature→master 自动合并能力
- **THEN** 本 spec 保持指针声明不变，合并能力的采用由「合并能力采用声明」需求声明，行为正文只在 skill 内部文件维护

### Requirement: 合并能力采用声明

本项目采用 `and-worktree-governance` 治理能力的 feature→master 自动合并：治理 SHALL 在合并门禁通过后自动执行 feature→master 合并，替代「仅标注待合并、交人工审核」。合并门禁判据（含测试完整性「计划承诺→报告兑现」）与执行细则的唯一权威为 skill 内部 `references/governance-standards.md`，本 spec SHALL NOT 复述行为规则正文，仅保留本采用声明与指针。

#### Scenario: 采用声明指向合并能力

- **WHEN** 查看本项目治理能力是否包含 feature→master 自动合并
- **THEN** 本 spec 的采用声明描述为「合并门禁自动合并」，行为判据正文指向 skill 内部 `references/governance-standards.md`

#### Scenario: 合并门禁判据变更不同步 spec

- **WHEN** `references/governance-standards.md` 中的合并门禁判据（如测试完整性判据）变更
- **THEN** 本 spec 本体 SHALL 保持采用声明与指针不变，判据正文变更只维护在 skill 内部文件，不产生 spec delta
