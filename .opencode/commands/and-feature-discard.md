---
description: 环境收敛的受控废弃（执行入口=master worktree，硬顺序在 and-env-tidy 之后）：以最近一份 and-env-tidy 治理报告为候选清单（稳定小节「候选对象（未合并）」+「派生残留（无主）」），逐个归纳主要内容与删除代价，交人挑选，逐对象复验实时状态后受控删除【未合并】的迭代对象（本地 worktree / 本地分支 / 远端分支 / 会话 / 目标机 分支派生）与回收【已合并对象的派生残留】（ns / 镜像 tag，仅经标准入口 recycle --ns --branch，git 载体不碰）。当需要废弃一个已判无价值且未合并的迭代、清理其分支与远端、回收无主派生残留时使用。反触发：已合并对象的 git 载体删除（走 and-env-tidy / and-feature-admit）、迭代退出主干（走 and-feature-qualify / and-feature-admit）、扫描盘点与环境看管（走 and-env-tidy）、普通 git 操作。
---

按 and-feature-discard skill 执行任务。

先加载 and-feature-discard skill（用 skill 工具，ID 为 and-feature-discard），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

