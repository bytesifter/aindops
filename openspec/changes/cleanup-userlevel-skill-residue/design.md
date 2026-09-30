# Design

## Context

AndOps 的 skill 部署已从「用户级」（历史版本写入 opencode 全局配置、全局 skills 挂载）迁移到「项目级」（`and init/update` 部署到目标项目 `.opencode/`，随 git 走）。迁移动机见 `proposal.md - Why`。

当前现状与约束：

- `cli/src/registry.ts` 的 `SKILLS` 数组是 command 生成的**单一权威**：`deployCommands` 遍历 `SKILLS` 写 `.opencode/commands/<id>.md`（见 `opencode.ts`）。该数组仍列 3 个已退役 skill（analyze/cleanup/solidify）、缺 `and-worktree-governance`。
- `skills/` 根目录是 skill 源（当前 6 个 and-* + `_shared`，其中 `_shared/tests/` 已被跟踪）；`and init/update` 把 and-* 与 `_shared/` 全量拷贝到目标 `.opencode/skills/`。
- 源仓库把 `.opencode/`（command/skills 自部署副本）随 git 跟踪。
- `deployCommands` **只写不删**：registry 修好后，已生成的历史旧命令文件不会自动消失。
- `~/.config/opencode/opencode.jsonc` 全局挂载 `D:/code/andops/skills`；`cli/README.md` 第 46 行已把该残留记为「可按需手动清理」，根 `README.md` 则未同步（仍用旧命令名/旧仓库路径/旧部署描述）。

## Goals / Non-Goals

**Goals:**
- registry 与 `skills/` 现行 6 个 skill 集合一致（含 governance，不含 3 个退役项），`and init/update` 生成正确命令
- 移除全局 skills 挂载，项目级 `.opencode/skills/` 成为唯一加载源
- 清掉迁移后遗留的脏文件与磁盘垃圾，修复根 README 描述

**Non-Goals:**
- 不改变 CLI 部署行为（不新增「清理陈旧命令」逻辑——那是行为变更，另立 change）
- 不处理 openspec 归档/进行中 change、norms/ 规范正文、远端 feature 分支、其他 worktree（属治理范围）
- 不改 `.gitignore`（pycache 已被 `__pycache__/` + `*.pyc` 覆盖）

## Decisions

**D1: registry 修复 = 数据修正，非行为变更**
`registry.ts` 的 `SKILLS` 数组改为现行 6 项（3 删 1 增），用 `npm run build`（tsc）重建 `cli/dist/`，src+dist 一起提交。
- 备选：给 CLI 加「按 registry 清旧命令」的 prune 逻辑 → 拒绝：改变 CLI 行为，需要独立 spec/change，超出本次清理范围；存量残留用一次性手动删除解决。

**D2: 全局 skills 挂载移除（环境级）**
编辑 `~/.config/opencode/opencode.jsonc`，删除 `"skills": [...]` 行（仅删 skills 数组，保留 `references.agents` 规范体系指针）。
- 备选：保留作未初始化项目的兜底 → 拒绝：造成与项目级副本双份并存、且依赖开发目录路径；本机已扫描确认无其他项目依赖该挂载。
- 生效需重启 opencode 会话。

**D3: 旧命令文件手动删除**
删除 3 个未跟踪的 `.opencode/commands/and-worktree-{analyze,cleanup,solidify}.md`。它们由旧 registry 生成、指向不存在的 skill。

**D4: 自部署副本 tests 同步（用户选定选项 1）**
提交 `.opencode/skills/_shared/tests/test_worktree_ops_gate.py`（已核对与 `skills/_shared/tests/` 根副本哈希一致），保持自部署副本与源同步。
- 备选：让部署排除 `tests/` → 拒绝：改 CLI 行为，超出范围。

**D5: 提交卫生（选择性暂存）**
`D:/code/andops` 工作树存在无关未提交 WIP（governance SKILL 0.4.0、`_shared` 模块、`cli/bin/and.js`）。本次只 stage 清理相关文件：`cli/src/registry.ts`、`cli/dist/*.js`、`.opencode/skills/_shared/tests/`、`README.md`、删除的旧命令文件；绝不把 WIP 扫进提交。

## Risks / Trade-offs

- [移除全局挂载后，未部署过 `.opencode/skills/` 的项目失去 and-* skills] → 本机已验证无此类项目；`cli/README.md` 已把项目级部署写为唯一机制；如需兜底可再评估
- [dist 重建与 src 漂移] → src+dist 同次提交，重建后核对 `registry.js` 内容
- [选择性暂存误伤 WIP] → 仅对明确路径 `git add`，提交前核对 `git status`/diff
- [README 修改与 cli/README 不一致] → 根 README 只做必要修正，迁移说明指向 `cli/README.md` 权威描述

## Migration Plan

1. **环境级**：编辑 `opencode.jsonc` 删 skills 行；删除 `.bak` 两个备份；重启 opencode 会话生效
2. **仓库级**：改 `registry.ts` → `npm run build` → 选择性暂存并提交（含 tests 副本、README、删除旧命令文件）
3. **验证**：在临时目标目录跑 `and update --yes`，确认生成 `and-worktree-governance.md` 且不生成 3 个退役命令；`git status` 仅含预期变更

## Open Questions

无阻塞性开放问题。执行落点（master 或 feature worktree）与 WIP 处理在 apply 阶段按当时仓库状态决定。
