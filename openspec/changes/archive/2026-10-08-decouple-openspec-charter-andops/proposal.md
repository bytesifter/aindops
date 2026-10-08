# Proposal

## Why

`norms/AGENTS-openspec.md` 是 openspec 的协作契约（下层机制），却在两处点名了上层治理 skill `and-admit`：§三 归档阶段的引注（L46）与 §六 归档时机的「合并后执行」条（L98）。这把下层机制绑到了上层执行者身上，方向反了。

约定是单向依赖：上层 `and-*` 可以消费 openspec 的命令面与状态面，但 openspec 的**流程 / 钩子 / 任务**不得依赖或点名 `and-*`。判据为「指派 vs 指认」——可以指着 and-* 说「它在」（记录），不可以命令流程「去找它」（机制）。

## What Changes

- **§三 归档阶段引注（L46）**：删除上层迁移史（「原 5 项前置检查中的 4 项前移至合并门禁」）与 `and-admit` 指针，只保留机制句——`master 分支`位置约束 + openspec 工具原生 `validate` 作第二道防线。
- **§六 归档时机（L98）**：保留机制时序（归档在 feature 分支**合并进 master 之后**执行；未合并 → 不归档），去掉 `and-admit`、「合并门禁」与「集成收口报告」等上层指派措辞。
- 无规则强度变化：这两条规则的上层权威副本不动——归档资格与门控已在 `skills/and-admit/references/integration-standards.md` §五 完整持有，删除的只是下层的冗余复述与越层指针。

## Capabilities

### New Capabilities

_无。_

### Modified Capabilities

_无。_ 本变更为**规范内容变更**，按 `AGENTS.md` §六.9 走 `skip_specs`（`.openspec.yaml` 已声明 `skip_specs: true`），不建行为 spec。受影响文件仅为 `norms/AGENTS-openspec.md` §三/§六。

## Impact

- 仅 `norms/AGENTS-openspec.md`（§三 L46 引注、§六 L98）。
- 不涉及代码、skill 行为、`deploy/` 脚本或配置。
- 无行为变化：归档动作的位置与先后约束保留，只是不再点名上层执行者。
- 与先行改动 `2026-10-07-define-deploy-standard`（已把 `norms/AGENTS-deploy.md` 的消费者措辞通用化）同法，本次推广到 openspec 契约。
