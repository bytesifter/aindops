# MyAgents.md — 团队规范中心

本仓库统一托管团队使用的 `AGENTS*.md` 规范文件与配套技能（`skills/`），供所有项目拉取和引用。

## 仓库内容

- `AGENTS.md` — 规范体系路由表（层归属与加载的唯一权威源）
- `AGENTS-*.md` — 各技术栈/领域专项规范
- `agents-defaults.yaml` — 可迭代默认值
- `skills/` — 配套审计/校验技能（audit-norms、validate-article 等）
- `openspec/` — 规范体系的 OpenSpec 治理（skill 行为契约与 change）
- `docs/` — 团队愿景与流程文档（如产研流程愿景）

## 协作约定

- 规范文件遵循 `AGENTS.md` §二 的层归属与加载规则；修改 `AGENTS-*.md` 前对照既有规范体例，规范质量由 `audit-norms` 等 AI 审计技能按需校验。
- 工具依赖目录（`.opencode/`、`node_modules/`）与敏感文件（`.env*`、`*.pem`、`*.key` 等）不入版本库，见 `.gitignore`。
