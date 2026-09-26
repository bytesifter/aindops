## Purpose

规定程序项目通过 `openspec/config.yaml` 的 `context` 字段建立目录结构权威源，并在 propose 与归档阶段设置阻断门禁，使文件放置规则在写代码时即可见、在归档前可校验。

## ADDED Requirements

### Requirement: 目录结构权威源

规范体系 SHALL 指定 `openspec/config.yaml` 的 `context` 字段为程序项目目录结构的唯一权威源，MUST NOT 再将 `openspec/project.md` 作为权威源。

#### Scenario: 规范引用目录结构权威源

- **WHEN** 规范文本（AGENTS-openspec.md §二、AGENTS-project.md §6.2）引用程序项目的目录结构权威源
- **THEN** MUST 指向 `openspec/config.yaml` 的 `context` 字段，MUST NOT 指向 `openspec/project.md`

### Requirement: Propose 存在性门禁

propose 阶段创建 tasks.md 完成后，若程序项目 `openspec/config.yaml` 的 `context` 不含目录结构描述，MUST 阻止 propose 完成。

#### Scenario: context 缺目录结构

- **WHEN** propose 阶段 tasks.md 创建完成后，config.yaml 的 `context` 不包含目录结构描述
- **THEN** MUST 阻止 propose 完成，并提示将目录结构补充到 `context`

#### Scenario: context 含目录结构

- **WHEN** config.yaml 的 `context` 已包含目录结构描述
- **THEN** 放行 propose 流程

### Requirement: 归档一致性门禁

归档前，`openspec/config.yaml` 的 `context` 描述的目录结构 MUST 与当前代码实际结构一致，不一致 MUST 阻止归档。

#### Scenario: context 与代码不一致

- **WHEN** 归档前，config.yaml 的 `context` 描述的目录结构与当前代码实际结构不一致
- **THEN** MUST 阻止归档，并提示先更新 `context`

#### Scenario: context 与代码一致

- **WHEN** config.yaml 的 `context` 描述与当前代码实际结构一致
- **THEN** 放行归档流程

### Requirement: 遗留 project.md 迁移

已存在 `openspec/project.md` 的程序项目 SHALL 将其有用内容迁移至 `openspec/config.yaml` 的 `context` 字段，迁移完成后删除 project.md。

#### Scenario: 存在遗留 project.md

- **WHEN** 程序项目存在 `openspec/project.md`
- **THEN** SHALL 将其有用内容迁移至 config.yaml 的 `context`，并删除 project.md

### Requirement: 公共规范仓库模板约束

公共规范仓库（myagents.md）MUST 提供 `openspec/config.yaml` 模板，模板 MUST 含 `context` 目录结构占位符且 MUST NOT 含具体目录名；MUST NOT 提供 `openspec/project.md` 模板。

#### Scenario: config.yaml 模板含占位符

- **WHEN** 公共规范仓库提供 config.yaml 模板
- **THEN** MUST 包含 `context` 目录结构占位符，MUST NOT 包含任何具体目录名或技术栈

#### Scenario: 不提供 project.md 模板

- **WHEN** 公共规范仓库提供文件模板
- **THEN** MUST NOT 提供 `openspec/project.md` 模板
