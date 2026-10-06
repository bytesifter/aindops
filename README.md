# AndOps — AI Native for DevOps

本仓库统一托管团队使用的 `AGENTS*.md` 规范文件与配套技能（`skills/`）及自举安装器（`cli/`），供所有项目拉取和引用。AndOps = AI Native for DevOps（A·N·D）。

## 仓库内容

- `AGENTS.md` — 规范体系路由表（层归属与加载的唯一权威源）
- `norms/` — 规范正文（`AGENTS-*.md` 各技术栈/领域专项规范 + `agents-defaults.yaml` 可迭代默认值）
- `skills/` — 配套审计/校验技能（and-norm-audit、and-validate-article 等）
- `cli/` — AndOps 自举安装器（`and init` / `and update`，npm 包 `@andops/cli`）
- `openspec/` — 规范体系的 OpenSpec 治理（skill 行为契约与 change）
- `docs/` — 团队愿景与流程文档（`process-vision.md` 产研流程愿景、`ops-skills-manual.md` 运维三件套操作手册）

## 快速开始（把 AndOps 部署到你的项目）

```bash
# 1. 安装 CLI（开发模式）
cd <本仓库>/cli && npm link

# 2. 到目标项目执行
cd <你的项目>
and init --repo D:/code/andops
# 生成 AGENTS.md 指针、部署 and-* 命令、拷贝 and-* skills 副本到项目 .opencode/

# 3. 更新
and update
```

详见 `cli/README.md`（安装、使用、模板自定义、注意事项）。

## 协作约定

- 规范文件遵循 `AGENTS.md` §二 的层归属与加载规则；修改 `AGENTS-*.md` 前对照既有规范体例，规范质量由 `and-norm-audit` 等 AI 审计技能按需校验。
- 工具依赖目录（`node_modules/`）与敏感文件（`.env*`、`*.pem`、`*.key` 等）不入版本库，见 `.gitignore`；`.opencode/` 部署产物（command/skills 副本）随 git 走，团队 clone 即得完整能力（见 `cli/README.md`）。
