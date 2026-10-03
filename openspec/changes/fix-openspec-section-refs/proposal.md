# Proposal

## Why

`add-openspec-boundary-norms` 变更在 `AGENTS-openspec.md` 开头新增了 §一（边界总纲），导致原 §二「Skill 协作规范」（含归档钩子表）顺延为 §三。但 `skills/and-worktree-governance/` 及其 `.opencode/skills/` 同步副本中的 3 处引用仍指向旧 §二——治理 skill 运行时按「§二 归档钩子表」定位将找不到目标，引用失效。

## What Changes

- **修改** `skills/and-worktree-governance/references/governance-standards.md`：2 处 `AGENTS-openspec.md §二`（归档钩子表引用）→ `§三`
- **修改** `skills/and-worktree-governance/references/report-template.md`：1 处 `AGENTS-openspec.md §二`（归档前置检查引用）→ `§三`
- **修改** `.opencode/skills/and-worktree-governance/references/governance-standards.md` 与 `report-template.md`：同上（同步副本）
- 纯引用编号修正，不改变任何 skill 行为契约，`.openspec.yaml` 声明 `skip_specs: true`。

## Capabilities

### New Capabilities

无（本 change 为纯引用修正，已声明 `skip_specs: true`，不建行为 spec）。

### Modified Capabilities

无（不修改 `openspec/specs/` 下能力；skill 行为标准无变化）。

## Impact

- **skill**：`and-worktree-governance` 的 `references/governance-standards.md` 与 `report-template.md` 引用指向新章节号，运行时可正确定位归档钩子表。
- **同步副本**：`.opencode/skills/` 下对应副本同步修正，避免部署后引用失效。
- **无规范 / 无代码 / 无 API / 无 spec 变更**：`norms/` 与 `openspec/specs/` 均不动。
