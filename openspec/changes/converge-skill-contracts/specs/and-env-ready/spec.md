# Spec Delta

## REMOVED Requirements

### Requirement: 项目诊断 skill 采用声明

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

### Requirement: 可分发

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

### Requirement: 作用对象（宽诊断）

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

### Requirement: 能力边界（诊断宽 · 修复窄 · 不修能力）

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

### Requirement: 整备与声明生成

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

### Requirement: 就绪度报告

**Reason**: 行为规则已迁至 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-env-ready/references/readiness-standards.md`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-env-ready` skill（项目智能诊断与配置自理）。其行为标准唯一权威为 skill 内部文件 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/readiness-standards.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-env-ready` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/readiness-standards.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/readiness-standards.md`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
