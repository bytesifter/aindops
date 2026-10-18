---
description: AndOps 项目智能诊断与配置自理（执行入口=当前项目，可分发，AI 智能判定）：对当前项目做只读五面诊断——配置（.opencode 声明 / 机器声明面 machines/ / 项目层面 deploy/ 配置与 deploy/project.yaml）· skill（工具面 / 漂移）· 机器（环境就绪，经入口就绪读面 + 机器底座只读转述）· 项目实现（入口契约的可观测形态）· 制品（镜像清单齐备与命名）——并对配置问题做智能修复（缺补 / 错正，经确认 · 幂等 · 复检为绿），提供整备（经入口驱动制品预热 warm + 生成缺失声明）与就绪度报告，使其他 and-* skill 与项目入口可用。当用户要求检查 / 修复 AndOps 在本项目的配置与就绪、或 and init/update 后上手时使用。反触发：部署环境诊断 / 引导（走 and-feature-qualify / and-feature-admit / and-env-tidy）、机器供给 / 修复 / 回收（走 and-machine-manage）、机械安装 / 更新 / 回滚（走 and CLI）、实现缺陷修复（走项目自身）、制品清理（走 and-env-tidy）、文档体系 / 实现自洽审计（走 and-*-audit）、普通 git 操作。
---

按 and-env-ready skill 执行任务。

先加载 and-env-ready skill（用 skill 工具，ID 为 and-env-ready），严格按该 skill 定义的工作流执行；只处理当前 worktree / 当前项目，不跨项目操作。若 skill 缺位，说明原因并停止，不臆断执行。

