# Spec Delta

## REMOVED Requirements

### Requirement: 规范引导发现

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 自动抽取文档模型（门禁）

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 三关校验

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 根 AGENTS.md 指针式入口

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 报告口径与只读不自动修

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 手动触发与作用域边界

**Reason**: 行为规则已迁至 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-design-system-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-design-system-audit` skill（程序项目设计文档体系合理性校验）。其行为标准唯一权威为 skill 内部文件 `skills/and-design-system-audit/references/audit-criteria.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/audit-criteria.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-design-system-audit` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/audit-criteria.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/audit-criteria.md`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
