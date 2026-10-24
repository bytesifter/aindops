---
description: 项目级环境收敛（执行入口=master worktree，单 skill，AI 自主执行，双信号模型）：以项目（projectID）为锚点盘点关联 change / worktree / 功能分支 / 会话，先落报告总览再快速处理——游离态固化（其他/无会话的 detached worktree 有工作即落分支保工作；当前会话游离态归 and-feature-qualify）→ 清理审计 + 兜底（已合并 + 干净）→ 集群侧派生残留对账（只读；残留入报告稳定小节，交 and-feature-discard 经入口回收）→ 会话闲置回收 → 应用制品/缓存占用分析（报告 · 人工确认后经入口清理）。feature 态固化与当前会话游离态固化归 and-feature-qualify，feature→master 合并与 master 收口提交与变更归档归 and-feature-admit，基础镜像预热归 and-feature-qualify / and-feature-admit，本 skill 只做环境看管、其他/无会话游离态固化与应用制品清理。当用户要求看管项目 worktree 状态、游离态收尾固化、回收本地残留与过期会话、排查集群侧无主残留、分析清理应用制品/缓存时使用。反触发：feature 侧准出与固化、当前会话游离态固化（走 and-feature-qualify）、feature→master 合并 / 归档（走 and-feature-admit）、基础镜像预热（走 and-feature-qualify / and-feature-admit）、worktree 创建（opencode 内置）、普通 git 操作。
---

按 and-env-tidy skill 执行任务。

先加载 and-env-tidy skill（用 skill 工具，ID 为 and-env-tidy），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

