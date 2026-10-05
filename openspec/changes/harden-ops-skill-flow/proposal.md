# Proposal

## Why

`converge-ops-skill-contracts` 收敛了三件套（`and-verify` / `and-integrate` / `and-local-governance`）的契约，但落地复核发现两类问题：

1. **收敛自身的漏改**：references 已改指针，但三处 `SKILL.md` 与 `description` 仍在复述（ns 正文、旧两态部署、`脏则提交`），且 `verify-standards.md` 有一处相对路径断链。权威（`references/`）与二次复述（`SKILL.md`/`description`）漂移。
2. **流程的完整性 / 效率缺口**：
   - "分支携带哪些 change"无确定性实现——`and-verify` 前置门禁只能手写 diff 解析，易与 inventory 漂移。
   - `and-verify` 固化/推送的 commit 不幂等（干净树上重跑会因「nothing to commit」失败）。
   - ns 回收无触发点——`and-local-governance` 有 `clean` 规则却无「何时跑」，feature ns 易泄漏。
   - 治理报告与「会话删除前先落盘」自相矛盾；总览在过程与报告中重复出现。
   - 停止纪律**过度使用阻断**——本可「记账后继续出报告」的失败被当成中断。

同时，本次迭代**没有迭代需求文档**（`AGENTS-docs.md §1.8`），团队文档与规范引用也未随三件套更新（`and-release` 未登记）。本 change 一次补齐，并把三件套的操作方式固化成一份**操作手册**。

## What Changes

- **收敛漏改修补**：修 `verify-standards.md` 断链；改 `and-verify/SKILL.md` 硬边界旧两态部署；清 `and-integrate` / `and-local-governance` `SKILL.md` 的 ns 正文残留；同步 `and-integrate` / `and-verify` `description`；`and-integrate` Step1 对多 change 分支**逐个** change 判门禁。
- **流程增强**：
  - 新增 `skills/_shared/worktree_branch_changes.py`：确定性输出「分支携带的 changes」（命名匹配 ∪ diff 派生），供 `and-verify` 前置门禁消费（单一权威，可单测）。
  - `and-verify` 固化（S1）/ 推送前提交（S7）**幂等**：仅当有改动才 commit。
  - `and-local-governance` 报告**两段落盘**：总览节先落盘（动手前）→ 固化/清理 → 结果节补落；消除「会话删除前先落盘」矛盾与总览重复。
  - **ns 回收边界扩展**：`and-integrate` 合并某分支后，`clean` 其派生 ns（主，卡点=分支生命终点）；`and-local-governance` 的 `clean` 降为**兜底**（次，防漏）。
  - 明确「集成验证三层全跑，不因单分支轮次收窄」。
  - **停止纪律 review（少用阻断）**：失败尽量走到「出报告」；仅在「目标塌」（如推不出去 / change 未完成导致分支不可合）时才停。
- **文档**：
  - 新增本次迭代需求 `dev-notes/requirements/harden-ops-skill-flow/README.md`（权威）。
  - `dev-notes/requirements/restructure-ops-skills/README.md` 回链标注「R7 等被本迭代修订」。
  - 更新 `docs/process-vision.md §五` 能力现状。
  - 规范引用扫描：`and-release` 登记、`AGENTS.md` / `AGENTS-glossary.md` / `AGENTS-docs.md §1.8` / `AGENTS-openspec.md §三` 指针一致。
  - 新增 skill 操作手册 `docs/ops-skills-manual.md`（教程/参考类）。

## Capabilities

### New Capabilities

无。本 change 为 skill **行为正文变更**（正文在 `references/`）+ `_shared` 代码 + 文档，`.openspec.yaml` 声明 `skip_specs: true`，不动采用声明 spec。

### Modified Capabilities

无（沿用「行为正文变更不同步 spec」口径）。

## Impact

- **`skills/`**：新增 `_shared/worktree_branch_changes.py`（+ 单测 + 契约）；改 `and-verify`（SKILL + verify-standards）、`and-integrate`（SKILL + integration-standards）、`and-local-governance`（SKILL + governance-standards + report-template）；`deploy-contract.md` 补「分支退役回收 ns」一条。
- **`norms/`**：引用/登记一致（`AGENTS-glossary.md` 等）。
- **`docs/`**：`process-vision.md §五`、新增 `ops-skills-manual.md`。
- **`dev-notes/`**：新增 `requirements/harden-ops-skill-flow/README.md`；旧需求回链。
- **不涉及**：`cli/`、项目 `deploy/`（跨仓）。
