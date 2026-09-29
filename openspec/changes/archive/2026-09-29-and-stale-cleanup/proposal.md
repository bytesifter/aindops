# Proposal

## Why

opencode 会话关闭后，其会话 worktree 与功能分支会残留堆积：当前 myagents.md 仓库已累积 9 个会话 worktree（其中 7 个游离态）、`opencode.db` 增长到 1.78 GB。opencode 只提供原子删除能力（`session remove` / `worktree remove`），没有「老化筛选 + 级联清理」的编排，人工清理繁琐且容易误删。需要一个只在受控条件下（老化、已合并、限定范围）执行的老化清理能力。

## What Changes

- 新增 skill `and-stale-cleanup`（与现有 `and-worktree-manage` 成对：一个收尾保存、一个老化清理），双模式：
  - **分析模式**（默认，只读）：盘点当前应用内满足老化条件的会话、`feature/*` 分支与 worktree，输出候选三元组清单；同时列出「无沙箱会话 / 游离态残留 / 非 feature 分支」供参考但不清理。
  - **清理模式**（交互式）：经确认后按依赖顺序级联删除——`git worktree remove` → `git branch -d` → `opencode session delete`。
- 前置门禁：skill 只能在 **master worktree 的会话**中执行；不满足则拒绝清理模式（分析模式只读可执行）。
- 范围限定：只处理**当前应用**（当前会话 projectID 内的会话与 worktree，git 天然限定当前仓库）；硬性排除当前会话及其 worktree（自保护）。
- 候选判定（全部同时满足）：
  1. 分支类型为 `refs/heads/feature/*`；
  2. 已合并到 master（HEAD 为 master 的祖先）；
  3. 会话 `time.updated` 距今超过 15 天（默认值，可参数覆盖）；
  4. 分支 `committerdate` 距今超过 15 天；
  5. worktree `reflog` 最后时间距今超过 15 天。
- 清理顺序为硬约束：分支被 worktree checkout 时无法删除，必须先删 worktree 再删分支，最后删会话。

## Capabilities

### New Capabilities

- `and-stale-cleanup`: 老化清理 skill 的行为契约——在当前应用的 master 工作区上，对满足「feature 类型、已合并、三种不活跃时间维度同时超过阈值」的会话/分支/worktree 三元组做只读盘点与确认后级联清理。

### Modified Capabilities

（无。`and-worktree-manage` 的行为契约不变，本 change 不修改其 requirements。）

## Impact

- 新增 `skills/and-stale-cleanup/` 目录（SKILL.md + references/），位于 myagents.md 仓库内，与 `and-worktree-manage` 并列。
- 依赖 opencode CLI 与 server API：`session list/delete`（CLI 或 `GET/DELETE /api/session`）、`GET /api/worktree?projectID=`、`DELETE /api/worktree`、`GET /api/session?project=`。
- 依赖 git 命令：`worktree list/remove`、`branch -d`、`merge-base --is-ancestor`、`for-each-ref`、`reflog`、`symbolic-ref`。
- 边界：与 `and-worktree-manage` 反触发互补——收尾 skill 不跨 worktree、不做删除；本 skill 不做提交/合并/推送。
- 不修改任何现有 skill、规范文件或项目代码。
