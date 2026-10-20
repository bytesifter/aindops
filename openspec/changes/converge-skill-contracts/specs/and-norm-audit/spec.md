# Spec Delta

## REMOVED Requirements

### Requirement: 八维度审计范围

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；确定性检查由 `skills/_shared/tests/check_norms.py` 承担；本 spec 只保留采用声明与指针。

### Requirement: 确定性与语义分离

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；确定性检查由 `skills/_shared/tests/check_norms.py` 承担；本 spec 只保留采用声明与指针。

### Requirement: 依据规范自身元规则

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 报告判定板与判定态

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 报告证据强度与三分区准入

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 只读报告

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 手动触发与边界

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 审计层级与范围

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

### Requirement: 判定依据指向规范正文

**Reason**: 行为规则已迁至 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-norm-audit/references/audit-dimensions.md`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-norm-audit` skill（规范体系自审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；确定性检查由 `skills/_shared/tests/check_norms.py` 承担。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/audit-dimensions.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-norm-audit` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/audit-dimensions.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/audit-dimensions.md`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
