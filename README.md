# AndOps — AI Native for DevOps

本仓库统一托管团队使用的 `AGENTS*.md` 规范文件与配套技能（`skills/`）及自举安装器（`cli/`），供所有项目拉取和引用。AndOps = AI Native for DevOps（A·N·D）。

## 仓库内容

- `AGENTS.md` — 规范体系路由表（层归属与加载的唯一权威源）
- `norms/` — 规范正文（`AGENTS-*.md` 各技术栈/领域专项规范 + `agents-defaults.yaml` 可迭代默认值）
- `skills/` — 配套审计/校验技能（and-norm-audit、and-validate-article 等）
- `cli/` — AndOps 自举安装器（`and install` / `and update`，npm 包 `@andops/cli`）
- `openspec/` — 规范体系的 OpenSpec 治理（skill 行为契约与 change）
- `docs/` — 团队愿景与流程文档（如产研流程愿景）

## 快速开始（把 AndOps 部署到你的项目）

```bash
# 1. 安装 CLI（开发模式）
cd <本仓库>/cli && npm link

# 2. 到目标项目执行
cd <你的项目>
and install --repo D:/code/myagents.md
# 生成 AGENTS.md 指针、部署 and-* 命令、配置 skills 数组

# 3. 更新
and update
```

详见 `cli/README.md`（安装、使用、模板自定义、注意事项）。

## 协作约定

- 规范文件遵循 `AGENTS.md` §二 的层归属与加载规则；修改 `AGENTS-*.md` 前对照既有规范体例，规范质量由 `and-norm-audit` 等 AI 审计技能按需校验。
- 工具依赖目录（`.opencode/`、`node_modules/`）与敏感文件（`.env*`、`*.pem`、`*.key` 等）不入版本库，见 `.gitignore`。

## 仓库改名迁移说明

本项目已从 `myagents.md` 更名为 **AndOps**（AI Native for DevOps）。仓库内文档已统一为新名；以下环境级改名需手动处理：

- **本地目录**：`D:/code/myagents.md` → `D:/code/andops`（需同步更新引用方）
- **git 远端**：`bytesifter/myagents.md.git` → `bytesifter/andops.git`（在 gitee 网页改名后更新 remote）
- **受影响引用点**：
  - 其他项目 `AGENTS.md` 若指向 `D:/code/myagents.md/AGENTS.md` 作为规范体系指针
  - opencode 全局配置 `~/.config/opencode/opencode.json(c)` 的 `references.agents.path` 与 `skills` 数组中的 `D:/code/myagents.md/skills` 路径

目录/远端改名完成后，本段说明可移除。
