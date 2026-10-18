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

CLI SHALL 提供 `and update` 命令，将目标项目 `.opencode/` 与 AndOps 仓库当前状态**同步**：刷新 AGENTS.md 指针（经确认）、重新生成 command 文件、刷新 skills 副本，并**清理目标侧已退役项**——在 `and-*/` 与 `_shared/` 两个管理子树内**递归**比对：删除目标侧存在而源清单不存在的**文件与目录**（含 `_shared/` 内部被源删除的单文件），并清除清空后的空目录；生成物 `__pycache__`/`*.pyc` 不纳入拷贝与比对。清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）。update SHALL NOT 删除或修改管理子树（`and-*/`、`_shared/`）之外的目标文件（用户自建项、openspec-*/opsx-* 等其他生态产物一律保留），**声明面白名单与部署清单除外**：声明面缺失则 backfill、存在则仅校验不覆盖项目值（见「声明面键校验」），部署清单由 AndOps 拥有并更新（见「部署清单记录」）。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新与清理。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板或 skill 内容发生变更后执行 `and update`
- **THEN** CLI SHALL 刷新目标项目 AGENTS.md（经确认）、覆盖 command 文件、覆盖 skills 副本，并报告变更项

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

无 `--yes` 时，`and init`/`and update` 的写操作（AGENTS.md 生成、command/skills 拷贝覆盖）SHALL 在写前请求用户确认，未确认 SHALL 不执行该写操作。`--yes` 时 SHALL 跳过确认直接执行。源仓库 AGENTS.md 跳过步骤不产生写操作，SHALL 不要求确认。

#### Scenario: 无 --yes 要求确认

- **WHEN** 用户执行 `and init` 且未提供 `--yes`，存在待执行的写操作
- **THEN** CLI SHALL 在写前请求确认，未确认 SHALL 不执行

#### Scenario: --yes 跳过确认

- **WHEN** 用户执行 `and init` 且提供 `--yes`
- **THEN** CLI SHALL 跳过确认直接执行全部写操作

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

`and init`/`and update` SHALL 写/更新 `.opencode/.andops-manifest.json`，记录部署面清单（如 agentsMd / commands / skills / declarations）、CLI 版本与清单结构版本，作为 update 判定期望面与执行版本迁移的依据。清单缺失时 SHALL 视为旧版安装，按当前清单重建并 backfill 缺失面。

#### Scenario: update 写部署清单

- **WHEN** 执行 `and init` 或 `and update`
- **THEN** CLI SHALL 写 `.opencode/.andops-manifest.json`，含部署面清单、CLI 版本与清单结构版本

#### Scenario: 旧版安装无清单

- **WHEN** 目标项目无 `.opencode/.andops-manifest.json`（旧版安装）
- **THEN** CLI SHALL 视为旧版，重建清单并 backfill 缺失声明面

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
