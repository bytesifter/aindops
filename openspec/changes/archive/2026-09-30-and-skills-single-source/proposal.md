# Proposal

## Why

and-* 审计与运维 skill 在仓库中存在双份拷贝：`skills/`（当前唯一权威源，config.yaml 已声明"新增 skill 放 skills/<name>/"）与 `.opencode/skills/`。两份拷贝于 2026-09-29 `new worktree`（7dc6c07）生来双份，后续演进（f838208、2103794 等）只更新了 `skills/` 一侧，导致 `.opencode/skills/` 成为僵尸副本：`and-worktree-governance` 停留在 v0.3.0（`skills/` 已到 v0.4.0），且配套的 `_shared` 脚本（worktree_gate / worktree_classify / worktree_inventory）与契约文档（references/）分叉。同一 skill 两个版本并存于加载候选池，路由结果不确定，行为有撞上旧版的风险。

## What Changes

- **删除** `.opencode/skills/` 下 and-* 僵尸副本（6 个目录）：`and-design-system-audit`、`and-implementation-audit`、`and-norm-audit`、`and-openspec-upstream-audit`、`and-validate-article`、`and-worktree-governance`。
- **删除** `.opencode/skills/_shared/` 中仅被僵尸 and-* 引用的文件：`worktree_gate.py`、`worktree_classify.py`、`worktree_inventory.py`、`references/`（gate-contract.md、classify-contract.md、inventory-contract.md）。
- **保留** `.opencode/skills/_shared/` 中 openspec-* 官方 skill 依赖的文件：`worktree_ops_gate.py`、`skill_cache.py`（两文件与 `skills/_shared/` 逐字节一致，且被 `openspec-apply-change` / `openspec-new-change` / `openspec-propose` 引用）。
- `skills/` 侧权威副本**一行不改**，opencode 加载的 and-* 维持 v0.4.0 现状。

## Capabilities

### New Capabilities

无（本 change 为纯文件清理，不引入新行为契约）。

### Modified Capabilities

无（行为契约不变，`.openspec.yaml` 已声明 `skip_specs: true`）。

## Impact

- **opencode 项目级 skill 目录**：`.opencode/skills/` 仅保留 openspec-* 官方 skill 与它们依赖的 `_shared` 两个脚本，and-* 从 `skills/` 唯一加载。
- **加载行为**：删除后 and-* 唯一来源为 `skills/`（v0.4.0），消除同名双版本路由不确定性；当前会话已实证从 `skills/` 加载（可用 skill 列表描述为 v0.4.0 文本）。
- **openspec-* 官方 skill**：不受影响，其 `_shared` 依赖（worktree_ops_gate.py / skill_cache.py）完整保留。
- **契约层**：specs 主 spec 不动；`session-governance-scope` 的归档与契约对齐不在本 change 范围（另行考虑）。
