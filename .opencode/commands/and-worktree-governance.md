---
description: worktree 治理（master 入口自动盘点，先固化后清理，git 拒绝即停，治理报告落盘）
---

按 and-worktree-governance skill 执行任务。

先加载 and-worktree-governance skill（用 skill 工具，ID 为 and-worktree-governance），严格按该 skill 定义的工作流执行：仅当当前会话处于 master worktree 时执行；全程 `git -C` 锁定目录；先固化后清理；git 拒绝即停；治理报告落盘 `.and-governance/reports/`。只处理当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。
