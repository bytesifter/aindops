# Proposal

## Why

「入参表**上方** [必须] 有一行说明（含『加载面零参数』）」这条义务目前只存在于守卫实现：`skills/_shared/tests/check_skill_contracts.py:472`（I6d 断言）与 `:21` 的说明。而规范正文 `norms/core/AGENTS-skill.md:36` 写的是「表是该章第一张 Markdown 表，散文说明放表**之后**」，与 I6d 语义相反；`skills/_shared/references/skill-input-contract.md:12` 以「判据见 `norms/core/AGENTS-skill.md` §三」外指，但 §三 并无此义务。结果是「有守卫、无规则」：作者照 §三 写会被 I6d 判红，照 I6d 写则无规则依据。

## What Changes

- `norms/core/AGENTS-skill.md` §三 增义务：入参表上方 [必须] 有一行说明，且该行含「加载面零参数」；其余散文说明放表之后（修正 `:36` 的绝对表述）。
- `skills/_shared/references/skill-input-contract.md:12` 降为指针（只说「判据见 §三」，不复述义务）。
- `check_skill_contracts.py` 的 I6d 文案与 §三 措辞对齐（断言不变，只统一用词）。

## Capabilities

本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9）；本 change 属规则搬迁与措辞对齐，置 `skip_specs: true`。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

- `norms/core/AGENTS-skill.md` §三
- `skills/_shared/references/skill-input-contract.md` :12
- `skills/_shared/tests/check_skill_contracts.py` I6d 文案

## 触碰路径

```text
norms/core/AGENTS-skill.md
skills/_shared/references/skill-input-contract.md
skills/_shared/tests/check_skill_contracts.py
```
