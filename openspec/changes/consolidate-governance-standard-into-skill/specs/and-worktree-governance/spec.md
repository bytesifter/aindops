# Spec Delta

## REMOVED Requirements

### Requirement: 项目治理锚点与范围
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: master worktree 执行入口
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 项目全量盘点与对象关联
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 项目总览先行（看清）
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 双信号驱动模型
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: change 状态门控处置
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 固化逻辑（无条件）
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 代码对象终端态清理
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 会话闲置回收
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 未合并对象处置
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 合并边界（feature→master 是审核能力）
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 无异常连续执行
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: git 拒绝即停与冲突处理
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: 治理报告落盘
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: master 工作区提交
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: master 工作区提交的推送边界
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

### Requirement: change 归档执行
**Reason**: 行为标准唯一权威迁移至 skill 内部 `references/governance-standards.md`，spec 不再重复行为正文
**Migration**: 行为标准见 skill 内部 `references/governance-standards.md`；spec 仅保留采用声明与指针

## ADDED Requirements

### Requirement: 行为标准权威指针

治理 skill `and-worktree-governance` 的行为标准唯一权威为 skill 内部文件 `references/governance-standards.md`（随 skill 分发）。本项目采用该 skill，`openspec/specs/and-worktree-governance/spec.md` 不再重复行为正文，仅保留本采用声明与指针。行为标准与 skill 运行时的变更 SHALL 同步维护 `references/governance-standards.md`，spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 and-worktree-governance 治理能力
- **THEN** spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/governance-standards.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（references/governance-standards.md）变更
- **THEN** spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
