# MyAgents.md — 团队规范中心

本仓库统一托管团队使用的 `AGENTS*.md` 规范文件，供所有项目拉取和引用。

## 仓库约束

本仓库 **只接受以下文件**：

- `AGENTS.md` — 规范索引
- `AGENTS-*.md` — 各技术栈/领域专项规范
- `README.md` — 本文件
- `.gitignore` — 白名单规则
- `.githooks/` — 客户端 hook

其他任何文件均不允许提交。

## 首次使用配置

克隆后执行以下命令启用 pre-commit hook：

```bash
git config core.hooksPath .githooks
```

此后每次 `git commit` 会自动检查提交的文件是否符合白名单。

## 协作约定

- `git commit --no-verify` 可跳过 hook 检查，请仅在你清楚后果时使用
- 有意绕过 hook 提交非白名单文件视为 **故意违规**
- 如需增加新的白名单条目，请先更新 `.gitignore` 和 `.githooks/pre-commit` 中的 `ALLOWED_PATTERNS`
