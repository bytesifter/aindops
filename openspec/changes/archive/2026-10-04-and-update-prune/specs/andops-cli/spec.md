# Spec Delta

## ADDED Requirements

### Requirement: and- 命名空间保留约定

`and-` 前缀 SHALL 为 AndOps 保留命名空间。AndOps CLI 的部署与反向清理 SHALL 只作用于 `and-*` 前缀的 command 文件与 skill 目录；目标项目内自定义的 skill/command SHALL NOT 使用 `and-` 前缀（否则可能被 `and update` 清理误删）。`and update` 的反向清理 SHALL 以该命名空间为安全边界：命名空间外的任何目标文件一律不删不改。

#### Scenario: 命名空间外自定义项不受影响

- **WHEN** 目标项目 `.opencode/skills/` 含自定义 skill 目录（如 `my-tool/`，不在 AndOps skill 清单）且执行 `and update`
- **THEN** CLI SHALL NOT 删除或修改 `my-tool/` 及其他非 `and-*` 前缀的文件

#### Scenario: 自定义命名禁止使用 and- 前缀

- **WHEN** 团队在目标项目内新增自定义 skill/command 并命名
- **THEN** SHALL NOT 使用 `and-` 前缀（`and-` 为 AndOps 保留区），改用其他前缀

## MODIFIED Requirements

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，将目标项目 `.opencode/` 与 AndOps 仓库当前状态**同步**：刷新 AGENTS.md 指针（经确认）、重新生成 command 文件、刷新 skills 副本，并**清理目标侧已退役的 and-* 项**——删除 `.opencode/commands/` 中不在当前 skill 清单的 `and-*.md` 文件，删除 `.opencode/skills/` 中不在当前清单的 `and-*/` 目录；`_shared/` 跟随源（源有则覆盖、源无则删）。清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）。update SHALL NOT 删除或修改 `and-` 前缀之外的任何目标文件（用户自建项、openspec-*/opsx-* 等其他生态产物一律保留）。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新与清理。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板或 skill 内容发生变更后执行 `and update`
- **THEN** CLI SHALL 刷新目标项目 AGENTS.md（经确认）、覆盖 command 文件、覆盖 skills 副本，并报告变更项

#### Scenario: 在源仓库内执行 update

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and update` 且目标即当前目录
- **THEN** CLI SHALL 跳过 AGENTS.md 刷新，照常刷新源仓库 `.opencode/` 中的 command 与 skills 副本

#### Scenario: 清理已退役 skill

- **WHEN** 目标项目 `.opencode/commands/` 存在 `and-worktree-analyze.md`、`.opencode/skills/` 存在 `and-worktree-analyze/`，且该 skill 已从 AndOps 仓库移除，执行 `and update --yes`
- **THEN** CLI SHALL 删除该 command 文件与该 skill 目录，并报告清理项

#### Scenario: 不触碰命名空间外文件

- **WHEN** 目标项目 `.opencode/` 中存在用户自建 skill（如 `my-tool/`）与 openspec-*/opsx-* 产物，执行 `and update`
- **THEN** CLI SHALL NOT 删除或修改这些命名空间外文件

### Requirement: opencode command 部署

CLI SHALL 以 AndOps 仓库 `skills/` 目录为 skill 集合的**单一权威清单**，为该目录下的每个 `and-*` skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），拷贝部署到**目标项目** `.opencode/commands/` 目录。command 的 description SHALL 取自对应 skill 的 `SKILL.md` frontmatter；无 SKILL.md 的目录（如 `_shared/`）SHALL NOT 生成 command。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。部署到目标项目 `.opencode/commands/` 后由 opencode 项目级自动发现，SHALL NOT 写入全局 `~/.config/opencode/commands/`。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某 skill（如 `and-worktree-governance`）到目标项目
- **THEN** SHALL 生成 `and-worktree-governance.md` 到目标项目 `.opencode/commands/`，内容含描述与"加载对应 skill 执行"指令

#### Scenario: command 已存在

- **WHEN** 目标项目 `.opencode/commands/` 已存在同名 command 且内容为旧版
- **THEN** `and init`/`and update` SHALL 覆盖为新版并报告

#### Scenario: 新增 skill 目录即自动生成 command

- **WHEN** 在 AndOps 仓库 `skills/` 新增 `and-foo/`（含 SKILL.md）后执行 `and update`
- **THEN** CLI SHALL 生成 `and-foo.md` command，无需额外注册

#### Scenario: 无 SKILL.md 不生成 command

- **WHEN** `skills/_shared/` 目录无 SKILL.md
- **THEN** CLI SHALL NOT 为 `_shared/` 生成 command 文件

### Requirement: and-* skills 拷贝部署

CLI SHALL 将 AndOps 仓库 `skills/` 下的全部 `and-*` skill 目录（含共享模块 `_shared/`，以 `skills/` 目录为单一权威清单）**拷贝副本**到目标项目 `.opencode/skills/` 目录，随项目 git 走。拷贝 SHALL 为副本而非符号链接。目标项目 `.opencode/skills/` 中已存在同名 skill 时，`and update` SHALL 覆盖为 AndOps 仓库最新版本；`and init` 已存在时 SHALL 报告并询问是否覆盖（无 `--yes` 时）。本 Requirement 替代旧「skills 数组配置校验」：部署 SHALL NOT 修改任何 opencode 全局配置。

#### Scenario: 首次拷贝 skills

- **WHEN** 目标项目无 `.opencode/skills/` 且执行 `and init`
- **THEN** CLI SHALL 创建 `.opencode/skills/` 并拷贝全部 and-* skill 目录与 `_shared/` 副本

#### Scenario: update 刷新副本

- **WHEN** AndOps 仓库某 skill 内容更新后执行 `and update`
- **THEN** CLI SHALL 覆盖目标项目 `.opencode/skills/` 中对应 skill 目录为最新副本

#### Scenario: 不写全局配置

- **WHEN** `and init`/`and update` 部署 skills
- **THEN** CLI SHALL NOT 修改 `~/.config/opencode/opencode.json(c)` 的 `skills` 数组或任何全局配置
