# andops-cli Specification

## Purpose
AndOps 自举安装器 CLI 的行为契约：提供 `and install` 与 `and update` 命令，将团队规范入口（AGENTS.md）、opencode 命令入口（and-* 触发 skill）与 skill 源配置部署到目标环境并幂等更新，当前仅支持 opencode 目标，预留多 agent 扩展。

## Requirements

### Requirement: and install 部署到目标项目

`and install` SHALL 以**当前工作目录**为目标项目部署（方案 A）：用户在目标项目内执行 `and install --repo <AndOps仓库>`。目标项目路径 SHALL 取当前目录，不再以位置参数传入。AGENTS.md 部署 SHALL 走模板渲染（见 AGENTS.md 规范入口拷贝）；command 与 skills 配置行为不变。当前目录无效（不存在/不可写/非目录）时 SHALL 报错并停止。目标目录与 AndOps 仓库根相同时 SHALL 按"源仓库防护"报错停止。`--repo` 缺省时 SHALL 读环境变量 `ANDOPS_REPO`；未设 `ANDOPS_REPO` 且未传 `--repo` 时 SHALL 报错要求提供，SHALL NOT 使用硬编码默认路径。

#### Scenario: 全新目标项目安装

- **WHEN** 用户在尚无任何 AndOps 配置的目标项目目录内执行 `and install --repo <AndOps>`
- **THEN** CLI SHALL 生成 AGENTS.md 指针、部署全部 and-* command 文件、写入 skills 数组配置，并报告每项完成状态

#### Scenario: 无效目标路径

- **WHEN** 当前工作目录不存在或不可写
- **THEN** CLI SHALL 报错说明原因并停止，不产生部分部署

#### Scenario: 当前目录为目标

- **WHEN** 用户在目标项目目录内执行 `and install --repo <AndOps>`
- **THEN** CLI SHALL 以当前目录为目标，部署 AGENTS.md 指针、command、skills 配置

#### Scenario: 缺失仓库参数

- **WHEN** 用户执行 `and install` 且未提供 `--repo`、未设 `ANDOPS_REPO`
- **THEN** CLI SHALL 报错要求提供 AndOps 仓库路径（`--repo` 或 `ANDOPS_REPO`），SHALL NOT 使用硬编码默认路径

### Requirement: AGENTS.md 规范入口拷贝

`and install` SHALL 从 `cli/templates/AGENTS.md.template` 读取模板，替换 `{{PROJECT_NAME}}`（目标项目名）与 `{{ANDOPS_REPO}}`（AndOps 仓库路径）占位符，生成目标项目的 `AGENTS.md` 指针。目标项目已存在 `AGENTS.md` 时 SHALL 中断该步骤并提示人工先处理，SHALL NOT 自动覆盖、不询问覆盖、不合并。SHALL NOT 拷贝 AndOps 仓库根的完整 AGENTS.md。

#### Scenario: 首次拷贝

- **WHEN** 目标项目无 `AGENTS.md`
- **THEN** CLI SHALL 读模板、替换 `{{PROJECT_NAME}}` 与 `{{ANDOPS_REPO}}` 占位符，生成目标项目 AGENTS.md 指针（引用 AndOps 规范体系路径），无残留占位符

#### Scenario: 已存在 AGENTS.md

- **WHEN** 目标项目已存在 `AGENTS.md`
- **THEN** CLI SHALL 报告存在并中断该步骤，提示人工先处理，SHALL NOT 覆盖或自动改写

### Requirement: opencode command 部署

CLI SHALL 为每个已注册 skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），部署到 opencode 全局 commands 目录（`~/.config/opencode/commands/`）。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某 skill（如 `and-worktree-governance`）
- **THEN** SHALL 生成 `and-worktree-governance.md` 到全局 commands 目录，内容含描述与"加载对应 skill 执行"指令

#### Scenario: command 已存在

- **WHEN** 全局 commands 目录已存在同名 command 且内容为旧版
- **THEN** `and install` SHALL 覆盖为新版；`and update` SHALL 重新生成并覆盖

### Requirement: skills 数组配置校验

CLI SHALL 配置或校验 opencode 全局配置（`~/.config/opencode/opencode.json(c)`）的 `skills` 数组包含 AndOps 仓库 `skills/` 目录路径；已包含时 SHALL 不重复添加，仅报告已配置。

#### Scenario: 首次配置 skills 数组

- **WHEN** opencode 全局配置尚无 AndOps skills 路径
- **THEN** CLI SHALL 将 `D:/code/myagents.md/skills`（或安装时解析的仓库路径）加入 `skills` 数组并报告

#### Scenario: 已配置则跳过

- **WHEN** `skills` 数组已包含 AndOps 路径
- **THEN** CLI SHALL 跳过写入并报告已配置

### Requirement: and update 幂等更新

CLI SHALL 提供 `and update` 命令，重新执行安装职责（拷贝最新 AGENTS.md、重新生成 command、校验 skills 数组），确保已安装环境与 AndOps 仓库当前状态一致。update SHALL 不删除目标项目除本次部署外的其他文件。

#### Scenario: 更新到最新

- **WHEN** AndOps 仓库的 AGENTS.md 或 skill command 模板发生变更后执行 `and update`
- **THEN** CLI SHALL 覆盖目标项目 AGENTS.md（经确认）、覆盖 command 文件、校验 skills 配置，并报告变更项

### Requirement: 多 agent 扩展预留

CLI SHALL 将目标 agent 类型设计为可扩展参数：当前仅支持 `opencode`；未来新增 agent（如 Claude Code / Codex）SHALL 通过扩展目标适配器接入，不改变现有 opencode 行为。未指定目标时 SHALL 默认 opencode。

#### Scenario: 默认 opencode 目标

- **WHEN** 用户执行 `and install <project>` 未指定 agent 类型
- **THEN** CLI SHALL 按 opencode 目标执行部署

#### Scenario: 未来 agent 扩展

- **WHEN** 新增 agent 目标（如 claude-code）接入 CLI
- **THEN** SHALL 通过独立适配器实现对应部署逻辑，现有 opencode 部署行为保持不变

### Requirement: 源仓库防护

install 与 update SHALL 在部署前检测目标目录是否与 AndOps 仓库根相同（`targetDir == repoRoot`）；相同时 SHALL 报错"这是 AndOps 源仓库，无需 install；请到目标项目目录执行"并停止，SHALL NOT 执行任何写操作。

#### Scenario: 在源仓库内执行 install

- **WHEN** 用户在 AndOps 源仓库根目录内执行 `and install` 且目标即当前目录
- **THEN** CLI SHALL 检测 targetDir 等于 repoRoot，报错并停止，SHALL NOT 生成/覆盖任何文件

### Requirement: 写操作确认门禁

无 `--yes` 时，install/update 的写操作（AGENTS.md 生成、skills 配置改写）SHALL 在写前请求用户确认，未确认 SHALL 不执行该写操作。`--yes` 时 SHALL 跳过确认直接执行。

#### Scenario: 无 --yes 要求确认

- **WHEN** 用户执行 install 且未提供 `--yes`，存在待执行的写操作
- **THEN** CLI SHALL 在写前请求确认，未确认 SHALL 不执行

#### Scenario: --yes 跳过确认

- **WHEN** 用户执行 install 且提供 `--yes`
- **THEN** CLI SHALL 跳过确认直接执行全部写操作

### Requirement: skills 配置写后验证

skills 数组写入 opencode 全局配置后，CLI SHALL 解析配置验证 JSON 合法；解析失败 SHALL 回滚备份并报错，SHALL NOT 留下损坏配置。

#### Scenario: 写后解析失败回滚

- **WHEN** skills 写入后配置解析失败（JSON 损坏）
- **THEN** CLI SHALL 从备份恢复配置并报错，目标配置保持原状

### Requirement: repo 可信度校验

install/update 使用 `--repo`（或环境变量）指向的 AndOps 仓库根前，SHALL 确认该路径含 `cli/templates/AGENTS.md.template`；不含 SHALL 报错并停止，SHALL NOT 将该路径当作有效 AndOps 仓库处理。

#### Scenario: repo 路径含模板视为有效

- **WHEN** `--repo` 指向的路径含 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 视为有效 AndOps 仓库并继续部署

#### Scenario: repo 路径无效拒绝

- **WHEN** `--repo` 指向的路径不含 `cli/templates/AGENTS.md.template`
- **THEN** CLI SHALL 报错"不是有效的 AndOps 仓库"并停止
