# Proposal：携带集剔除幽灵 change（分支名 ≠ change 名）

## Why

携带集派生把「分支命名」当作 change 身份：`feature/<名字>` 一律推出 `<名字>` 进携带集。但批次分支名 = 迭代 `feat_dir`（如 `feature/skill-evidence-engine`），**不等于任何 change 名**——于是携带集里多出一条 `skill-evidence-engine (unknown, 0/0)`，`verdict` 直接变 `undecidable`：

- 本轮准出实测：`worktree_branch_changes.py --dir .` 输出 `"verdict": "undecidable"，"reason": "任务数不可信（tasks.md 缺失或为空，total 0）：skill-evidence-engine"`，而真实携带的 `make-fingerprint-scheme-comparable` 是 `complete 20/20`。
- 后果：准出前置第 3 门（change 完整性）被幽灵条目拖成「交人判」，每一批都多一次人工判；台账 `F-78` 早已在册（`governance-trust` 同型），但至今未修。

## What Changes

- **存在性过滤**：命名匹配推出的 change **仅当该 change 目录真实存在**（`openspec/changes/<name>/`）才纳入携带集；不存在则记入独立字段 `phantom`，**不参与 `verdict`**。
- **声明面优先**：迭代 README 页脚 `**change 清单**` 存在时，以其为携带集的权威补充（批次多 change 的既有形态），命名匹配退为兜底。
- **报告可见**：输出保留 `phantom` 字段（幽灵名 + 推导来源），供治理报告引用；[禁止] 静默丢弃。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9；本 change 改携带集派生脚本与准出前置口径，属实现面）。

### Modified Capabilities

- 无。

## Impact

- **脚本**：`skills/_shared/worktree_branch_changes.py`（`named_change` 的采用条件、`collect` 输出结构）。
- **标准**：`skills/and-feature-qualify/references/verify-standards.md` §三 第 3 门（phantom 的消费口径：只记不阻断）。
- **测试**：`skills/_shared/tests/test_worktree_branch_changes.py`（幽灵不入门 / 存在则入门 / 声明面优先）。
- **台账**：F-78（`fix-completeness-named-phantom`）——**该行当前是「待修」且无承接**；本 change 为规划先行，实施前 [必须] 按治理线在 master 侧派发（或由你确认在本批树内承接）。
- **风险**：存在性过滤可能漏掉「change 目录尚未创建但分支已按 change 名建」的合法场景——该场景下 change 目录本就不存在，判定也无从谈起，记 `phantom` 并提示建目录即可。
