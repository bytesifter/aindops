---
description: feature 侧开发后准出（执行入口=当前会话 worktree，单 skill，AI 自主执行）：在非 master 的当前 worktree 内，把一轮开发收口为【可合并分支】——固化为提交、合入 master（同步主干）、解决冲突（机械自动 / 语义交人）、经标准部署入口部署到目标测试环境验证、分层测试、产出测试证据、推送分支。当开发者完成一轮开发、需要把工作收口为可准入分支时使用。反触发：master 侧准入收口/合并/归档（走 and-feature-admit）、环境看管与其他/无会话游离态固化（走 and-env-tidy）、普通 git 操作。
---

按 and-feature-qualify skill 执行任务。

先加载 and-feature-qualify skill（用 skill 工具，ID 为 and-feature-qualify），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

