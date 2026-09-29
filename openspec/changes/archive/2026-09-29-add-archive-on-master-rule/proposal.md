# Proposal

## Why

`openspec archive` 会合并 spec delta 进主 spec（`openspec/specs/`），在 feature worktree 上执行归档会导致主 spec 变更只存在于 feature 短命分支（未合入 master 时其他人拉不到、分支被回收时丢失）——与分支管理规范（§5.3：feature 短命、master 是集成分支唯一真相）冲突。现状无规则约束归档时点（此前 4 个 change 均在 feature worktree 上归档）。

## What Changes

- `AGENTS-openspec.md` 新增 **§五「归档时机」**（规则正文）：[必须] 归档（含 spec 合并进主 spec）在 master 分支上执行；[禁止] 在 feature worktree 上执行归档，feature 合入 master 后再归档
- `AGENTS-openspec.md` §二 openspec-archive-change 钩子表加一行：`| 归档前 | 当前 worktree 处于 master 分支（feature worktree 不执行归档）| ./norms/AGENTS-openspec.md §五 |`
- `AGENTS-openspec.md` 版本 2.4 → 2.5、最后更新 2026-09-28
- **不改** `AGENTS-project.md`（归档时机属 openspec 工作流约束，不混入通用开发规范，避免项目规范臃肿）

## Capabilities

<!-- skip_specs: true —— 纯规范文档变更（AGENTS-openspec.md 新增一节 + 钩子一行），不改任何 skill 行为契约；归档为 openspec 内置 skill，openspec/specs 无其行为契约；规范内容变更走 skip_specs，符合 AGENTS.md §六.9 -->

### New Capabilities

<!-- 无：不引入新行为能力 -->

### Modified Capabilities

<!-- 无：openspec/specs 下无 openspec-archive 行为契约；仅规范正文与钩子变化 -->

## Impact

- 修改：`norms/AGENTS-openspec.md`（新增 §五、§二 archive 钩子一行、版本 2.5）
- 不修改：`AGENTS-project.md`、`AGENTS.md`、其他 skill、cli
- 外部影响：此后归档操作须在 master worktree 执行；已在 feature 上归档的 change（4 个）合入 master 时 spec 变更随之进入，无需返工
