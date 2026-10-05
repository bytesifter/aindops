# Tasks

## 1. CLI registry 修复

- [x] 1.1 修改 `cli/src/registry.ts`：删除 `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify` 三条旧条目，新增 `and-worktree-governance`（描述与 `skills/and-worktree-governance/SKILL.md` 对齐）；验证 `SKILLS` 数组恰为现行 6 项且与 `skills/` 下 and-* 目录集合一一对应
- [x] 1.2 重建编译产物：`cd cli && npm run build`；验证 `cli/dist/registry.js` 含 `and-worktree-governance` 且不含旧 3 项（对应 spec「registry 生成现行 skill 命令 / 不生成已退役 skill 命令」）
- [x] 1.3 端到端验证 command 生成：在临时目标目录以 `--repo <仓库> and update --yes` 部署，验证生成 `and-worktree-governance.md` 且不生成 `and-worktree-{analyze,cleanup,solidify}.md`（覆盖 spec 两个场景）

## 2. 仓库残留清理

- [x] 2.1 删除 3 个未跟踪旧命令文件 `.opencode/commands/and-worktree-{analyze,cleanup,solidify}.md`；验证 `git status` 不再出现、文件在磁盘上不存在
- [x] 2.2 提交自部署副本测试 `.opencode/skills/_shared/tests/test_worktree_ops_gate.py`（先核对与 `skills/_shared/tests/` 哈希一致）；验证该路径被 git 跟踪
- [x] 2.3 删除 5 处 `__pycache__/` 目录（`D:/code/andops` 的 `.opencode/skills/_shared/` 与 `skills/_shared/`、`worktree/338194/cosmic-rocket` 的 `skills/_shared/` 与 `skills/_shared/tests/`、`worktree/338194/kind-squid` 的 `skills/_shared/`）；验证目录不存在且 `git status` 无相关变更（确认从未被跟踪、`.gitignore` 已覆盖）

## 3. 环境级清理（非仓库）

- [x] 3.1 编辑 `~/.config/opencode/opencode.jsonc` 删除 `"skills": ["D:/code/andops/skills"]` 行；验证文件仍是合法 JSON、`skills` 数组不存在、`references.agents` 保留
- [x] 3.2 删除 `opencode.jsonc.bak` 与 `opencode.jsonc.andtest2.bak`；验证文件不存在
- [x] 3.3 重启 opencode 会话，验证 and-* skills 仍从项目 `.opencode/skills/` 加载（当前项目自带副本，不受全局移除影响）

## 4. README 修复

- [x] 4.1 根 `README.md` 快速开始：`and install --repo D:/code/myagents.md` → `and init --repo D:/code/andops`，注释「配置 skills 数组」→「拷贝 and-* skills 副本到项目 .opencode/」；验证文本已更新
- [x] 4.2 根 `README.md` 协作约定：修正 `.opencode/` 描述为「node_modules/ 等工具依赖与敏感文件不入库；.opencode/ 部署产物随 git 走（见 cli/README.md）」；验证文本已更新且与 `cli/README.md` 第 3 行一致
- [x] 4.3 根 `README.md` 删除「仓库改名迁移说明」整节（目录与远端均已改名完成）；验证该节不存在

## 5. 提交与集成验证

- [x] 5.1 选择性暂存清理相关文件（`cli/src/registry.ts`、`cli/dist/*.js`、`.opencode/skills/_shared/tests/`、`README.md`、删除的旧命令文件），核对 `git status` 与 diff 仅含预期变更、无关 WIP（governance 0.4.0、`_shared` 模块、`cli/bin/and.js` 等）未被扫入
- [x] 5.2 提交并核对提交内容（提交信息说明清理范围）
- [x] 5.3 集成验证：`git grep -l "and-worktree-analyze|and-worktree-cleanup|and-worktree-solidify"` 除 `openspec/changes/archive/` 历史归档与 `cli/dist/registry.js`（重建后应为空）外无残留
