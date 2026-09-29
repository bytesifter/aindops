# Proposal

## Why

项目治理（`project-governance-anchor` 方向，未归档）的会话判定是"**存在即活跃**"——会话只要存在就保护其 worktree，无时间信号，导致空壳会话/闲置沙箱无限堆积。推演结论：**会话对话内容是 git 不可见的**，git 状态（已合并+干净）只能证明"代码工作"完成，无法证明"会话没有新内容"；会话生命周期必须由**会话最后活动时间**驱动。同时固化应无条件（有可固化内容每次治理就固化，不等过期），代码对象终端态（已合并+干净+change 完成态）直接清理（git 足够，不等会话闲置）。

## What Changes

- **BREAKING** 修订 `and-worktree-governance`：引入**双信号模型**——代码对象（分支/worktree）由 git 状态驱动，会话对象由会话闲置时间驱动：
  - **固化无条件**：有可固化内容（未提交工作/游离未入主干提交）→ 每次治理即固化（提交/落分支/合并 master→feature 同步/推送），不等会话过期。
  - **代码终端态清理**：分支已合并 master + 工作区干净 + change 非 in-progress（或孤儿已合并）→ 删分支 + 删 worktree，git 状态足够，**不等会话闲置**。
  - **会话闲置回收**：会话闲置 > `session_idle_days`（默认 15 天）→ 删会话（工作已固化后）；活跃会话保留（可能产生 git 不可见的新内容）。
  - **未合并对象处置**：未合并分支保留（待合并/进行中），沙箱+会话按闲置时间回收（`recycle`）。
  - **会话判定从"存在即活跃"改为"time_updated 在阈值内才活跃"**。
- **BREAKING** `agents-defaults.yaml` 新增 `session_idle_days: 15`（语义=会话闲置阈值，区别于已废弃的 worktree 年龄阈值）。
- **存量处置**：关闭 `project-governance-anchor`（complete 未归档，模型被本 change 取代，不归档其 spec delta）；其实现（引擎/SKILL/规范）由本 change 任务修订。移除主 specs 残留的旧能力 `and-worktree-manage`、`and-stale-cleanup`。

## Capabilities

### New Capabilities

- `and-worktree-governance`: 项目级 worktree 治理（双信号模型）——锚点=项目，一次盘点关联 change/worktree/分支/会话（含 time_updated）；总览先行（看清）；固化无条件；代码对象按 git 终端态清理（已合并+干净+非 in-progress）；会话按闲置时间回收（>15 天）；未合并保留分支待合并；合并 feature→master 划出（审核能力）；git 拒绝即停；报告落盘。

### Modified Capabilities

- `and-worktree-manage`: 全部要求删除（REMOVED）——旧逐布确认收尾链被项目治理取代（主 specs 残留）。
- `and-stale-cleanup`: 全部要求删除（REMOVED）——旧老化清理被项目治理取代（主 specs 残留）。

## Impact

- **共享引擎**：`_shared/worktree_classify.py` 会话判定改为 time_updated 阈值（session_idle_days）；处置增加 `recycle`（回收沙箱会话保留分支）；代码终端态与会话闲置分治。`worktree_inventory.py` 会话已含 time_updated（无需改动数据源，仅消费）。`worktree_gate.py` 门控不变（change in-progress 保护分支）。
- **skill 目录**：`skills/and-worktree-governance/SKILL.md` + references 修订（双信号、会话闲置、recycle、报告含会话状态）。
- **规范**：`norms/AGENTS-worktree-governance.md` 修订（双信号模型、会话闲置标准、代码终端态清理、固化无条件）。
- **默认值**：`norms/agents-defaults.yaml` 新增 `session_idle_days: 15`。
- **spec**：`openspec/specs/and-worktree-manage/`、`and-stale-cleanup/` 移除；`and-worktree-governance` 重定义（project-governance-anchor 未归档，主 specs 无此能力，直接 ADDED）。
- **依赖**：openspec CLI（change 状态）、opencode API（会话 time_updated）、git 命令不变。
- **流程**：关闭 `project-governance-anchor` change 目录（不归档其 spec delta，避免与重定义的 governance 冲突）。
