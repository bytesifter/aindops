## Purpose

本项目采用 `and-article-validate` skill（技术文章校验）。其行为标准唯一权威为 skill 内部文件 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；确定性执行由同目录 `engine.py` 承担。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 行为标准权威指针

本项目采用 `and-article-validate` skill（技术文章校验）。其行为标准唯一权威为 skill 内部文件 `skills/and-article-validate/references/red-lines.md` 与 `sources.yaml`（随 skill 分发）；确定性执行由同目录 `engine.py` 承担。本 spec 仅保留采用声明与指针，[禁止] 复述行为规则正文；行为标准变更 SHALL 同步维护 `references/red-lines.md` 与 `sources.yaml`，本 spec 本体 SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 `and-article-validate` 能力
- **THEN** 本 spec 存在且声明采用该 skill，行为标准正文指向 skill 内部 `references/red-lines.md` 与 `sources.yaml`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/red-lines.md` 或 `sources.yaml`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta
