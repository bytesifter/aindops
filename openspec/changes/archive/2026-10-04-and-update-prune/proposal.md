# Proposal

## Why

`and update` 的部署语义是**单向幂等**：只覆盖源仓库里有的 command 与 skill，从不删除目标侧已从源消失的项。skill 退役（从 `skills/` 与 registry 移除）后，已 init 过的项目 `.opencode/` 中会永久残留旧 command 与旧 skill 目录——僵尸命令仍可被 `/and-<id>` 触发、可执行，与规范体系"唯一入口"声明冲突（如 `and-worktree-analyze` 等三模式退役后在 myagent 项目残留）。同时 skill 集合存在**两份人工同步的清单**（`cli/src/registry.ts` 的 SKILLS 数组 + `skills/` 目录），漂移风险持续存在。

## What Changes

- `and update` 增加**反向清理（prune）**：对比源清单，删除目标侧 `.opencode/commands/` 中不在 registry 的 `and-*.md`，删除 `.opencode/skills/` 中不在源 `skills/` 的 `and-*/` 目录；`_shared/` 跟随源（源有则覆盖、源无则删）。`--yes` 跳过确认，否则先列出将删项请求确认。**BREAKING**：`and update` 行为从"不删任何文件"变为"清理已退役的 and-* 项"（对 `and-` 前缀之外的文件一律不动）。
- **registry 收敛为 skills/ 目录单一权威**：`deployCommands` 改为遍历 AndOps 仓库 `skills/` 目录（`and-*` 子目录），删除 `cli/src/registry.ts` 的 `SKILLS` 数组；command 的 description 改从对应 `SKILL.md` frontmatter 读取。新增 skill 只需建目录，command 自动生成。
- **`and-` 命名空间约定**：`and-` 前缀为 AndOps 保留命名空间，项目内自定义 skill/command 不得使用 `and-` 前缀——这是反向清理的安全边界（只清理 and-* 命名空间，绝不触碰用户自建项与 openspec-*/opsx-* 等其他生态产物）。
- `cli/README.md` 更新：`and update` 说明"同步到源的最新状态（含清理已退役项）"与命名空间约定。

## Capabilities

### New Capabilities

- 无

### Modified Capabilities

- `andops-cli`: `and update` 从"只增不删"改为"同步到源（含反向清理已退役 and-* 项）"；command 生成的清单权威从 registry 数组改为 `skills/` 目录；新增 `and-` 命名空间保留约定。

## Impact

- 代码：`cli/src/registry.ts`（删除 SKILLS 数组）、`cli/src/opencode.ts`（`deployCommands` 改遍历 skills/ 目录 + 新增 prune 逻辑）、`cli/dist/`（重建编译产物）、`cli/README.md`（行为与约定说明）。
- 行为：存量项目执行一次 `and update` 后，已退役 skill 的 command 与目录被清理（如 myagent 的三模式残留）。
- 依赖：无新增外部依赖；CLI 现有 TS + node:fs 能力即可实现。
- 兼容：`and init` 行为不变；`and update` 对 `and-` 命名空间外文件零影响。
