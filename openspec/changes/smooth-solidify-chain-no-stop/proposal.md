# Proposal

## Why

`and-worktree-solidify` 固化链当前在提交、落分支、推送三个步骤各设一道「确认后执行」门禁（仅合并默认执行），一次固化需 2-3 次确认。这与该 skill 的定位矛盾：固化链全程为本地可逆操作（`git reset`/`reflog` 可回退；推送的 `feature/*` 短分支可删可改），与 design 既有的「合并默认直接执行、冲突才探索」（D5）原则不一致。用户明确要求：**只要没有异常，就不应该停止下来**——确认只应留在异常点（冲突/报错/失败），而非作为每步仪式。

## What Changes

- **BREAKING（skill 行为）** 固化链改为「无异常不停止」：提交 → 落分支 → 合并 → 推送四步在无异常时**连续执行、不停顿**，移除各步「确认后执行」门禁。
- **推送默认执行**：无远端跟踪 `git push -u`、已有跟踪普通 `git push`，均默认执行（不再确认）。推送的是 `feature/*` 短分支，不触碰 master，可 `git push origin --delete` 撤回。
- **可跳过步骤保留**：提交在无未提交改动时跳过；落分支在已处于分支时跳过（不新建分支）——跳过是条件性流程，非异常停止。
- **停止条件收窄为「仅异常」**：`git merge-tree` 预判冲突、合并产生冲突、任何 git 命令失败（commit/merge/push 报错）、调用者显式中断。
- commit message 与分支名从「确认制」改为「自动生成 + 执行 + 事后可改」（`git commit --amend` / `git branch -m`）。
- **前置依赖**：`and-worktree-solidify` 由 `restructure-worktree-skills`（已 complete 未归档）引入，归档后进入主 specs，本 change 的 delta 基于其 requirement header 修改。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

- `and-worktree-solidify`: MODIFIED 4 个 Requirement——「提交未提交工作」（默认执行）、「落分支经用户确认」（改默认执行）、「推送远端」（默认执行）、「固化收尾链」（无异常不停止）；「合并主干默认直接执行」不变。前置：`restructure-worktree-skills` 归档使该 capability 进入主 specs。

## Impact

- **skill 文档**：`skills/and-worktree-solidify/SKILL.md`——description 与 Step 1/2/4 移除确认门禁、§交互式确认纪律改为 §异常停止纪律、分支名/commit message 改自动生成后报告。
- **spec**：`openspec/specs/and-worktree-solidify/spec.md`（归档前置后）delta 重写 4 个 Requirement。
- **关联 skill**：`and-worktree-analyze`（只读盘点，不变）；`and-worktree-cleanup`（删除类操作，仍保留逐写确认，不在本 change 范围）。
- **前置归档**：`restructure-worktree-skills` change 需先归档，否则本 change 的 MODIFIED delta 匹配不到主 spec requirement header。
