# Spec Delta

## ADDED Requirements

### Requirement: CLI skill 注册清单与现行 skill 集合一致

CLI 的 skill 注册清单（registry，单一权威在 `cli/src/registry.ts`）SHALL 与 AndOps 仓库 `skills/` 下现行 and-* skill 目录集合保持一致：SHALL 包含 `and-worktree-governance`，SHALL NOT 包含已退役的 `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`。新增或退役 skill 时 registry SHALL 同步更新，确保 `and init`/`and update` 只按该清单生成 opencode command 文件。

#### Scenario: registry 生成现行 skill 命令

- **WHEN** 执行 `and update` 且 AndOps 仓库 `skills/` 含 `and-worktree-governance`
- **THEN** 目标项目 `.opencode/commands/` SHALL 生成 `and-worktree-governance.md` 命令文件

#### Scenario: registry 不生成已退役 skill 命令

- **WHEN** 执行 `and update` 且已退役 skill `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify` 不在 AndOps 仓库 `skills/`
- **THEN** 目标项目 `.opencode/commands/` SHALL NOT 生成对应的 `and-worktree-*.md` 命令文件
