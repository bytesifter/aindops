# Design

## Context

D-43 的三件裁决（名本体 / 展开式 / 载体迁移）中，**载体迁移已由 2026-12-01 `rename-aindops-surface` 完成**：`cli/package.json` = `@aindops/cli`，bin = `aind`，声明面 = `aindops.yaml`，主目录 = `~/.aindops`，skill 前缀 = `aind-*`；下游项目由 `aind update` 一次性迁移。`docs/charter.md` §二 已裁「AI 是环中的执行者，不是产品的组织原则」。当前缺的只有「名是否展开」的口径。

## Goals / Non-Goals

**Goals:**

- `AINDops` 名本体保留（现状），明确「专名、不展开」。
- 展开式 `AI native for DevOps` 明文停用，与 charter §二 一致。
- 载体迁移面记录为「已完成」，避免下一轮误判需要重迁。

**Non-Goals:**

- 不改任何载体（npm 包 / CLI / 声明面 / 主目录 / skill 前缀）。
- 不重新命名产品（如要换名，另开 change 评估迁移面）。
- 不改 charter 其它身份条。

## Decisions

### D1 名本体保留 `AINDops`

更名已落地且全仓一致；重新命名会牵动 npm 包、CLI 命令、声明面、主目录、skill 前缀与下游迁移，成本远高于收益。D-43 的用户不满点是**展开式**，不是名本体。**备选**：换名——本 change 明确不授权，需另案。

### D2 展开式停用，写进 charter §二

`AI native for DevOps` 会把 1.3 撤下的 AI-native 身份叙事重新挂回产品名，与「AI 是执行者、不是组织原则」相冲；且该展开式在仓内**零书面记载**（仅用户口径）。写进 charter，后续文档 / 对外材料只需引用。

### D3 载体迁移记录为已完成，不重复迁移

`rename-aindops-surface` 已覆盖全部载体；本 change 在 charter 补一句「迁移完成 + 保留面指针」，防止后来者按 D-43 旧文再迁一次。

## Risks / Trade-offs

- **用户可能更想要换名**：本 change 选择保留名本体，若用户坚持换名，需另开 change；本 change 的 `AINDops` 口径至少把「不展开」先钉住。
- **保留面**：`project-owner.md` 已列 `aind` 命令 / 协议 token / 目标机机制品等保留面；本 change 只指针，不复制。
