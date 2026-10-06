# Spec Delta

## MODIFIED Requirements

### Requirement: opencode command 部署

CLI SHALL 以 AndOps 仓库 `skills/` 目录为 skill 集合的**单一权威清单**，为该目录下的每个 `and-*` skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），拷贝部署到**目标项目** `.opencode/commands/` 目录。command 的 description SHALL 取自对应 skill 的 `SKILL.md` frontmatter；无 SKILL.md 的目录（如 `_shared/`）SHALL NOT 生成 command。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。部署到目标项目 `.opencode/commands/` 后由 opencode 项目级自动发现，SHALL NOT 写入全局 `~/.config/opencode/commands/`。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某 skill（如 `and-dev-governance`）到目标项目
- **THEN** SHALL 生成 `and-dev-governance.md` 到目标项目 `.opencode/commands/`，内容含描述与"加载对应 skill 执行"指令

#### Scenario: command 已存在

- **WHEN** 目标项目 `.opencode/commands/` 已存在同名 command 且内容为旧版
- **THEN** `and init`/`and update` SHALL 覆盖为新版并报告

#### Scenario: 新增 skill 目录即自动生成 command

- **WHEN** 在 AndOps 仓库 `skills/` 新增 `and-foo/`（含 SKILL.md）后执行 `and update`
- **THEN** CLI SHALL 生成 `and-foo.md` command，无需额外注册

#### Scenario: 无 SKILL.md 不生成 command

- **WHEN** `skills/_shared/` 目录无 SKILL.md
- **THEN** CLI SHALL NOT 为 `_shared/` 生成 command 文件

### Requirement: CLI skill 注册清单与现行 skill 集合一致

CLI 的 skill 集合以 AndOps 仓库 `skills/` 目录为**单一权威**（该目录下的 `and-*` 子目录集合即注册清单；`cli/src/registry.ts` 不再维护独立清单）。CLI SHALL 按该目录集合派生 command 与 skills 副本：`and init`/`and update` SHALL 只按该目录生成 opencode command 文件，SHALL NOT 依赖任何独立维护的 skill 清单。新增 skill SHALL 只需在 `skills/` 下建立含 `SKILL.md` 的 `and-*` 目录；退役 skill 从 `skills/` 移除后，`and update` 的反向清理 SHALL 移除目标项目对应的 command 文件与 skill 副本（见「and update 幂等更新」）。已退役 skill（`and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`）SHALL NOT 出现在该集合中。

#### Scenario: registry 生成现行 skill 命令

- **WHEN** 执行 `and update` 且 AndOps 仓库 `skills/` 含 `and-dev-governance`
- **THEN** 目标项目 `.opencode/commands/` SHALL 生成 `and-dev-governance.md` 命令文件

#### Scenario: registry 不生成已退役 skill 命令

- **WHEN** 执行 `and update` 且 `skills/` 不含已退役 skill `and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`
- **THEN** 目标项目 `.opencode/commands/` SHALL NOT 生成对应的 `and-worktree-*.md` 命令文件
