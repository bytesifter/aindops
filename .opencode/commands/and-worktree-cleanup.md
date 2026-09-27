---
description: worktree 清理（依赖 analyze，对超龄 feature 分支确认后级联清理）
---

按 and-worktree-cleanup skill 执行任务。

先加载 and-worktree-cleanup skill（用 skill 工具，ID 为 and-worktree-cleanup），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

