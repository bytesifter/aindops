# Design

## Context

当前状态（详见 proposal.md - Why）：and-* skill 在 `skills/`（权威，v0.4.0）与 `.opencode/skills/`（僵尸，v0.3.0）双份存在，`_shared` 脚本与契约文档随之分叉。本设计的删除边界已由**引用者分析**坐实：

- `worktree_ops_gate.py` / `skill_cache.py`：与 `skills/_shared/` 逐字节一致，仅被 `.opencode/skills/openspec-*`（apply-change / new-change / propose）引用 → 必须保留。
- `worktree_gate.py` / `worktree_classify.py` / `worktree_inventory.py` / `references/`：仅被 `.opencode/skills/and-worktree-governance`（僵尸版）引用 → 删除安全。
- `skills/` 侧权威副本全套完整（6 skill + `_shared` 5 脚本 + references 3 契约），opencode 当前已从该侧加载（可用 skill 列表显示 v0.4.0 描述）。

## Goals / Non-Goals

**Goals:**
- 消除 `.opencode/skills/` 下 and-* 僵尸副本及其专用 `_shared` 残留，and-* 唯一来源收敛到 `skills/`。
- 保证 openspec-* 官方 skill 的 `_shared` 依赖零损伤。
- 删除可追溯（git 历史），可回滚。

**Non-Goals:**
- 不归档 `session-governance-scope`，不调整任何 skill 行为契约（`skip_specs: true`）。
- 不引入"防再犯"机制（config.yaml 声明 / 审计维度），仅做一次性清理。
- 不动 `skills/` 权威副本内容，不动 openspec-* 官方 skill。

## Decisions

**D1 — 删除边界以引用者分析为准，而非目录整删。**
`.opencode/skills/_shared/` 不能整目录删除：`worktree_ops_gate.py` 被 openspec-* 三个 skill 引用。故删除粒度精确到"仅被 and-* 僵尸引用的文件/目录"：
- 删 6 目录：`.opencode/skills/and-{design-system-audit,implementation-audit,norm-audit,openspec-upstream-audit,validate-article,worktree-governance}`
- 删 4 项：`.opencode/skills/_shared/` 下 `worktree_gate.py`、`worktree_classify.py`、`worktree_inventory.py`、`references/`
- 留 2 文件：`worktree_ops_gate.py`、`skill_cache.py`
替代方案（整删 `.opencode/skills/`）被否：会切断 openspec-* 的 `../_shared/worktree_ops_gate.py` 依赖。

**D2 — 用 `git rm` 删除，保留历史可回滚。**
替代方案（直接 `Remove-Item`）被否：不留 git 记录，误删不可追踪。`git rm -r` 一次性提交，删除即本 change 的 apply 产物。

**D3 — 删除前先固化证据，删除后做三层验证。**
- 删前：记录 `.opencode/skills/and-*` 与 `_shared` 待删文件的哈希清单（存于提交信息/报告），供追溯与误删恢复比对。
- 删后验证：① `skills/` 侧 and-* 全套文件完整（git ls-files）；② `.opencode/skills/` 仅剩 openspec-* 与保留的 2 个 `_shared` 文件；③ grep 确认无任何残留对已删路径的引用（`worktree_gate/classify/inventory`、`_shared/references`）。

## Risks / Trade-offs

- [误删 openspec-* 依赖] → 保留清单经引用者分析坐实，D3 验证步骤 ② 复核。
- [删除后 opencode 加载异常] → 已实证当前从 `skills/` 加载 v0.4.0；D3 验证步骤 ③ 确保无断链引用；若异常，git checkout 可回滚。
- [未来再有人向 `.opencode/skills/` 添加 and-* 副本] → 明确为 Non-Goal，本次不设机制；风险由后续治理承担。
