# Spec Delta

## ADDED Requirements

### Requirement: 项目声明面 scaffold（init）

`and init` SHALL 在目标项目生成项目声明面 `.opencode/andops.yaml`（读取 `cli/templates/andops.yaml.template`），含 `active` 占位与 `skills.and-tidy.idle_days` 默认值——作为项目活跃环境与可迭代默认值的**唯一声明**。目标项目已存在该文件时 SHALL NOT 覆盖（其内容归项目所有），仅报告。模板缺失时 SHALL 跳过该步骤并报告，[禁止] 臆断生成。

#### Scenario: 全新项目 init 生成声明面

- **WHEN** 目标项目无 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL 从模板生成 `.opencode/andops.yaml`（含 `active` 占位与 `skills.and-tidy.idle_days`）并报告完成

#### Scenario: 已存在声明面不覆盖

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL NOT 覆盖其内容，仅报告其存在

#### Scenario: 模板缺失跳过

- **WHEN** `cli/templates/andops.yaml.template` 缺失
- **THEN** CLI SHALL 跳过声明面生成并报告，其余部署步骤照常执行

### Requirement: and update backfill 缺失声明面

存量项目只能经 `and update` 升级。`and update` SHALL 检测声明面清单中每个面是否存在，**不存在的 SHALL backfill 创建**（占位），使存量项目获得新增声明面。backfill 为写操作，SHALL 遵守写操作确认门禁。

#### Scenario: 存量项目缺声明面

- **WHEN** 目标项目无 `.opencode/andops.yaml` 且执行 `and update`
- **THEN** CLI SHALL 创建占位 `.opencode/andops.yaml` 并报告（无 `--yes` 时先请求确认）

### Requirement: 声明面键校验

`and update` SHALL 校验已存在声明面中契约引用的键（如 `skills.and-tidy.idle_days`）是否存在；缺失的 SHALL 以默认值补齐该键并报告为「空头键」修复。[禁止] 覆盖项目已填写（存在）的任何值。

#### Scenario: 键缺失补齐并报告

- **WHEN** `.opencode/andops.yaml` 存在但不含 `skills.and-tidy.idle_days`
- **THEN** CLI SHALL 以默认值补齐该键并报告，SHALL NOT 改动其它键

#### Scenario: 项目改过的值保留

- **WHEN** `.opencode/andops.yaml` 的 `skills.and-tidy.idle_days` 已被项目改为非默认值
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

## MODIFIED Requirements

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，将目标项目 `.opencode/` 与 AndOps 仓库当前状态**同步**：刷新 AGENTS.md 指针（经确认）、重新生成 command 文件、刷新 skills 副本，并**清理目标侧已退役的 and-* 项**——删除 `.opencode/commands/` 中不在当前 skill 清单的 `and-*.md` 文件，删除 `.opencode/skills/` 中不在当前清单的 `and-*/` 目录；`_shared/` 跟随源（源有则覆盖、源无则删）。清理动作 SHALL 遵守写操作确认门禁（无 `--yes` 时先列出将删项请求确认）。update SHALL NOT 删除或修改 `and-` 前缀之外的目标文件（用户自建项、openspec-*/opsx-* 等其他生态产物一律保留），**声明面白名单与部署清单除外**：声明面缺失则 backfill、存在则仅校验不覆盖项目值（见「声明面键校验」），部署清单由 AndOps 拥有并更新（见「部署清单记录」）。目标目录与 AndOps 仓库根相同时按"源仓库跳过 AGENTS.md"处理，command/skills 照常刷新与清理。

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

#### Scenario: 声明面存在时只校验

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and update`
- **THEN** CLI SHALL 仅校验其契约引用键，SHALL NOT 覆盖项目已填写的值
