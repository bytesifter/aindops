---
description: AndOps 配置层自检与智能修复（执行入口=当前项目，可分发，AI 智能判定）：对 AndOps 在一个项目里的 .opencode 配置层做只读自检——工具面/漂移、指针面、声明面（active / env）、机器声明面、执行环境面——并智能修复配置（AI 生成 / 修正声明，经确认 · 幂等 · 复检为绿），产出就绪度报告，使其他 and-* skill 可用。当用户要求检查 / 修复 AndOps 在本项目的配置与就绪、或 and init/update 后上手时使用。反触发：部署环境诊断 / 引导（走 and-qualify / and-admit / and-tidy）、机器供给 / 修复 / 回收（走 and-machine）、机械安装 / 更新 / 回滚（走 and CLI）、deploy/* 实现（走项目自身）、文档体系 / 实现自洽审计（走 and-*-audit）、普通 git 操作。
---

按 and-doctor skill 执行任务。

先加载 and-doctor skill（用 skill 工具，ID 为 and-doctor），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

