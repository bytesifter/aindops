# Proposal

## Why

AndOps 的 skill 部署已从「用户级」（全局挂载 + 历史版本写入 opencode 全局配置）迁移到「项目级」（`and init/update` 部署到项目 `.opencode/`，随 git 走），但迁移后残留了多处历史内容：CLI registry 仍引用 3 个已退役的 worktree skill（导致 `and update` 持续生成指向不存在 skill 的命令）、用户级全局配置仍挂载 andops skills（与项目级副本双份并存）、仓库存在旧命令残留与部署副本不同步、README 描述与现行行为不符。这些残留需要一次性清理，让「项目级」成为唯一部署模式。

## What Changes

- **BREAKING**（环境级，非仓库）：移除 `~/.config/opencode/opencode.jsonc` 的全局 `skills` 数组，不再全局挂载 `D:/code/andops/skills`；项目级 `.opencode/skills/` 成为 and-* skills 的唯一加载源（本机已验证无其他项目依赖该全局挂载）
- 修复 CLI skill registry（`cli/src/registry.ts` + 重建 `cli/dist/registry.js`）：删除 3 条已退役条目 `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`，新增现行条目 `and-worktree-governance`，使 registry 与 `skills/` 现行 skill 集合一致
- 删除 3 个旧 command 文件残留（`D:/code/andops/.opencode/commands/and-worktree-{analyze,cleanup,solidify}.md`，未跟踪）
- 提交 `.opencode/skills/_shared/tests/test_worktree_ops_gate.py` 副本（与 `skills/_shared/tests/` 根目录一致，保持自部署副本同步）
- 清理磁盘残留：5 处 `__pycache__/` 目录（andops 2 处 + cosmic-rocket 2 处 + kind-squid 1 处，已确认从未进 git、`.gitignore` 已覆盖）
- 删除全局配置备份残留：`opencode.jsonc.bak` / `opencode.jsonc.andtest2.bak`
- 修复根 `README.md`：快速开始子命令与仓库路径（`and install --repo D:/code/myagents.md` → `and init --repo D:/code/andops`）、协作约定中 `.opencode/` 的错误描述（实际随 git 走）、移除「改名迁移说明」整节（按该节自身指示，目录与远端均已改名完成）

## Capabilities

### New Capabilities
<!-- 无新能力引入 -->

### Modified Capabilities
- `andops-cli`: CLI 的 skill 注册清单（registry）须与 AndOps 仓库 `skills/` 下现行 and-* skill 集合保持一致——含 `and-worktree-governance`，不含已退役的 `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`；command 生成只按该清单执行

## Impact

- `cli/src/registry.ts`、`cli/dist/*.js`（npm run build 重建，src+dist 一起提交）
- `~/.config/opencode/opencode.jsonc` 及备份文件（环境级，非仓库内容）
- `.opencode/commands/` 下 3 个旧命令文件、`.opencode/skills/_shared/tests/` 副本（仓库内）
- 5 处 `__pycache__/` 磁盘目录
- `README.md`（根）
- 不涉及 norms/ 规范正文、其他 spec、其他项目
