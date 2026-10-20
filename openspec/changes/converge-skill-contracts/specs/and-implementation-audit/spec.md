# Spec Delta

## REMOVED Requirements

### Requirement: 四类声明源运行时抽取

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: config.yaml context 为第一声明源精确对照

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 双向对照与四态判定

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 代码风格规则可机检对照

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 审计边界——不审代码质量

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 只读报告不自动修

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 手动触发与作用域边界

**Reason**: 行为规则已迁至 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-implementation-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-implementation-audit` skill（程序项目实现侧审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/audit-criteria.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-implementation-audit` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/audit-criteria.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/audit-criteria.md`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
