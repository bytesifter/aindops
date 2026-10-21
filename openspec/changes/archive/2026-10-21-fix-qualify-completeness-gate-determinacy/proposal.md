# Proposal

## Why

`and-qualify` 的**完整性前置门禁**（`references/verify-standards.md` §二）把「当前分支携带的 changes」定义为 `命名匹配 feature/<change> ∪ 相对 master 的 diff 命中`。当 worktree 处于**游离态（detached，无分支名）**且 change 目录**尚未被跟踪**（`git status` 显示 `??`）时，两个来源同时落空：命名匹配无分支可依，`worktree_branch_changes.py` 的 `master...HEAD` diff 为空（merge-base 即 HEAD），于是返回**空集 `[]`**。空集的「全部 complete」恒真，门禁因此**静默放行**。

放行的后果不是无害的：门禁之后 §三 步骤 1「固化」才把未跟踪内容提交进分支，其中可能夹带**未完成的 change**，绕过「未完成任务交人判」的既定纪律。该缺陷已在真实会话中复现——某游离态 worktree 携带 2 个 change（其一带 3 个未完成任务），`worktree_branch_changes.py --dir <worktree>` 实测返回 `[]`。

为何现在修：该门禁是准出闭环的第一道闸，也是 `and-admit` 合并门禁的同源口径；一旦它可被「游离态 + 未跟踪」这一常见开发态静默绕过，准出与准入两侧的完整性判定都失去意义。

## What Changes

- **识别口径扩围**：门禁的「携带的 changes」从 `命名匹配 ∪ 已提交 diff` 扩展为再纳入**工作树中未提交 / 未跟踪**的 `openspec/changes/<name>/`（排除 `archive/`）。
- **不可判定显式化**：当上述口径仍解析出**空集**，而工作树中**实有** change 目录时，门禁 SHALL 判「**不可判定**」并**交人判**，SHALL NOT 以空集放行（不允许「空的全部 complete」这种恒真短路）。
- **入口契约不变**：游离态仍**允许**进入准出（既有 `Scenario: 当前会话游离态落分支后放行` 保持不变）；本 change 只修门禁的判定确定性，不改入口放行/拒绝规则。
- **同源口径对齐**：`worktree_inventory.py` 的关联口径（命名 ∪ diff 派生）与 `worktree_branch_changes.py` 声明一致，需同步校对，避免两侧对「worktree 携带什么」给出不同答案。
- **文档同步**：`docs/ops-skills-manual.md` 中「前置门禁」条目复述了旧口径，需同步。

## Capabilities

### New Capabilities

- 无（本 change 不引入新的能力边界）。

### Modified Capabilities

- `and-qualify`: `执行上下文门禁` requirement 增补「完整性前置门禁的判定确定性」——门禁在游离态 + 未跟踪改动下 SHALL 判出该 worktree 实际携带的 changes；口径解析为空但工作树实有 change 目录时 SHALL 判「不可判定」并交人判，SHALL NOT 空集放行。既有「游离态落分支后放行」scenario 不变。

## Impact

- `skills/_shared/worktree_branch_changes.py`：识别口径（纳入工作树未提交 / 未跟踪态；引入「不可判定」输出）。
- `skills/and-qualify/references/verify-standards.md` §二：门禁判定语义与「交人判」触发条件。
- `skills/and-qualify/SKILL.md`：义务条目「分支携带 change 的完成度已判」的措辞同步。
- `skills/_shared/worktree_inventory.py`：同源关联口径一致性（声明口径一致，需校对）。
- `skills/_shared/tests/`：口径相关单测（工作树态命中、空集但实有目录 → 不可判定）。
- `docs/ops-skills-manual.md`：前置门禁条目复述的口径。
- 间接：`and-admit` 合并门禁复用同源模块，口径变化会传导到准入侧的完整性判定，需一并核对（不改其契约）。
- 无 API / 依赖 / 数据模型变更；纯 skill 行为契约与共享模块口径。

## 归档裁定（2026-10-21）

- **裁定**：delta 目标 capability 已退役，且内容已被后续**已归档** change 覆盖 → **已被 `align-skill-naming` 取代**，delta **不应用**（`openspec archive --skip-specs` 归档）。
- **依据**：① 本 delta 的目标 capability `and-qualify` 已随 skill 改名退役（`and-qualify` → `and-feature-qualify`），`openspec/specs/and-qualify/` 不复存在；② 现行 `openspec/specs/and-feature-qualify/spec.md` 由已归档 change `align-skill-naming`（commit `f2b54e3`）重建为指针式 spec，其「行为正文变更不同步 spec」scenario 明确**行为规则变更只维护在 skill 内部、不产生 spec delta**；③ 本 change 的行为内容（完整性门禁三态：complete / incomplete / undecidable，空集与 `tasks.md` 缺失不得静默放行）已落实现行 `skills/and-feature-qualify/references/verify-standards.md` §二 与共享模块 `skills/_shared/worktree_branch_changes.py` / `worktree_merge_check.py`。
- **禁止**：不改写本 delta 指向 `and-feature-qualify`（会把与现行指针式 spec 冲突的正文写回，造成降级）。
