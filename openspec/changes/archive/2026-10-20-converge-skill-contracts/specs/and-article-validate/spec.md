# Spec Delta

## REMOVED Requirements

### Requirement: 规范定位与抽取（规范驱动）

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；确定性执行由 `skills/and-article-validate/engine.py` 承担；本 spec 只保留采用声明与指针。

### Requirement: 源注册与选择

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: 外部源评审打分

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: 三层校验完整执行

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: L1 格式合规检查（规范性维度）

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: L2 内部质量检查（完整性与清晰度维度）

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: L3 事实核查（准确性维度）

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: L1 安全项可修复

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

### Requirement: 跨项目可用

**Reason**: 行为规则已迁至 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；本 spec 按 `norms/AGENTS-openspec.md` §一 改为采用声明与指针，不再复述行为正文。
**Migration**: 行为标准见 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`；本 spec 只保留采用声明与指针。

## ADDED Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-article-validate` skill（技术文章校验）。其行为标准唯一权威为 skill 内部文件 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；确定性执行由同目录 `engine.py` 承担。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/red-lines.md` 与 `sources.yaml`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-article-validate` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/red-lines.md` 与 `sources.yaml`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/red-lines.md` 或 `sources.yaml`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
