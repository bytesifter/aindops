# Spec Delta

## ADDED Requirements

### Requirement: skill 分发范围（可分发 / 仅本仓）

系统 SHALL 支持将 AndOps 仓库中的 skill 区分为**可分发**（默认）与**仅本仓**两类。仅本仓 skill SHALL 只在 AndOps 仓库本身安装 / 使用；`and init` / `and update` SHALL NOT 为其生成 command 文件，SHALL NOT 拷贝其 skill 副本到目标项目 `.opencode/skills/`；在非 AndOps 的项目中 SHALL NOT 可用。可分发 skill 的行为（生成 command、拷贝副本、反向清理）SHALL 保持不变。

#### Scenario: 仅本仓 skill 不分发

- **WHEN** 在非 AndOps 的项目中执行 `and init` / `and update`，且 `skills/` 中存在标记为仅本仓的 skill
- **THEN** 目标项目 `.opencode/commands/` 与 `.opencode/skills/` SHALL NOT 出现该 skill 的 command 与副本

#### Scenario: 在源仓库内仅本仓 skill 可用

- **WHEN** 在 AndOps 仓库内执行 `and init` / `and update`
- **THEN** 仅本仓 skill SHALL 照常安装于源仓库 `.opencode/`

#### Scenario: 可分发 skill 不受影响

- **WHEN** 执行 `and init` / `and update` 且 skill 为可分发
- **THEN** CLI SHALL 照常生成其 command 并拷贝其副本

### Requirement: and update 反向清理遵守分发范围

`and update` 的反向清理 SHALL 以**可分发** skill 清单为基准：目标项目存在而可分发清单不存在的 command / skill 副本 SHALL 被清理；仅本仓 skill SHALL NOT 出现在目标项目的期望面中（亦不生成、不残留）。

#### Scenario: 仅本仓 skill 不进入期望面

- **WHEN** 目标项目执行 `and update`，可分发清单含 `and-machine` 以外与不含 `and-machine`
- **THEN** `and-machine` SHALL NOT 出现在 `.opencode/` 期望面；若目标项目历史残留其副本，`and update` SHALL 视其为已退役项清理

## MODIFIED Requirements

### Requirement: opencode command 部署

CLI SHALL 以 AndOps 仓库 `skills/` 目录为 skill 集合的**单一权威清单**，为该目录下的每个**可分发** `and-*` skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），拷贝部署到**目标项目** `.opencode/commands/` 目录。仅本仓 skill（见「skill 分发范围」）SHALL NOT 生成 command。command 的 description SHALL 取自对应 skill 的 `SKILL.md` frontmatter；无 SKILL.md 的目录（如 `_shared/`）SHALL NOT 生成 command。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。部署到目标项目 `.opencode/commands/` 后由 opencode 项目级自动发现，SHALL NOT 写入全局 `~/.config/opencode/commands/`。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某可分发 skill（如 `and-tidy`）到目标项目
- **THEN** SHALL 生成 `and-tidy.md` 到目标项目 `.opencode/commands/`，内容含描述与"加载对应 skill 执行"指令

#### Scenario: command 已存在

- **WHEN** 目标项目 `.opencode/commands/` 已存在同名 command 且内容为旧版
- **THEN** `and init`/`and update` SHALL 覆盖为新版并报告

#### Scenario: 新增 skill 目录即自动生成 command

- **WHEN** 在 AndOps 仓库 `skills/` 新增可分发 `and-foo/`（含 SKILL.md）后执行 `and update`
- **THEN** CLI SHALL 生成 `and-foo.md` command，无需额外注册

#### Scenario: 无 SKILL.md 不生成 command

- **WHEN** `skills/_shared/` 目录无 SKILL.md
- **THEN** CLI SHALL NOT 为 `_shared/` 生成 command 文件

#### Scenario: 仅本仓 skill 不生成 command

- **WHEN** `skills/` 中存在仅本仓 skill 且执行 `and init` / `and update`
- **THEN** CLI SHALL NOT 为其生成 command 文件

### Requirement: and-* skills 拷贝部署

CLI SHALL 将 AndOps 仓库 `skills/` 下的全部**可分发** `and-*` skill 目录（含共享模块 `_shared/`，以 `skills/` 目录为单一权威清单）**拷贝副本**到目标项目 `.opencode/skills/` 目录，随项目 git 走。仅本仓 skill（见「skill 分发范围」）SHALL NOT 被拷贝。拷贝 SHALL 为副本而非符号链接。目标项目 `.opencode/skills/` 中已存在同名 skill 时，`and update` SHALL 覆盖为 AndOps 仓库最新版本；`and init` 已存在时 SHALL 报告并询问是否覆盖（无 `--yes` 时）。本 Requirement 替代旧「skills 数组配置校验」：部署 SHALL NOT 修改任何 opencode 全局配置。

#### Scenario: 首次拷贝 skills

- **WHEN** 目标项目无 `.opencode/skills/` 且执行 `and init`
- **THEN** CLI SHALL 创建 `.opencode/skills/` 并拷贝全部**可分发** and-* skill 目录与 `_shared/` 副本

#### Scenario: update 刷新副本

- **WHEN** AndOps 仓库某可分发 skill 内容更新后执行 `and update`
- **THEN** CLI SHALL 覆盖目标项目 `.opencode/skills/` 中对应 skill 目录为最新副本

#### Scenario: 不写全局配置

- **WHEN** `and init`/`and update` 部署 skills
- **THEN** CLI SHALL NOT 修改 `~/.config/opencode/opencode.json(c)` 的 `skills` 数组或任何全局配置

#### Scenario: 仅本仓 skill 不拷贝

- **WHEN** `skills/` 中存在仅本仓 skill 且执行 `and init` / `and update`
- **THEN** 目标项目 `.opencode/skills/` SHALL NOT 出现该 skill 目录
