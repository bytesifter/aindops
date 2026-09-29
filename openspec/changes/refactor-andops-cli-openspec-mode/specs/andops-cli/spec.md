# Spec Delta

## MODIFIED Requirements

### Requirement: AGENTS.md 规范入口拷贝

`and init` SHALL 从 `cli/templates/AGENTS.md.template` 读取模板，替换 `{{PROJECT_NAME}}`（目标项目名）与 `{{ANDOPS_REPO}}`（AndOps 仓库路径）占位符，生成目标项目的 `AGENTS.md` 指针。目标项目已存在 `AGENTS.md` 时 SHALL 中断该步骤并提示人工先处理，SHALL NOT 自动覆盖、不询问覆盖、不合并。SHALL NOT 拷贝 AndOps 仓库根的完整 AGENTS.md。目标目录与 AndOps 仓库根相同时 SHALL **跳过** AGENTS.md 指针生成并报告"源仓库跳过"，SHALL NOT 生成指向自己的指针，也 SHALL NOT 因该步骤中止其余部署步骤。

#### Scenario: 首次拷贝

- **WHEN** 目标项目无 `AGENTS.md`
- **THEN** CLI SHALL 读模板、替换 `{{PROJECT_NAME}}` 与 `{{ANDOPS_REPO}}` 占位符，生成目标项目 AGENTS.md 指针（引用 AndOps 规范体系路径），无残留占位符

#### Scenario: 已存在 AGENTS.md

- **WHEN** 目标项目已存在 `AGENTS.md`
- **THEN** CLI SHALL 报告存在并中断该步骤，提示人工先处理，SHALL NOT 覆盖或自动改写

#### Scenario: 在源仓库内执行 init

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and init` 且目标即当前目录
- **THEN** CLI SHALL 跳过 AGENTS.md 指针生成并报告"源仓库跳过"，SHALL NOT 生成/覆盖源仓库 AGENTS.md，其余步骤（command/skills 拷贝）照常执行

### Requirement: opencode command 部署

CLI SHALL 为每个已注册 skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），拷贝部署到**目标项目** `.opencode/commands/` 目录。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。部署到目标项目 `.opencode/commands/` 后由 opencode 项目级自动发现，SHALL NOT 写入全局 `~/.config/opencode/commands/`。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某 skill（如 `and-worktree-governance`）到目标项目
- **THEN** SHALL 生成 `and-worktree-governance.md` 到目标项目 `.opencode/commands/`，内容含描述与"加载对应 skill 执行"指令

#### Scenario: command 已存在

- **WHEN** 目标项目 `.opencode/commands/` 已存在同名 command 且内容为旧版
- **THEN** `and init`/`and update` SHALL 覆盖为新版并报告

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，重新执行部署职责（刷新 AGENTS.md 指针、重新生成 command 文件、刷新 skills 副本），确保目标项目 `.opencode/` 与 AndOps 仓库当前状态一致。update SHALL 不删除目标项目除本次部署外的其他文件。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板或 skill 内容发生变更后执行 `and update`
- **THEN** CLI SHALL 刷新目标项目 AGENTS.md（经确认）、覆盖 command 文件、覆盖 skills 副本，并报告变更项

#### Scenario: 在源仓库内执行 update

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and update` 且目标即当前目录
- **THEN** CLI SHALL 跳过 AGENTS.md 刷新，照常刷新源仓库 `.opencode/` 中的 command 与 skills 副本

### Requirement: 源仓库防护

`and init`/`and update` SHALL 在部署前检测目标目录是否与 AndOps 仓库根相同（`targetDir == repoRoot`）。相同时 SHALL **仅跳过 AGENTS.md 步骤**（AGENTS.md 规范入口拷贝的源仓库场景）并报告，SHALL NOT 整体报错停止，SHALL 继续执行 command/skills 部署。源仓库的 AGENTS.md 是权威路由表，SHALL NOT 被覆盖或改写。

#### Scenario: 在源仓库内执行 install

- **WHEN** 用户在 AndOps 源仓库根目录内执行旧命令 `and install`（已废弃，等价于 `and init`）且目标即当前目录
- **THEN** CLI SHALL 检测 targetDir 等于 repoRoot，跳过 AGENTS.md 生成，继续部署 command/skills 副本，并报告"源仓库跳过 AGENTS.md"，SHALL NOT 整体报错停止

#### Scenario: 在源仓库内执行 init

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and init` 且目标即当前目录
- **THEN** CLI SHALL 检测 targetDir 等于 repoRoot，跳过 AGENTS.md 生成，继续部署 command/skills 副本，并报告"源仓库跳过 AGENTS.md"

### Requirement: 写操作确认门禁

无 `--yes` 时，`and init`/`and update` 的写操作（AGENTS.md 生成、command/skills 拷贝覆盖）SHALL 在写前请求用户确认，未确认 SHALL 不执行该写操作。`--yes` 时 SHALL 跳过确认直接执行。源仓库 AGENTS.md 跳过步骤不产生写操作，SHALL 不要求确认。

#### Scenario: 无 --yes 要求确认

- **WHEN** 用户执行 `and init` 且未提供 `--yes`，存在待执行的写操作
- **THEN** CLI SHALL 在写前请求确认，未确认 SHALL 不执行

#### Scenario: --yes 跳过确认

- **WHEN** 用户执行 `and init` 且提供 `--yes`
- **THEN** CLI SHALL 跳过确认直接执行全部写操作

## ADDED Requirements

### Requirement: and init 部署到目标项目

`and init` SHALL 以**当前工作目录**为目标项目部署（照 openspec init 模式）：用户在目标项目内执行 `and init --repo <AndOps仓库>`。目标项目路径 SHALL 取当前目录。部署内容 SHALL 为三项——AGENTS.md 指针（见 AGENTS.md 规范入口拷贝）、and-* command 文件拷贝到目标项目 `.opencode/commands/`（见 opencode command 部署）、and-* skills 拷贝到目标项目 `.opencode/skills/`（见 and-* skills 拷贝部署）。当前目录无效（不存在/不可写/非目录）时 SHALL 报错并停止。目标目录与 AndOps 仓库根相同时 SHALL 按"源仓库跳过 AGENTS.md"处理（见 AGENTS.md 规范入口拷贝），SHALL NOT 整体拒绝。`--repo` 缺省时 SHALL 读环境变量 `ANDOPS_REPO`；未设 `ANDOPS_REPO` 且未传 `--repo` 时 SHALL 报错要求提供，SHALL NOT 使用硬编码默认路径。

#### Scenario: 全新目标项目初始化

- **WHEN** 用户在尚无任何 AndOps 配置的目标项目目录内执行 `and init --repo <AndOps>`
- **THEN** CLI SHALL 生成 AGENTS.md 指针、拷贝全部 and-* command 文件到项目 `.opencode/commands/`、拷贝全部 and-* skills 到项目 `.opencode/skills/`，并报告每项完成状态

#### Scenario: 无效目标路径

- **WHEN** 当前工作目录不存在或不可写
- **THEN** CLI SHALL 报错说明原因并停止，不产生部分部署

#### Scenario: 当前目录为目标

- **WHEN** 用户在目标项目目录内执行 `and init --repo <AndOps>`
- **THEN** CLI SHALL 以当前目录为目标，部署 AGENTS.md 指针、command 文件、skills 拷贝

#### Scenario: 缺失仓库参数

- **WHEN** 用户执行 `and init` 且未提供 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供 AndOps 仓库路径（`--repo` 或 `ANDOPS_REPO`），SHALL NOT 使用硬编码默认路径

### Requirement: and-* skills 拷贝部署

CLI SHALL 将 AndOps 仓库 `skills/` 下的全部已注册 `and-*` skill 目录（含共享模块 `_shared/`）**拷贝副本**到目标项目 `.opencode/skills/` 目录，随项目 git 走。拷贝 SHALL 为副本而非符号链接。目标项目 `.opencode/skills/` 中已存在同名 skill 时，`and update` SHALL 覆盖为 AndOps 仓库最新版本；`and init` 已存在时 SHALL 报告并询问是否覆盖（无 `--yes` 时）。本 Requirement 替代旧「skills 数组配置校验」：部署 SHALL NOT 修改任何 opencode 全局配置。

#### Scenario: 首次拷贝 skills

- **WHEN** 目标项目无 `.opencode/skills/` 且执行 `and init`
- **THEN** CLI SHALL 创建 `.opencode/skills/` 并拷贝全部 and-* skill 目录与 `_shared/` 副本

#### Scenario: update 刷新副本

- **WHEN** AndOps 仓库某 skill 内容更新后执行 `and update`
- **THEN** CLI SHALL 覆盖目标项目 `.opencode/skills/` 中对应 skill 目录为最新副本

#### Scenario: 不写全局配置

- **WHEN** `and init`/`and update` 部署 skills
- **THEN** CLI SHALL NOT 修改 `~/.config/opencode/opencode.json(c)` 的 `skills` 数组或任何全局配置

## REMOVED Requirements

### Requirement: and install 部署到目标项目

**Reason**: 命令改名 `and install` → `and init`（对齐 openspec init 语义），部署语义同步更新（AGENTS.md/command/skills 全部面向目标项目 `.opencode/`）。

**Migration**: 使用 `and init` 替代；已安装环境重跑 `and init`/`and update` 迁移到新部署模型。

### Requirement: skills 数组配置校验

**Reason**: 部署模型改为「拷贝 skills 到目标项目 `.opencode/skills/` 随 git 走」，不再依赖全局 opencode 配置的 `skills` 数组指向 AndOps 仓库；修改全局配置与团队规范随项目走的定位冲突，且是新成员 clone 项目后能力缺失的根因之一。

**Migration**: 使用 `and init`/`and update` 的目标项目 `.opencode/skills/` 拷贝部署替代；已存在的全局 `skills` 数组配置可保留（不影响新机制）或按需手动清理，CLI 不再管理。

### Requirement: skills 配置写后验证

**Reason**: 对应「skills 数组配置校验」的全局配置写入机制一并移除；不再修改全局 `opencode.json(c)`，故写后 JSON 验证与回滚逻辑随之退役。

**Migration**: 无替代必要——CLI 不再写全局配置；目标项目 `.opencode/skills/` 为文件拷贝，无配置损坏风险。
