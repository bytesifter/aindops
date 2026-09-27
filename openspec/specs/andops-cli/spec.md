# andops-cli Specification

## Purpose
AndOps 自举安装器 CLI 的行为契约：提供 `and install` 与 `and update` 命令，将团队规范入口（AGENTS.md）、opencode 命令入口（and-* 触发 skill）与 skill 源配置部署到目标环境并幂等更新，当前仅支持 opencode 目标，预留多 agent 扩展。

## Requirements

### Requirement: and install 部署到目标项目

CLI SHALL 提供 `and install <target-project>` 命令，将以下内容部署到目标环境：将 AndOps 仓库根 `AGENTS.md` 拷贝到 `<target-project>/AGENTS.md`；为每个已注册 skill 生成 opencode command 文件并部署到 opencode 全局 commands 目录；配置或校验 opencode `skills` 数组指向 AndOps 仓库 `skills/` 目录。目标项目路径缺失或无效时 SHALL 报错并停止。

#### Scenario: 全新目标项目安装

- **WHEN** 用户对尚无任何 AndOps 配置的目标项目执行 `and install`
- **THEN** CLI SHALL 拷贝 AGENTS.md、部署全部 and-* command 文件、写入 skills 数组配置，并报告每项完成状态

#### Scenario: 无效目标路径

- **WHEN** 用户传入不存在或不可写的目标项目路径
- **THEN** CLI SHALL 报错说明原因并停止，不产生部分部署

### Requirement: AGENTS.md 规范入口拷贝

`and install` SHALL 将 AndOps 仓库根的 `AGENTS.md` 拷贝为目标项目的 `AGENTS.md`。目标项目已存在 `AGENTS.md` 时 SHALL 提示确认覆盖，未确认 SHALL 保留原文件。

#### Scenario: 首次拷贝

- **WHEN** 目标项目无 `AGENTS.md`
- **THEN** CLI SHALL 拷贝 AndOps 的 AGENTS.md 到目标项目根目录并报告成功

#### Scenario: 已存在 AGENTS.md

- **WHEN** 目标项目已有 `AGENTS.md`
- **THEN** CLI SHALL 询问是否覆盖，用户拒绝时 SHALL 保留原文件并继续其余部署

### Requirement: opencode command 部署

CLI SHALL 为每个已注册 skill 生成 opencode command 文件（`.opencode/commands/and-<skill>.md` 形式），部署到 opencode 全局 commands 目录（`~/.config/opencode/commands/`）。command 内容 SHALL 指示模型加载对应 skill 并按 skill 定义的工作流执行。V2 不支持 skill slash 触发（官方 not_planned），故以 command 作为 `/and-<skill>` 的触发入口。

#### Scenario: 生成并部署 command

- **WHEN** CLI 部署某 skill（如 `and-worktree-manage`）
- **THEN** SHALL 生成 `and-worktree-manage.md` 到全局 commands 目录，内容含描述与"加载对应 skill 执行"指令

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
