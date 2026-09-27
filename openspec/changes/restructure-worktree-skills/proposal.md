# Proposal

## Why

现存的 worktree 管理能力割裂在两个 skill 里：`and-worktree-manage`（单 worktree 收尾）与 `and-stale-cleanup`（老化清理），两者各自内嵌一套只读「分析」模式，逻辑重复且口径不一；`and-stale-cleanup` 的候选判定要求「三种时间维度同时超阈值」，实测中几乎无候选（本地无 feature 分支），能力形同鸡肋。同时收尾链中「合并 master」本属低风险动作却要求逐次确认，违背「默认执行、特殊才探索」的使用直觉。本次将三个模式——**分析 / 清理 / 固化**——重组为三个独立 skill，统一盘点分类口径，清理判定放宽为「各自超龄即提示」，合并改为默认执行。

## What Changes

- **BREAKING** 移除 skill `and-worktree-manage` 与 `and-stale-cleanup`（目录与 spec），由下述三个 skill 取代。
- 新增 skill `and-worktree-analyze`：只读盘点当前应用（当前 projectID）全部 worktree/会话/分支，按分类展示（活跃可固化 / 超龄可清理 / 游离态 / 无沙箱 / 非 feature 分支），产物只进对话上下文、**不落盘**。
- 新增 skill `and-worktree-cleanup`（由 `and-stale-cleanup` 改名演化）：**依赖 analyze 前置盘点**，对超龄（默认 15 天，可参数覆盖）的 feature 分支做确认后级联清理（worktree → 分支 → 会话）。判定从「三种时间维度同时超阈值」放宽为「分支/会话/worktree **各自**超龄即提示、各自独立判定」。
- 新增 skill `and-worktree-solidify`（由 `and-worktree-manage` 改名演化）：**依赖 analyze 前置盘点**，对目标 worktree 执行收尾固化（提交 → 落分支 → 合并 master → 推送）。**合并 master 改为默认直接执行**：冲突预判（`git merge-tree`）无冲突即执行，仅在冲突或异常时停下来探索；提交信息与分支名仍需用户确认。
- 三个 skill 共享的盘点/门禁/分类逻辑抽到 `skills/_shared/`（已有 `_shared/skill_cache.py` 先例），避免三处重复。
- 行为修正细节（来自探索结论）：清理目标限定 feature 分支（游离态/无沙箱仅提示不清理）；「已合并 master」作为清理候选前置条件保留，最终删除安全兜底仍用 `git branch -d`（失败即停，不用 `-D`）。

## Capabilities

### New Capabilities

- `and-worktree-analyze`: 只读盘点当前应用的全部 worktree/会话/分支并分类展示，产物经对话上下文传递给清理/固化 skill，不落盘。
- `and-worktree-cleanup`: 依赖 analyze 前置盘点，对「超龄 feature 分支（默认 15 天）」做确认后级联清理（worktree → 分支 → 会话），各时间维度独立判定。
- `and-worktree-solidify`: 依赖 analyze 前置盘点，对目标 worktree 执行收尾固化链（提交 → 落分支 → 合并 master → 推送），合并默认直接执行、仅冲突时探索。

### Modified Capabilities

（无。`and-worktree-manage` 与 `and-stale-cleanup` 两个旧能力被移除并由新能力取代，属替换而非修改。）

## Impact

- skill 目录：`skills/and-worktree-manage/`、`skills/and-stale-cleanup/` 删除；新增 `skills/and-worktree-analyze/`、`skills/and-worktree-cleanup/`、`skills/and-worktree-solidify/`；`skills/_shared/` 扩充共享盘点逻辑。
- spec：`openspec/specs/and-worktree-manage/`、`openspec/specs/and-stale-cleanup/` 移除；新增对应三个能力 spec。
- 引用方：任何指向旧 skill 名（`and-worktree-manage` / `and-stale-cleanup`）的文档、规范、AGENTS 索引需同步更新。
- 依赖：opencode server API（`/api/session`、`/api/worktree`）与 git 命令（`worktree`、`branch -d`、`merge-tree`、`for-each-ref`、`reflog`、`symbolic-ref`）不变；API 契约沿用已验证端点。
- 边界：本 change 只重组 skill 与行为契约，不触碰 opencode 本体、不实现新 API、不改 `_shared/skill_cache.py` 之外的共享脚本行为（仅按需扩展）。
