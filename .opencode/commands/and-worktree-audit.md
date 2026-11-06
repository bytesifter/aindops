---
description: and-worktree-audit 项目工作现场只读价值盘点：对项目全部 worktree（含 master 执行入口）与全部关联会话做一次价值盘点，每个现场输出会话标题、主要内容、价值档位（A 可直接推进 / B 实质未完成 / C 待裁决 / D 探讨·决策残留）与建议下一步，非价值现场进对账清单（E1-E4）。反触发：环境收敛 / 回收（走 and-env-tidy）、受控废弃（走 and-feature-discard）、feature 侧准出（走 and-feature-qualify）、master 侧准入收口（走 and-feature-admit）。
---

按 and-worktree-audit skill 执行任务。

先加载 and-worktree-audit skill（用 skill 工具，ID 为 and-worktree-audit），严格按该 skill 定义的工作流执行；若 skill 缺位，说明原因并停止，不臆断执行。
