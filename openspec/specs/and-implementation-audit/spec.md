# and-implementation-audit Specification

## Purpose

本项目采用 `and-implementation-audit` skill（程序项目实现侧审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-implementation-audit` skill（程序项目实现侧审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-implementation-audit/references/audit-standards.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/audit-standards.md`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-implementation-audit` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/audit-standards.md`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/audit-standards.md`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
