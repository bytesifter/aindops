---
description: and-worktree-audit 项目工作现场只读在途盘点：以 change 行看板直接回答「什么还在途」——每行 = change 名 | 进度 done/total | 载体形态（A 现场承载 / B 分支承载无现场 / C master 登记未开工）| 会话亲缘 | 活跃（14 天政策线）| 值得？ | 可以？ | 建议下一步；在途 = 未完成 × 活跃，零在途即可空头条；非在途残留进对账清单（E1 已并入干净 / E2 detached 旧 master / E3 注册表幽灵·无会话孤儿 / E4 滞后镜像残留）并经 L2.5 证据预消化（mismatch 四分类，仅真未知上送待人工确认）。输入为项目（经 master worktree 入口锚定），输出为面向人的盘点报告。反触发：环境收敛 / 回收 / 会话闲置回收（走 and-env-tidy）、受控废弃（走 and-feature-discard）、feature 侧准出（走 and-feature-qualify）、master 侧准入收口（走 and-feature-admit）。
---

按 and-worktree-audit skill 执行任务。

先加载 and-worktree-audit skill（用 skill 工具，ID 为 and-worktree-audit），严格按该 skill 定义的工作流执行；若 skill 缺位，说明原因并停止，不臆断执行。

