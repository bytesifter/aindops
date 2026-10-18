# andops-cli Specification

## Purpose
AndOps 自举安装器 CLI 的行为契约：提供 `and init` 与 `and update` 命令，将团队规范入口（AGENTS.md 指针）、opencode 命令入口（and-* 触发 skill）与 skill 副本部署到目标项目 `.opencode/`（随 git 走），并幂等更新；当前仅支持 opencode 目标，预留多 agent 扩展。

## Requirements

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

CLI SHALL 以 AndOps 仓库 `skills/` 目录为 skill 集合的**单一权威清单**，为该目录下的每个**可分发** `and-*` skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），拷贝部署到**目标项目** `.opencode/commands/` 目录。仅本仓 skill（见「skill 分发范围」）SHALL NOT 生成 command。command 的 description SHALL 取自对应 skill 的 `SKILL.md` frontmatter；无 SKILL.md 的目录（如 `_shared/`）SHALL NOT 生成 command。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。部署到目标项目 `.opencode/commands/` 后由 opencode 项目级自动发现，SHALL NOT 写入全局 `~/.config/opencode/commands/`。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某可分发 skill（如 `and-env-tidy`）到目标项目
- **THEN** SHALL 生成 `and-env-tidy.md` 到目标项目 `.opencode/commands/`，内容含描述与"加载对应 skill 执行"指令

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

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，**仅对已安装项目**（见「已安装项目判定」）生效；未安装 SHALL 报错要求先 `and init`，SHALL NOT 在未安装目录生成部署面。命令 SHALL 将目标项目 `.opencode/` 与 AndOps 仓库当前状态**同步**：按「AGENTS.md 更新分类」创建/刷新/阻止 AGENTS.md 指针（经确认）、重新生成 command 文件、刷新 skills 副本，并**清理目标侧已退役项**——在 `and-*/` 与 `_shared/` 两个管理子树内**递归**比对：删除目标侧存在而源清单不存在的**文件与目录**（含 `_shared/` 内部被源删除的单文件），并清除清空后的空目录；生成物 `__pycache__`/`*.pyc` 不纳入拷贝与比对。清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）。update SHALL NOT 删除或修改管理子树（`and-*/`、`_shared/`）之外的目标文件（用户自建项、openspec-*/opsx-* 等其他生态产物一律保留），**声明面白名单与部署清单除外**：声明面缺失则 backfill、存在则仅校验不覆盖项目值（见「声明面键校验」），部署清单由 AndOps 拥有并更新（见「部署清单记录」）。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新与清理。已安装但未登记的项目 SHALL 在更新成功后自动登记（见「用户级安装登记表」）；`--no-register` 时 SHALL 不登记。`and update` SHALL NOT 执行 git commit/push；目标项目有未提交改动 SHALL 仅警告，不阻止。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板或 skill 内容发生变更后执行 `and update`，且 AGENTS.md 可刷新
- **THEN** CLI SHALL 按「AGENTS.md 更新分类」刷新目标项目 AGENTS.md（经确认）、覆盖 command 文件、覆盖 skills 副本，并报告变更项

#### Scenario: 在源仓库内执行 update

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and update` 且目标即当前目录
- **THEN** CLI SHALL 跳过 AGENTS.md 刷新，照常刷新源仓库 `.opencode/` 中的 command 与 skills 副本

#### Scenario: 清理已退役 skill

- **WHEN** 目标项目 `.opencode/commands/` 存在 `and-worktree-analyze.md`、`.opencode/skills/` 存在 `and-worktree-analyze/`，且该 skill 已从 AndOps 仓库移除，执行 `and update --yes`
- **THEN** CLI SHALL 删除该 command 文件与该 skill 目录，并报告清理项

#### Scenario: 清理 _shared 内已退役文件

- **WHEN** 目标项目 `.opencode/skills/_shared/` 存在源仓库已删除的文件（如 `references/deploy-contract.md`），执行 `and update --yes`
- **THEN** CLI SHALL 删除该文件并报告清理项，`_shared/` 子树内源侧仍存在的文件 SHALL 保留

#### Scenario: 不触碰命名空间外文件

- **WHEN** 目标项目 `.opencode/` 中存在用户自建 skill（如 `my-tool/`）与 openspec-*/opsx-* 产物，执行 `and update`
- **THEN** CLI SHALL NOT 删除或修改这些命名空间外文件

#### Scenario: 声明面存在时只校验

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and update`
- **THEN** CLI SHALL 仅校验其契约引用键，SHALL NOT 覆盖项目已填写的值

#### Scenario: 未安装项目拒绝 update

- **WHEN** 目标项目无 manifest、无 `and-*.md`、无 `and-*/`
- **THEN** `and update` SHALL 报错要求先 `and init`，且 SHALL NOT 写入任何部署面

#### Scenario: 已安装未登记自动登记

- **WHEN** 已安装项目不在登记表，执行 `and update` 成功且未用 `--no-register`
- **THEN** CLI SHALL 更新项目并新增登记项

#### Scenario: 用户修改 AGENTS 时部分更新

- **WHEN** AGENTS.md 为 blocked，但 command/skills 可更新
- **THEN** CLI SHALL 更新 command/skills、保留 AGENTS.md 并报告 `partial`；`--strict` 时 SHALL 退出 1

#### Scenario: 目标脏只警告

- **WHEN** 目标项目有未提交改动，执行 `and update`
- **THEN** CLI SHALL 警告但继续更新，SHALL NOT 执行 git commit 或 push

#### Scenario: 单项目 --strict

- **WHEN** 单项目 `and update --strict` 结果为 blocked 或 partial
- **THEN** CLI SHALL 退出 1；结果为 updated / unchanged 时 SHALL 退出 0

#### Scenario: update --no-register

- **WHEN** 已安装项目执行 `and update --no-register`
- **THEN** CLI SHALL 更新项目，但 SHALL NOT 新增登记项或刷新登记时间戳

### Requirement: 多 agent 扩展预留

CLI SHALL 将目标 agent 类型设计为可扩展参数：当前仅支持 `opencode`；未来新增 agent（如 Claude Code / Codex）SHALL 通过扩展目标适配器接入，不改变现有 opencode 行为。未指定目标时 SHALL 默认 opencode。

#### Scenario: 默认 opencode 目标

- **WHEN** 用户执行 `and init` 未指定 agent 类型
- **THEN** CLI SHALL 按 opencode 目标执行部署

#### Scenario: 未来 agent 扩展

- **WHEN** 新增 agent 目标（如 claude-code）接入 CLI
- **THEN** SHALL 通过独立适配器实现对应部署逻辑，现有 opencode 部署行为保持不变

### Requirement: 源仓库防护

`and init`/`and update` SHALL 在部署前检测目标目录是否与 AndOps 仓库根相同（`targetDir == repoRoot`）。相同时 SHALL **仅跳过 AGENTS.md 步骤**（AGENTS.md 规范入口拷贝的源仓库场景）并报告，SHALL NOT 整体报错停止，SHALL 继续执行 command/skills 部署。源仓库的 AGENTS.md 是权威路由表，SHALL NOT 被覆盖或改写。

#### Scenario: 在源仓库内执行 install

- **WHEN** 用户在 AndOps 源仓库根目录内执行旧命令 `and install`（已废弃，等价于 `and init`）且目标即当前目录
- **THEN** CLI SHALL 检测 targetDir 等于 repoRoot，跳过 AGENTS.md 生成，继续部署 command/skills 副本，并报告"源仓库跳过 AGENTS.md"，SHALL NOT 整体报错停止

#### Scenario: 在源仓库内执行 init

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and init` 且目标即当前目录
- **THEN** CLI SHALL 检测 targetDir 等于 repoRoot，跳过 AGENTS.md 生成，继续部署 command/skills 副本，并报告"源仓库跳过 AGENTS.md"

### Requirement: 写操作确认门禁

无 `--yes` 时，`and init`/`and update` 的写操作（AGENTS.md 生成、command/skills 拷贝覆盖）SHALL 在写前请求用户确认，未确认 SHALL 不执行该写操作。`and update --all` SHALL 以一次计划级确认覆盖本轮全部写操作；`and update --dry-run` SHALL 不请求确认。`--yes` 时 SHALL 跳过确认直接执行。源仓库 AGENTS.md 跳过步骤不产生写操作，SHALL 不要求确认。

#### Scenario: 无 --yes 要求确认

- **WHEN** 用户执行 `and init` 或单项目 `and update` 且未提供 `--yes`，存在待执行的写操作
- **THEN** CLI SHALL 在写前请求确认，未确认 SHALL 不执行

#### Scenario: --yes 跳过确认

- **WHEN** 用户执行 `and init` 或 `and update` 且提供 `--yes`
- **THEN** CLI SHALL 跳过确认直接执行全部写操作

#### Scenario: 批量一次确认覆盖全部

- **WHEN** 用户执行 `and update --all` 且未提供 `--yes`
- **THEN** CLI SHALL 以一次计划级确认覆盖本轮全部项目的写操作，SHALL NOT 逐项目重复询问

#### Scenario: 批量拒绝后零写入

- **WHEN** 用户在 `and update --all` 的确认中拒绝
- **THEN** CLI SHALL 不写任何项目与登记表

#### Scenario: dry-run 不确认

- **WHEN** 用户执行 `and update --dry-run` 或 `and update --all --dry-run`
- **THEN** CLI SHALL 不请求确认

### Requirement: repo 可信度校验

install/update 使用 `--repo`（或环境变量）指向的 AndOps 仓库根前，SHALL 确认该路径含 `cli/templates/AGENTS.md.template`；不含 SHALL 报错并停止，SHALL NOT 将该路径当作有效 AndOps 仓库处理。

#### Scenario: repo 路径含模板视为有效

- **WHEN** `--repo` 指向的路径含 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 视为有效 AndOps 仓库并继续部署

#### Scenario: repo 路径无效拒绝

- **WHEN** `--repo` 指向的路径不含 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 报错"不是有效的 AndOps 仓库"并停止

### Requirement: and- 命名空间保留约定

`and-` 前缀 SHALL 为 AndOps 保留命名空间。AndOps CLI 的部署与反向清理 SHALL 只作用于 `and-*` 前缀的 command 文件与 skill 目录；目标项目内自定义的 skill/command SHALL NOT 使用 `and-` 前缀（否则可能被 `and update` 清理误删）。`and update` 的反向清理 SHALL 以该命名空间为安全边界：命名空间外的任何目标文件一律不删不改。

#### Scenario: 命名空间外自定义项不受影响

- **WHEN** 目标项目 `.opencode/skills/` 含自定义 skill 目录（如 `my-tool/`，不在 AndOps skill 清单）且执行 `and update`
- **THEN** CLI SHALL NOT 删除或修改 `my-tool/` 及其他非 `and-*` 前缀的文件

#### Scenario: 自定义命名禁止使用 and- 前缀

- **WHEN** 团队在目标项目内新增自定义 skill/command 并命名
- **THEN** SHALL NOT 使用 `and-` 前缀（`and-` 为 AndOps 保留区），改用其他前缀

### Requirement: CLI skill 注册清单与现行 skill 集合一致

CLI 的 skill 集合以 AndOps 仓库 `skills/` 目录为**单一权威**（该目录下**含 `SKILL.md`** 的 `and-*` 子目录集合即注册清单；`cli/src/registry.ts` 不再维护独立清单）。**仅有目录、缺 `SKILL.md` 的 `and-*` 目录 SHALL NOT 视为 skill**（如改名 / 退役后仅余被忽略产物的空壳目录），SHALL NOT 进入注册清单。CLI SHALL 按该目录集合派生 command 与 skills 副本：`and init`/`and update` SHALL 只按该目录生成 opencode command 文件，SHALL NOT 依赖任何独立维护的 skill 清单。新增 skill SHALL 只需在 `skills/` 下建立含 `SKILL.md` 的 `and-*` 目录；退役 skill 从 `skills/` 移除后，`and update` 的反向清理 SHALL 移除目标项目对应的 command 文件与 skill 副本（见「and update 幂等更新」）。已退役 skill（`and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`）SHALL NOT 出现在该集合中。

#### Scenario: registry 生成现行 skill 命令

- **WHEN** 执行 `and update` 且 AndOps 仓库 `skills/` 含 `and-env-tidy`
- **THEN** 目标项目 `.opencode/commands/` SHALL 生成 `and-env-tidy.md` 命令文件

#### Scenario: registry 不生成已退役 skill 命令

- **WHEN** 执行 `and update` 且 `skills/` 不含已退役 skill `and-worktree-governance` / `and-worktree-analyze` / `and-worktree-cleanup` / `and-worktree-solidify`
- **THEN** 目标项目 `.opencode/commands/` SHALL NOT 生成对应的 `and-worktree-*.md` 命令文件

#### Scenario: and- 目录缺 SKILL.md 不视为 skill

- **WHEN** AndOps 仓库 `skills/` 下存在名为 `and-foo/` 的目录但不含 `SKILL.md`（如改名后仅余 `__pycache__` 的空壳）
- **THEN** CLI SHALL NOT 将该目录视为 skill：SHALL NOT 生成 `and-foo.md` command、SHALL NOT 拷贝 `.opencode/skills/and-foo/` 副本、SHALL NOT 将其写入部署清单

#### Scenario: 缺 SKILL.md 的 and- 目录由 update 反向清理

- **WHEN** 目标项目 `.opencode/skills/and-foo/` 与 `.opencode/commands/and-foo.md` 存在，而 AndOps 仓库 `skills/and-foo/` 不含 `SKILL.md`
- **THEN** `and update` 的反向清理 SHALL 移除目标项目的 `and-foo.md` 与 `and-foo/` 副本（含其中被忽略文件）并回收遗留空目录

### Requirement: 项目声明面 scaffold（init）

`and init` SHALL 在目标项目生成项目声明面 `.opencode/andops.yaml`（读取 `cli/templates/andops.yaml.template`），含 `env`（环境层适用性，可选）与 `skills.and-env-tidy.idle_days` 默认值——作为项目**可迭代默认值与环境层适用性**的声明。**当前机器指针 SHALL NOT 出现在本文件**：其唯一归属为机器声明面 `.opencode/machines/active`。目标项目已存在该文件时 SHALL NOT 覆盖（其内容归项目所有），仅报告。模板缺失时 SHALL 跳过该步骤并报告，[禁止] 臆断生成。

#### Scenario: 全新项目 init 生成声明面

- **WHEN** 目标项目无 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL 从模板生成 `.opencode/andops.yaml`（含 `skills.and-env-tidy.idle_days`，**不含 `active`**）并报告完成

#### Scenario: 已存在声明面不覆盖

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL NOT 覆盖其内容，仅报告其存在

#### Scenario: 模板缺失跳过

- **WHEN** `cli/templates/andops.yaml.template` 缺失
- **THEN** CLI SHALL 跳过声明面生成并报告，其余部署步骤照常执行

#### Scenario: 机器指针不出现在声明面

- **WHEN** 检查 `and init` 生成的 `.opencode/andops.yaml`
- **THEN** 其中 SHALL NOT 含 `active` 键；当前机器指针唯一位于 `.opencode/machines/active`

### Requirement: and update backfill 缺失声明面

存量项目只能经 `and update` 升级。`and update` SHALL 检测声明面清单中每个面是否存在，**不存在的 SHALL backfill 创建**（占位），使存量项目获得新增声明面。backfill 为写操作，SHALL 遵守写操作确认门禁。

#### Scenario: 存量项目缺声明面

- **WHEN** 目标项目无 `.opencode/andops.yaml` 且执行 `and update`
- **THEN** CLI SHALL 创建占位 `.opencode/andops.yaml` 并报告（无 `--yes` 时先请求确认）

### Requirement: 声明面键校验

`and update` SHALL 校验已存在声明面中契约引用的键（如 `skills.and-env-tidy.idle_days`）是否存在；缺失的 SHALL 以默认值补齐该键并报告为「空头键」修复。[禁止] 覆盖项目已填写（存在）的任何值。

#### Scenario: 键缺失补齐并报告

- **WHEN** `.opencode/andops.yaml` 存在但不含 `skills.and-env-tidy.idle_days`
- **THEN** CLI SHALL 以默认值补齐该键并报告，SHALL NOT 改动其它键

#### Scenario: 项目改过的值保留

- **WHEN** `.opencode/andops.yaml` 的 `skills.and-env-tidy.idle_days` 已被项目改为非默认值
- **THEN** CLI SHALL NOT 覆盖该值

### Requirement: 部署清单记录

`and init`/`and update` SHALL 写/更新 `.opencode/.andops-manifest.json`，记录部署面清单（如 agentsMd / commands / skills / declarations）、`agentsMdSha256`（AGENTS 指针归属哈希；无受管指针时为 null）、CLI 版本与清单结构版本，作为 update 判定期望面与执行版本迁移的依据。清单缺失时 SHALL 视为旧版安装，按当前清单重建并 backfill 缺失面。

#### Scenario: update 写部署清单

- **WHEN** 执行 `and init` 或 `and update`
- **THEN** CLI SHALL 写 `.opencode/.andops-manifest.json`，含部署面清单、`agentsMdSha256`、CLI 版本与清单结构版本

#### Scenario: 旧版安装无清单

- **WHEN** 目标项目无 `.opencode/.andops-manifest.json`（旧版安装）
- **THEN** CLI SHALL 视为旧版，重建清单并 backfill 缺失声明面

#### Scenario: 清单记录 AGENTS 哈希

- **WHEN** `and init` 或可刷新的 `and update` 写入 AGENTS.md
- **THEN** manifest 的 `agentsMdSha256` SHALL 等于新写入内容的规范化 SHA-256

#### Scenario: blocked 时保留清单哈希

- **WHEN** AGENTS.md 为 blocked 且本次未用 `--force-agents`
- **THEN** manifest SHALL 保留原 `agentsMdSha256`，SHALL NOT 记录当前用户内容哈希

#### Scenario: 源仓库清单哈希为 null

- **WHEN** 目标即 AndOps 源仓库，AGENTS.md 被跳过
- **THEN** manifest 的 `agentsMdSha256` SHALL 为 null

### Requirement: 部署面准入

AndOps SHALL 对每个部署面/声明面同时定义 **init（新建）** 与 **update（backfill + 校验）** 两条通道，并登记于部署清单。引入新部署面而未提供 update backfill/校验者，SHALL 视为未完成——否则存量项目不可达。

#### Scenario: 新增部署面须双通道

- **WHEN** 引入一个新的部署面（如新的项目声明文件）
- **THEN** SHALL 同时提供其 init 生成与 update backfill/校验，并登记部署清单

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

- **WHEN** 目标项目执行 `and update`，可分发清单含 `and-machine-manage` 以外与不含 `and-machine-manage`
- **THEN** `and-machine-manage` SHALL NOT 出现在 `.opencode/` 期望面；若目标项目历史残留其副本，`and update` SHALL 视其为已退役项清理

### Requirement: 用户级安装登记表

CLI SHALL 维护用户级安装登记表 `<ANDOPS_HOME 或 ~/.andops>/installs.json`，记录已登记项目的绝对路径、源仓库根、登记时间、最近更新时间与 CLI 版本；文件 SHALL 以原子写 + 写锁更新，权限尽力设为 0600，SHALL NOT 写入项目 git。文件缺失 SHALL 视为空登记；解析失败或结构版本不支持 SHALL 报错并停止，SHALL NOT 静默重建。

#### Scenario: init 成功后登记

- **WHEN** `and init` 成功部署一个新项目且未使用 `--no-register`
- **THEN** 登记表 SHALL 新增一项，含 `path`、`repoRoot`、`registeredAt`、`lastUpdatedAt` 与 `cliVersion`，且 SHALL NOT 复制项目 manifest 的部署面

#### Scenario: ANDOPS_HOME 覆盖位置

- **WHEN** 设置 `ANDOPS_HOME=<dir>` 后执行 `and init`/`and update`/`and list`
- **THEN** CLI SHALL 读写 `<dir>/installs.json`，SHALL NOT 读写 `~/.andops/installs.json`

#### Scenario: 登记表损坏不静默重建

- **WHEN** `installs.json` 不是合法 JSON、结构非法或 `version` 不受支持
- **THEN** `and list` 与未带 `--no-register` 的 `and init`/`and update` SHALL 报错并停止，SHALL NOT 覆盖原文件

#### Scenario: 并发登记不丢项

- **WHEN** 两个 CLI 进程并发登记不同项目
- **THEN** 两个登记项 SHALL 均存在，文件 SHALL NOT 被截断或只保留最后一次写入

#### Scenario: 登记表不进入项目 git

- **WHEN** `and init`/`and update` 完成
- **THEN** 登记表 SHALL 只位于用户目录，目标项目 `.opencode/` SHALL NOT 出现登记表副本

#### Scenario: init 登记失败不回滚部署

- **WHEN** `and init` 部署完成但登记表写入失败
- **THEN** CLI SHALL 报告错误并以非零退出，已完成的部署文件 SHALL 保留

### Requirement: 已安装项目判定

项目 SHALL 在以下任一存在时视为“已安装”：`.opencode/.andops-manifest.json`、`.opencode/commands/and-*.md`、`.opencode/skills/and-*/`。`and update` SHALL 只维护已安装项目；未安装 SHALL 报错并要求先 `and init`，SHALL NOT 在未安装目录生成 AGENTS.md、command 或 skills。`and init` 遇到已安装项目 SHALL 提示建议改用 `and update`，但 SHALL NOT 仅因“已安装”拒绝执行；已有 AGENTS.md 仍按原规则中断。

#### Scenario: manifest 判定为已安装

- **WHEN** 目标项目只有 `.opencode/.andops-manifest.json`，没有 command 或 skill 副本
- **THEN** `and update` SHALL 将其视为已安装并继续

#### Scenario: 旧版 command 判定为已安装

- **WHEN** 目标项目有 `.opencode/commands/and-*.md` 但无 manifest
- **THEN** `and update` SHALL 将其视为已安装并继续

#### Scenario: 旧版 skill 判定为已安装

- **WHEN** 目标项目有 `.opencode/skills/and-*/` 但无 manifest 与 command
- **THEN** `and update` SHALL 将其视为已安装并继续

#### Scenario: 非安装目录拒绝 update

- **WHEN** 目标项目只有 `AGENTS.md` 或空 `.opencode/`，无 manifest、`and-*.md` 与 `and-*/`
- **THEN** `and update` SHALL 报错要求先 `and init`，且 SHALL NOT 写入 AGENTS.md、command、skills 或 manifest

#### Scenario: init 对已安装项目给出提示

- **WHEN** 目标已安装但无 `AGENTS.md`，用户执行 `and init`
- **THEN** CLI SHALL 提示建议改用 `and update`，并按首次安装流程继续，成功后登记（`--no-register` 时除外）

#### Scenario: init 遇已有 AGENTS.md 仍中断

- **WHEN** 目标已安装且已有 `AGENTS.md`，用户执行 `and init`
- **THEN** CLI SHALL 中断 AGENTS.md 步骤并报错，SHALL NOT 登记该次 init

### Requirement: and update 自动登记

`and update` 对已安装但未登记的项目 SHALL 在更新成功后自动登记；对已登记项目 SHALL 保留 `registeredAt`，刷新 `lastUpdatedAt` 与 `cliVersion`。`--no-register` 时 SHALL NOT 新增登记或更新时间戳。登记写入失败 SHALL 报告并以非零退出，但 SHALL NOT 回滚已完成的项目更新。

#### Scenario: 已安装未登记自动登记

- **WHEN** 已安装项目不在登记表，执行 `and update` 成功
- **THEN** CLI SHALL 新增登记项并写入本次更新时间与 CLI 版本

#### Scenario: 已登记项目保留首次登记时间

- **WHEN** 已登记项目执行 `and update` 成功
- **THEN** `registeredAt` SHALL 保持不变，`lastUpdatedAt` 与 `cliVersion` SHALL 刷新

#### Scenario: --no-register 不写登记表

- **WHEN** 已安装未登记项目执行 `and update --no-register`
- **THEN** 项目 SHALL 被更新，但登记表 SHALL NOT 新增该项，已有项 SHALL NOT 更新时间戳

#### Scenario: 登记失败不回滚项目更新

- **WHEN** 项目更新完成但登记表写入失败
- **THEN** CLI SHALL 报告错误并以非零退出，已完成的项目文件 SHALL 保留

#### Scenario: 失败或未确认不登记

- **WHEN** `and update` 在 apply 前失败，或用户拒绝确认导致零写入
- **THEN** CLI SHALL NOT 新增登记项或刷新 `lastUpdatedAt`

### Requirement: --no-register 语义

`--no-register` SHALL 使本次 `init`/`update` 不写登记表（不新增、不更新时间戳、不回写 `repoRoot`）；仍 SHALL 可读登记表解析源。单项目场景下登记表读取失败 SHALL 按未登记继续，此时源 SHALL 由 `--repo` 或 `ANDOPS_REPO` 提供。`--all --no-register` SHALL 仍读取登记表枚举，读取失败 SHALL 报错。

#### Scenario: 单项目读取源但不写

- **WHEN** 已登记项目执行 `and update --no-register`
- **THEN** CLI SHALL 可读取登记项的 `repoRoot` 作为源，SHALL NOT 更新登记表

#### Scenario: 登记表损坏时按未登记继续

- **WHEN** 登记表损坏，用户以 `--no-register --repo <path>` 对已安装项目执行 `and update`
- **THEN** CLI SHALL 按未登记处理并继续更新，SHALL NOT 写登记表

#### Scenario: 登记表损坏且无源时报错

- **WHEN** 登记表损坏，用户以 `--no-register` 执行 `and update` 且未提供 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 写入项目

#### Scenario: init 支持 --no-register

- **WHEN** 用户执行 `and init --no-register`
- **THEN** CLI SHALL 完成部署但 SHALL NOT 新增登记项

#### Scenario: --all 仍读取登记表

- **WHEN** 用户执行 `and update --all --no-register`
- **THEN** CLI SHALL 读取登记表枚举项目并执行更新，SHALL NOT 写登记表

#### Scenario: --all 遇登记表损坏报错

- **WHEN** 用户执行 `and update --all --no-register` 且登记表损坏
- **THEN** CLI SHALL 报错退出，SHALL NOT 把损坏登记表当作空清单

### Requirement: 源解析优先级

`and update` 的源仓库根 SHALL 按 `--repo` > `ANDOPS_REPO` > 登记项 `repoRoot` 解析；均无 SHALL 报错。`and init` SHALL 只接受 `--repo`/`ANDOPS_REPO`，SHALL NOT 用登记项回退。`--all --repo` SHALL 作为本轮一次性覆盖，SHALL NOT 回写登记项。单项目显式 `--repo` 成功更新后 SHALL 将该登记项 `repoRoot` 重钉；`ANDOPS_REPO` 覆盖 SHALL NOT 回写。`--no-register` 与 `--dry-run` 下 SHALL NOT 重钉。

#### Scenario: --repo 优先

- **WHEN** 同时设置 `ANDOPS_REPO`、登记项 `repoRoot` 并传 `--repo`
- **THEN** CLI SHALL 使用 `--repo` 指向的仓库

#### Scenario: 环境变量优先于登记项

- **WHEN** 设置 `ANDOPS_REPO` 且登记项有 `repoRoot`，未传 `--repo`
- **THEN** CLI SHALL 使用 `ANDOPS_REPO` 指向的仓库

#### Scenario: 回退登记项

- **WHEN** 未传 `--repo`、未设 `ANDOPS_REPO`，项目已登记
- **THEN** CLI SHALL 使用登记项的 `repoRoot`

#### Scenario: 无源报错

- **WHEN** 未传 `--repo`、未设 `ANDOPS_REPO`，项目也未登记
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 使用硬编码路径

#### Scenario: init 不回退登记项

- **WHEN** 项目已登记，但用户执行 `and init` 未传 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供源仓库，SHALL NOT 使用登记项 `repoRoot` 作为 init 源

#### Scenario: --all --repo 不回写

- **WHEN** 执行 `and update --all --repo <new>`
- **THEN** 本轮 SHALL 使用 `<new>`，但登记项 `repoRoot` SHALL 保持不变

#### Scenario: 单项目 --repo 重钉

- **WHEN** 已登记项目执行 `and update --repo <new>` 成功
- **THEN** 该登记项 `repoRoot` SHALL 更新为 `<new>`

#### Scenario: 环境变量不重钉

- **WHEN** 已登记项目在 `ANDOPS_REPO` 覆盖下执行 `and update` 成功
- **THEN** 登记项 `repoRoot` SHALL 保持不变

#### Scenario: --no-register 与 --dry-run 不重钉

- **WHEN** 单项目执行 `and update --repo <new> --no-register` 或 `--dry-run`
- **THEN** 登记项 `repoRoot` SHALL 保持不变

### Requirement: and update --all 批量遍历

`and update --all` SHALL 只遍历安装登记表，SHALL NOT 扫描目录或纳入未登记项目；对每个登记项解析源、判定安装状态并生成计划。`--all` SHALL 默认包含登记表中的 worktree，`--skip-worktrees` SHALL 跳过 linked worktree。无登记项 SHALL 报告空清单并退出 0。`and update all` SHALL 报错并提示改用 `--all`。

#### Scenario: 只遍历登记项

- **WHEN** 某项目已安装但未登记，另一个项目已登记
- **THEN** `and update --all` SHALL 只遍历已登记项目，SHALL NOT 更新未登记项目

#### Scenario: 登记路径缺失

- **WHEN** 登记项路径不存在
- **THEN** CLI SHALL 将其标记为 `missing`，SHALL NOT 写入，并继续处理其余项

#### Scenario: 登记路径未安装

- **WHEN** 登记项路径存在但未安装 AndOps
- **THEN** CLI SHALL 将其标记为 `not-installed`，SHALL NOT 写入，并继续处理其余项

#### Scenario: worktree 默认包含

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all`
- **THEN** CLI SHALL 默认更新该 worktree

#### Scenario: --skip-worktrees 跳过

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all --skip-worktrees`
- **THEN** CLI SHALL 将其标记为 `skipped`，SHALL NOT 写入该 worktree

#### Scenario: 空登记表

- **WHEN** 登记表不存在或 `installs` 为空，执行 `and update --all`
- **THEN** CLI SHALL 报告空清单并退出 0，SHALL NOT 扫描当前目录

#### Scenario: and update all 不是正式写法

- **WHEN** 用户执行 `and update all`
- **THEN** CLI SHALL 报错并提示改用 `and update --all`，SHALL NOT 把 `all` 静默忽略或当作项目路径

### Requirement: 批量计划与一次性确认

`and update --all` SHALL 在写入前完成全部登记项的计划，并以一次确认覆盖本轮全部写操作；未确认 SHALL 不写任何项目或登记表。`--yes` SHALL 跳过确认；`--dry-run` SHALL 不请求确认。计划 SHALL 报告每项的路径、源、状态与将执行的部署面。

#### Scenario: 先计划全部再一次确认

- **WHEN** 登记表含多个可更新项目，执行 `and update --all` 且未传 `--yes`
- **THEN** CLI SHALL 先输出全部计划，再请求一次确认，确认后逐个 apply

#### Scenario: 拒绝确认零写入

- **WHEN** 用户在批量确认中拒绝
- **THEN** CLI SHALL 不写任何项目与登记表，并报告已取消

#### Scenario: --yes 跳过确认

- **WHEN** 执行 `and update --all --yes`
- **THEN** CLI SHALL 不请求确认，直接 apply 计划中的可写项

#### Scenario: --dry-run 不请求确认

- **WHEN** 执行 `and update --all --dry-run`
- **THEN** CLI SHALL 只输出计划，SHALL NOT 请求确认或写入

#### Scenario: 非就绪项不阻塞就绪项计划

- **WHEN** 登记表中同时存在可更新项与 missing / not-installed 项
- **THEN** 计划 SHALL 包含全部项，确认后 SHALL 只 apply 可写项

### Requirement: 批量状态、失败隔离与退出码

`and update --all` SHALL 逐个 apply 并隔离单项目失败：某项失败 SHALL 记录并继续其余项，最终汇总 updated / unchanged / partial / blocked / missing / not-installed / skipped / failed。任何 apply 失败或登记表写入失败 SHALL 退出 1，登记表写入失败 SHALL 停止后续 apply；`--strict` SHALL 在存在 blocked / partial / missing / not-installed / failed 时退出 1；空清单或仅 skipped SHALL 退出 0。

#### Scenario: 单项目失败隔离

- **WHEN** 批量中某个目标不可写导致 apply 失败
- **THEN** CLI SHALL 记录该项 `failed`，继续更新其余项，最终退出 1

#### Scenario: 非就绪项默认不失败

- **WHEN** 批量中存在 missing 或 not-installed 项，其余项成功
- **THEN** CLI SHALL 报告这些项并以 0 退出；使用 `--strict` 时 SHALL 退出 1

#### Scenario: AGENTS 阻止形成 partial

- **WHEN** 某项目 AGENTS.md 因用户修改被 blocked，但 command/skills 更新成功
- **THEN** CLI SHALL 标记 `partial` 并继续；使用 `--strict` 时 SHALL 退出 1

#### Scenario: 全部成功

- **WHEN** 批量中全部项目 apply 成功
- **THEN** CLI SHALL 汇总计数并以 0 退出

#### Scenario: 登记表写入失败停止后续

- **WHEN** 某项目更新后登记表写入失败
- **THEN** CLI SHALL 报告错误、停止后续 apply 并退出 1，已完成的更新 SHALL 保留

#### Scenario: 用户取消不视为失败

- **WHEN** 用户在批量确认中拒绝
- **THEN** CLI SHALL 以 0 退出并报告未更新任何项目

#### Scenario: 仅跳过 worktree

- **WHEN** 批量中只有被 `--skip-worktrees` 跳过的项
- **THEN** CLI SHALL 以 0 退出，`--strict` 亦不因该主动跳过而失败

### Requirement: 批量更新 JSON 输出

`and update --json`、`and list --json` 与 `and forget --json` SHALL 在 stdout 输出单一可解析 JSON 文档，进度与提示 SHALL 写 stderr；`and update --json` 在非 `--dry-run` 时 SHALL 要求 `--yes`，否则报错。JSON SHALL 含命令、是否为 dry-run、每项路径/源/状态/动作/警告/错误与汇总计数；致命错误 SHALL 也以 JSON 输出。

#### Scenario: JSON 不与进度混流

- **WHEN** 执行 `and update --all --json --yes`
- **THEN** stdout SHALL 只包含一个可解析 JSON 文档，人类可读进度 SHALL 写 stderr

#### Scenario: JSON 写命令缺少 --yes

- **WHEN** 执行 `and update --json` 且未传 `--yes`、未传 `--dry-run`
- **THEN** CLI SHALL 报错退出 1，SHALL NOT 进入交互确认

#### Scenario: 单项错误进入 JSON

- **WHEN** 批量中某项 apply 失败
- **THEN** 该错误 SHALL 出现在 JSON 的对应项目项与汇总中

#### Scenario: 致命错误 JSON

- **WHEN** 执行 `and update --all --json` 时登记表损坏
- **THEN** CLI SHALL 在 stdout 输出含错误信息的 JSON 并以 1 退出

#### Scenario: list JSON

- **WHEN** 执行 `and list --json`
- **THEN** stdout SHALL 输出含登记表位置与登记项数组的 JSON

#### Scenario: forget JSON

- **WHEN** 执行 `and forget <path> --json`
- **THEN** stdout SHALL 输出含 `command`、`removed` 与 `notFound` 的 JSON

### Requirement: and list

`and list` SHALL 只读读取登记表，逐项报告 `path`、`repoRoot`、`registeredAt`、`lastUpdatedAt`、`cliVersion` 与安装状态（ok / missing / not-installed），并校验源仓库有效性。SHALL NOT 写登记表或项目文件；登记表损坏 SHALL 报错退出 1；空登记 SHALL 退出 0。

#### Scenario: 列出登记项

- **WHEN** 登记表含多个项目，执行 `and list`
- **THEN** CLI SHALL 按路径排序逐项报告登记信息与安装状态

#### Scenario: 缺失与未安装状态

- **WHEN** 登记项路径不存在，或路径存在但未安装 AndOps
- **THEN** CLI SHALL 分别报告 `missing` / `not-installed`，并继续列出其余项

#### Scenario: 源仓库无效警告

- **WHEN** 登记项 `repoRoot` 不存在或缺 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 报告源仓库警告，但 SHALL NOT 修改登记表

#### Scenario: 空登记表

- **WHEN** 登记表不存在或为空，执行 `and list`
- **THEN** CLI SHALL 报告空清单并以 0 退出

#### Scenario: list 零写入

- **WHEN** 执行 `and list`
- **THEN** CLI SHALL NOT 写登记表、目标项目或创建登记目录

#### Scenario: list 遇损坏登记表

- **WHEN** 登记表损坏，执行 `and list`
- **THEN** CLI SHALL 报错并以 1 退出

### Requirement: and forget

`and forget <path>...` SHALL 从登记表移除指定项目，按规范化绝对路径精确匹配；SHALL NOT 删除项目文件、修改 manifest 或设置排除态。未匹配路径 SHALL 报告 no-op；`forget` 后再次 `and update` SHALL 自动重新登记，除非使用 `--no-register`。

#### Scenario: 移除一个或多个登记项

- **WHEN** 用户执行 `and forget <path1> <path2>`
- **THEN** CLI SHALL 移除匹配的登记项并报告移除数量

#### Scenario: 不删除项目文件

- **WHEN** 执行 `and forget <path>`
- **THEN** 目标项目目录、`.opencode/` 与 manifest SHALL 保持不变

#### Scenario: 未匹配路径 no-op

- **WHEN** 用户 forget 一个未登记的路径
- **THEN** CLI SHALL 报告未登记并以 0 退出

#### Scenario: forget 后自动重新登记

- **WHEN** 项目被 forget 后再次执行 `and update`（未用 `--no-register`）
- **THEN** CLI SHALL 更新项目并重新登记

#### Scenario: forget 不是排除态

- **WHEN** 项目被 forget 后执行 `and update --no-register`
- **THEN** CLI SHALL 更新项目但不重新登记，登记表 SHALL 保持无该项

#### Scenario: forget 遇损坏登记表

- **WHEN** 登记表损坏，执行 `and forget`
- **THEN** CLI SHALL 报错并以 1 退出，SHALL NOT 覆盖原文件

### Requirement: and update --dry-run

`and update --dry-run` SHALL 生成与真实执行一致的计划，并 SHALL NOT 写目标项目、登记表、AGENTS.md、manifest、声明面或执行 prune；SHALL NOT 创建登记目录。计划 SHALL 标注 `dry-run`，真实执行 SHALL 与计划一致。

#### Scenario: dry-run 展示将登记

- **WHEN** 已安装未登记项目执行 `and update --dry-run`
- **THEN** 计划 SHALL 报告“将登记”，登记表 SHALL 保持不变

#### Scenario: dry-run 零项目写入

- **WHEN** 执行 `and update --dry-run`
- **THEN** CLI SHALL NOT 写 AGENTS.md、command、skills、声明面、manifest 或执行 prune

#### Scenario: dry-run 零登记写入

- **WHEN** 执行 `and update --all --dry-run`
- **THEN** CLI SHALL NOT 写登记表，SHALL NOT 创建 `ANDOPS_HOME` 目录

#### Scenario: dry-run 不确认

- **WHEN** 执行 `and update --dry-run` 或 `and update --all --dry-run`
- **THEN** CLI SHALL NOT 请求确认

#### Scenario: dry-run 与真实执行一致

- **WHEN** 对同一状态先执行 `--dry-run` 再执行真实更新
- **THEN** 真实执行的动作集合 SHALL 与计划一致（允许 apply 时因并发外部改动产生的差异并报告）

### Requirement: AGENTS.md 所有权标记与哈希

AGENTS.md 指针模板 SHALL 含 `<!-- andops:pointer -->` 标记；项目 manifest SHALL 记录 `agentsMdSha256`（规范化 UTF-8 / LF 内容的 SHA-256）。哈希 SHALL 仅在 AndOps 成功写入或内容等价时更新；blocked 或未确认写入 SHALL 保留原哈希。源仓库跳过 AGENTS 时 SHALL 记录 null。

#### Scenario: init 写入标记与哈希

- **WHEN** `and init` 生成 AGENTS.md
- **THEN** 文件 SHALL 含 `<!-- andops:pointer -->`，manifest SHALL 记录与规范化内容一致的 `agentsMdSha256`

#### Scenario: 内容等价时补哈希

- **WHEN** 现有 AGENTS.md 规范化后与模板渲染结果完全一致，但 manifest 无哈希
- **THEN** `and update` SHALL 不重写文件，仅补写 `agentsMdSha256`

#### Scenario: blocked 保留旧哈希

- **WHEN** AGENTS.md 被用户修改导致 blocked
- **THEN** manifest SHALL 保留原 `agentsMdSha256`，SHALL NOT 用当前文件内容覆盖哈希

#### Scenario: 源仓库哈希为 null

- **WHEN** 目标即 AndOps 源仓库，update 跳过 AGENTS.md
- **THEN** manifest 的 `agentsMdSha256` SHALL 为 null

#### Scenario: 仅换行符差异不阻止

- **WHEN** AGENTS.md 仅 CRLF/LF 差异或末尾换行差异，规范化后与上次写入一致
- **THEN** `and update` SHALL 视为内容等价，SHALL NOT 判为 blocked

#### Scenario: 强制覆盖写入新哈希

- **WHEN** 执行 `and update --force-agents` 覆盖 blocked 的 AGENTS.md
- **THEN** manifest SHALL 写入新渲染内容的 `agentsMdSha256`

### Requirement: AGENTS.md 更新分类

`and update` SHALL 将 AGENTS.md 分类为 create（不存在）、refresh（标记+哈希匹配 / 标记无哈希 / 仅标题或指针差异的 legacy 指针 / 内容等价）、blocked（标记+哈希不匹配或含自定义内容）。blocked SHALL NOT 覆盖，`--force-agents` SHALL 放行并覆盖；`and init` 遇已有 AGENTS.md SHALL 仍中断。

#### Scenario: 不存在时创建

- **WHEN** 项目无 AGENTS.md，执行 `and update`
- **THEN** CLI SHALL 生成模板渲染的指针并写入哈希

#### Scenario: 标记与哈希匹配时刷新

- **WHEN** AGENTS.md 含标记，且当前哈希等于 manifest 记录的哈希
- **THEN** CLI SHALL 按最新模板刷新 AGENTS.md

#### Scenario: 标记但哈希不匹配时阻止

- **WHEN** AGENTS.md 含标记，但当前哈希不等于 manifest 记录的哈希
- **THEN** CLI SHALL 判为 blocked，SHALL NOT 覆盖，并提示 `--force-agents`

#### Scenario: 标记但无哈希时刷新

- **WHEN** AGENTS.md 含标记，但 manifest 无 `agentsMdSha256`（旧版安装）
- **THEN** CLI SHALL 按最新模板刷新并写入哈希

#### Scenario: legacy 指针可刷新

- **WHEN** AGENTS.md 无标记，但去掉标题与 `AGENTS.md` 指针行后仅剩旧模板的两句正文
- **THEN** CLI SHALL 视为 legacy 指针并刷新为新模板

#### Scenario: 自定义内容阻止

- **WHEN** AGENTS.md 无标记且含旧模板正文之外的自定义内容
- **THEN** CLI SHALL 判为 blocked，SHALL NOT 覆盖

#### Scenario: 强制覆盖 blocked

- **WHEN** AGENTS.md 为 blocked，执行 `and update --force-agents`
- **THEN** CLI SHALL 覆盖为新模板并写入新哈希

#### Scenario: init 仍严格中断

- **WHEN** 目标已有 AGENTS.md，执行 `and init`（即使传 `--force-agents`）
- **THEN** CLI SHALL 中断并报错，SHALL NOT 覆盖

#### Scenario: AGENTS 阻止不阻塞其他面

- **WHEN** AGENTS.md 为 blocked，但 command/skills 可更新
- **THEN** CLI SHALL 更新其他面并报告 `partial`，SHALL NOT 因 AGENTS 阻止整体退出

### Requirement: 源仓库脏状态防护

`and update`（单项目与 `--all`）SHALL 在 apply 前检测源仓库 `skills/` 的未提交改动；存在时 SHALL 默认阻止该源的项目 apply 并报告 blocked。`--allow-dirty-source` SHALL 放行。git 不可用或源不是 git 工作树时 SHALL 警告并继续。目标即源仓库时 SHALL NOT 阻止。`and init` SHALL 仅警告，不阻止。

#### Scenario: 脏源阻止 update

- **WHEN** 源仓库 `skills/` 有未提交改动，执行 `and update` 且未传 `--allow-dirty-source`
- **THEN** CLI SHALL 将该项目标记为 blocked，SHALL NOT 写目标项目或登记表

#### Scenario: --allow-dirty-source 放行

- **WHEN** 源仓库 `skills/` 有未提交改动，执行 `and update --allow-dirty-source`
- **THEN** CLI SHALL 正常计划并 apply

#### Scenario: 多源中只阻止脏源

- **WHEN** 批量中两个项目使用不同源，只有一个源的 `skills/` 脏
- **THEN** CLI SHALL 阻止脏源项目，继续更新干净源项目

#### Scenario: git 不可用时警告并继续

- **WHEN** 源仓库不是 git 工作树或 git 命令不可用
- **THEN** CLI SHALL 警告无法检测脏状态并继续 apply

#### Scenario: 源仓库目标豁免

- **WHEN** 目标即源仓库自身，且 `skills/` 有未提交改动
- **THEN** CLI SHALL NOT 阻止，SHALL 正常刷新源仓库 `.opencode/` 副本

#### Scenario: init 脏源仅警告

- **WHEN** 源仓库 `skills/` 有未提交改动，执行 `and init`
- **THEN** CLI SHALL 警告但继续部署

#### Scenario: 目标脏只警告

- **WHEN** 目标项目有未提交改动
- **THEN** CLI SHALL 警告但继续更新，SHALL NOT 执行 git commit 或 push

### Requirement: 命令面参数校验

CLI SHALL 拒绝未定义参数与不适用组合：`and update all` SHALL 报错提示 `--all`；`--all` / `--skip-worktrees` / `--force-agents` / `--strict` / `--dry-run` / `--allow-dirty-source` SHALL 仅用于 `and update`；`--json` SHALL 用于 `and update` / `and list` / `and forget`；`--no-register` SHALL 仅用于 `init` / `update`；`--yes` 与 `--repo` / `--target` SHALL 仅用于 `init` / `update`；`and init` SHALL NOT 接受 `--all` / `--dry-run` / `--strict` / `--json`。未知参数 SHALL 报错退出 1。

#### Scenario: update all 报错

- **WHEN** 用户执行 `and update all`
- **THEN** CLI SHALL 报错并提示 `and update --all`，退出 1

#### Scenario: init 拒绝批量参数

- **WHEN** 用户执行 `and init --all` 或 `and init --dry-run`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: --skip-worktrees 仅用于 --all

- **WHEN** 用户执行 `and update --skip-worktrees` 而未传 `--all`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: --force-agents 仅用于 update

- **WHEN** 用户执行 `and init --force-agents`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: list/forget 拒绝 --no-register

- **WHEN** 用户执行 `and list --no-register` 或 `and forget <path> --no-register`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: 未知参数报错

- **WHEN** 用户传入未定义参数
- **THEN** CLI SHALL 报错退出 1，SHALL NOT 静默忽略

#### Scenario: 合法组合可用

- **WHEN** 用户执行 `and update --all --yes --json --dry-run --skip-worktrees --strict`
- **THEN** CLI SHALL 接受组合并按各参数语义执行
