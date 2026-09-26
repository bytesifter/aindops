# Tasks

## 1. 移除 `.githooks/`

- [x] 1.1 删除 `.githooks/` 目录及其 3 个文件（`pre-commit`、`check-spec-consistency.sh`、`test-check-spec-consistency.sh`），并验证目录与文件均不存在
- [x] 1.2 若本地 `core.hooksPath` 配置为 `.githooks`，清除该配置（`git config --unset core.hooksPath` 或按需），并验证 `git config core.hooksPath` 不再指向 `.githooks`

## 2. 重写 `.gitignore`

- [x] 2.1 将 `.gitignore` 由白名单准入制重写为常规排除制：排除 `.opencode/`、`node_modules/`、敏感文件模式（`.env*`、`*.pem`、`*.key`、`credentials*`）、Python 缓存（`__pycache__/`、`*.pyc`）、`temp/`、`*.log`、`.DS_Store`，并验证不再含 `*` 白名单行
- [x] 2.2 用 `git check-ignore` 抽查 `.opencode`、`node_modules/xxx`、`.env` 均命中排除规则，且 `AGENTS.md`、`README.md`、`docs/xxx` 不再被误排除

## 3. 更新 README

- [x] 3.1 重写 README"仓库约束"章节：移除白名单文件清单，改为仓库包含内容的正面描述；验证不再出现"只接受""白名单"字样
- [x] 3.2 重写 README"首次使用配置"与"协作约定"章节：移除 `git config core.hooksPath .githooks` 安装步骤与白名单绕过/新增条目规则；验证两处无 hook/白名单残留

## 4. 清理过期示例与收尾验证

- [x] 4.1 移除 `AGENTS-project.md` 工具依赖示例中的 `.githooks/` 提及，验证该文件不再出现 `.githooks`
- [x] 4.2 提交验证：`git add` 一个合规新增文件（如文档）并 `git commit`，确认不再被白名单 hook 拒绝（删除 `.githooks` 后无 hook 拦截），验证提交成功
