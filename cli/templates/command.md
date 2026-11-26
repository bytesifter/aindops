---
description: {{DESCRIPTION}}
---

按 {{SKILL_ID}} skill 执行任务。

<!-- 受众面：机器读面 + 人读面（AI 命令入口，渲染进用户项目 .opencode/commands/；三面定义见 norms/core/AGENTS-writing.md §11.1） -->

先加载 {{SKILL_ID}} skill（用 skill 工具，ID 为 {{SKILL_ID}}），严格按该 skill 定义的工作流执行；若 skill 缺位，说明原因并停止，不臆断执行。

