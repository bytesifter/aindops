# Proposal

## Why

`norms/AGENTS-test.md` §四.1 已规定 tasks.md 只以**功能点**为单位、按 TDD 顺序排列三类任务（代码实现 / 测试编写 / 文档更新），却未禁止把「准出 / 归档」这类**收口编排**写成任务。实践中该模式被大量沿用：`myagent` 的 change 里「归档本 change」任务行 8 条、`andops` 自身 17 条，合计 **25 条**。

这些任务把上层治理动作（准出、审批、归档）塞回了 openspec 的任务清单，与「openspec 任务只装迭代任务」相悖；技能侧甚至为此写了特例（`and-qualify` 的 change 完整性门禁、`and-admit` 的「未完成任务 → 归档阶段任务放行」）去绕开它们。

## What Changes

- **`norms/AGENTS-test.md` §四.1** 增补一条 `[禁止]`：tasks.md 只写本迭代任务（功能点 TDD 对 + 三类任务）；`[禁止]` 写「准出 / 收口 / 归档 / 推送分支 / 合并主干」等**收口指派**类任务——**无论是否点名具体 skill**（判据为语义「指派」，不是字符串）。
- **`norms/AGENTS-openspec.md` §三** propose 阶段钩子表增一行检查：tasks.md 无收口/归档指派任务（依据指向 `./norms/AGENTS-test.md` §四.1）。
- **明确闭环触发改为上层状态驱动**：change 完成后，由上层治理能力从 `openspec list` 的状态（`complete`）发现并执行准出/归档，不再经 tasks.md 任务行承载。
- **BREAKING（对既有惯例）**：承认 **25 条历史「归档本 change」任务行从此非法**——**仅前向生效，不回改已归档 change**。

## Capabilities

### New Capabilities

_无。_

### Modified Capabilities

_无。_ 本变更为**规范内容变更**，按 `AGENTS.md` §六.9 走 `skip_specs`（`.openspec.yaml` 已声明 `skip_specs: true`），不建行为 spec。

## Impact

- `norms/AGENTS-test.md` §四.1（新增 `[禁止]` 条）。
- `norms/AGENTS-openspec.md` §三（propose 阶段钩子表加一行）。
- 前向约束未来所有 change 的 tasks.md；**不回改历史**（历史 25 条仅作事实承认，留在归档件里）。
- 无代码、skill 行为、`deploy/` 或配置改动。
