# Proposal

## Why

master worktree 是稳定入口，已由治理 skill 强制为唯一执行入口（`worktree_gate.py` G1），归档也规定必须在其上执行；但「生成 change（new/propose）」与「实施（apply）」目前没有任何约束，导致 change 直接在 master 上生成与实施，污染稳定主干。活证据：`master-worktree-commit` change 曾在 master worktree 直接生成（现作为反例归档于 `openspec/changes/archive/2026-09-29-master-worktree-commit/`，正是缺门禁导致的污染）。需要与「治理必须 master」对称的反向门禁：**new/propose/apply 禁止在 master worktree 执行，必须在 feature worktree 执行**。

## What Changes

- **规范（norms/AGENTS-openspec.md）**：§五 由「归档时机」扩展为「worktree 分治」，新增：
  - `[禁止]` 在 master worktree 执行 `openspec new change` / `openspec propose` / `openspec apply-change`
  - `[必须]` 新 change 生成与实施在 feature worktree（opencode 沙箱 / feature 分支 worktree）执行
  - 归档规则保留不变（[必须] master 上归档、[禁止] feature worktree 归档）
- **门禁脚本（skills/_shared/worktree_ops_gate.py，新增）**：确定性判定单一权威，复用既有 gate 模式（纯标准库），输入 `--dir`，输出 `{allowed, branch, reason}`；判定口径与治理 G1 一致（`git -C <dir> rev-parse --abbrev-ref HEAD == master` → 拒绝）。
- **命令/SKILL 接线**：`.opencode/commands/opsx-new.md`、`opsx-apply.md`、`opsx-propose.md` 与 `.opencode/skills/openspec-new-change/SKILL.md`、`openspec-apply-change/SKILL.md`、`openspec-propose/SKILL.md` 各加 Step 0 门禁——执行前调用 gate，命中 master 即停下报告并提示切到 feature worktree，不创建 change、不实施。
- **双副本定权威**：`.opencode/skills/_shared/` 与 `skills/_shared/` 存在两份共享脚本，实现时确认加载源并统一（本 change 只新增 gate 到权威源，不做存量迁移）。
- **单测（可选，与 tasks 配对）**：gate 判定逻辑的单元测试，覆盖 master / feature / detached / 非仓库四种输入。

## Capabilities

### New Capabilities

<!-- 无：本 change 为规范 + 工具实现混合，不引入新 capability。
     规则正文进 norms/AGENTS-openspec.md（§六.9 规范内容变更走 skip_specs），
     门禁脚本与命令模板属代码/工具层，无行为 spec 可挂。 -->

### Modified Capabilities

<!-- 无：既有 capability spec（and-* 审计/治理）行为均不改变；
     openspec-* skill 为本仓库无 spec 的工具层模板。 -->

## Impact

- `norms/AGENTS-openspec.md`：§五 扩展（worktree 分治规则）
- `skills/_shared/worktree_ops_gate.py`：新增门禁脚本
- `.opencode/commands/opsx-new.md` / `opsx-apply.md` / `opsx-propose.md`：Step 0 门禁
- `.opencode/skills/openspec-new-change/SKILL.md` / `openspec-apply-change/SKILL.md` / `openspec-propose/SKILL.md`：Step 0 门禁
- `skills/_shared/`（权威源）与 `.opencode/skills/_shared/`：共享脚本归属确认
- 无依赖与数据迁移；存量反例已处理：`master-worktree-commit` 已在 master 完成并归档（c76bcbb 收口），`session-governance-scope` 完成但未归档（收尾残留，不阻塞本 change）
