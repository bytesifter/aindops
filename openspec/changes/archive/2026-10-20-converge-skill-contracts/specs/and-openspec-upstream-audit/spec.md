# Spec Delta

## REMOVED Requirements

### Requirement: proposal 上游引用完整性

**Reason**: 行为规则已迁至 `skills/and-openspec-upstream-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。同时删除写死「三层」的表述，统一为运行时抽取。
**Migration**: 行为标准见 `skills/and-openspec-upstream-audit/references/audit-criteria.md`；L1 确定性检查见 `skills/and-openspec-upstream-audit/lint.py`；本 spec 只保留采用声明与指针。

### Requirement: 审计四维检查

**Reason**: 行为规则已迁至 `skills/and-openspec-upstream-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-openspec-upstream-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

### Requirement: 审计只读不自动修

**Reason**: 行为规则已迁至 `skills/and-openspec-upstream-audit/references/audit-criteria.md`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-openspec-upstream-audit/references/audit-criteria.md`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-openspec-upstream-audit` skill（openspec change 上游引用审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-openspec-upstream-audit/references/audit-criteria.md`（随 skill 分发）；L1 上游引用完整性由同目录 `lint.py` 确定性检查。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/audit-criteria.md` 与 `lint.py`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-openspec-upstream-audit` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/audit-criteria.md` 与 `lint.py`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/audit-criteria.md` 或 `lint.py`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
