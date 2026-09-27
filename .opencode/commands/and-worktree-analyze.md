---
description: worktree 分析（只读盘点当前应用 worktree/会话/分支并分类展示）
---

按 and-worktree-analyze skill 执行任务。

先加载 and-worktree-analyze skill（用 skill 工具，ID 为 and-worktree-analyze），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

