# Design

## Context

动机见 `proposal.md` - Why。约束：`norms/AGENTS-glossary.md` §二 把 `change` 定义为「openspec 变更单元」，指针指向 `AGENTS-openspec.md` §一；§六.7 要求主题单一权威（本条即「change 主题」的唯一权威，不得他处复述）；§六.9 要求规范内容变更走 `skip_specs`。规范管要求、不改代码。

## Goals / Non-Goals

**Goals:**

- 为 change 的主题边界立一条最小规则，落点唯一、可被评审与上游审计引用

**Non-Goals:**

- 不定 change 的**单项目**边界（change 限单项目是既有外部约束，不作为新规则）
- 不定粒度量化判据、也不定「主能力 + 附带项」的处理
- 不给 `and-openspec-upstream-audit` 加检查
- 不建任何行为 spec

## Decisions

### 决策1：规则落在 `AGENTS-openspec.md` §一

**选择**：在 `norms/AGENTS-openspec.md` §一（openspec 与规范体系的边界）内新增 change 主题边界条目。

**理由**：§一 是「openspec 侧边界」的权威；change 主题边界正是 openspec 加工物（change）的边界，归此最顺。glossary 的 `change` 指针已指 §一，无需改 glossary。

**替代方案**：放 `AGENTS.md` §六（体系元规则）——否决。§六 管的是 `AGENTS-*.md` 文档怎么写，不管 change 怎么组。

### 决策2：规则强度 = [必须] + 拆分动作，不引入量化判据

**选择**：表述为「[必须] 一个 change 只承载**同一主题**（同一目标 / 同一能力面）；出现跨主题内容时 [必须] 拆分为多个 change」。

**理由**：只定「是什么」与「越界怎么办」，保持最小；用户已明确「暂时不订其他的」。

**替代方案**：同时给「主 capability + 附带项」的软约束——否决，暂无真实诉求，留待需要再补。

## Risks / Trade-offs

- [规则立后 andops 自身既有多主题 change 不合规] → 范围只含「往后」，不追溯重构历史 change
- [「同一主题」判定主观] → 保留人工裁量；规则只给判据方向，不作机器硬门禁
- [与 §六.7 都用「主题」一词易混] → 在规则内点明对象不同（§六.7 = 规范文件主题；本条 = change 主题）

## Migration Plan

- **apply**：修改 `norms/AGENTS-openspec.md` 并更新「最后更新 / 版本」；运行 `skills/_shared/tests/check_norms.py` 与 `openspec validate add-change-single-theme-rule`
- **回滚**：`git revert`，无数据迁移
- **归档**：无 spec 变更（`.openspec.yaml` `skip_specs: true`）

## Open Questions

（无）
