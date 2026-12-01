# Spec Delta：aindops-surface

## Purpose

定义 AINDops 标识面契约：28 个 skill 前缀、CLI 命令、项目 `.aindops*` 文件命名、旧名一次性迁移与退役、历史面与协议 token 边界，使「产品名 AINDops」与「用户实际输入 / 看到的命令、技能、文件」一致且可机械校验。

## ADDED Requirements

### Requirement: Skill 前缀统一为 aind-

所有 `and-*` skill SHALL 更名为 `aind-*`（28/28），目录名、`SKILL.md` frontmatter `name`、description、references、命令面与分发副本一并更新；活跃面 SHALL NOT 残留旧 `and-*` 技能名。

#### Scenario: 28 个技能全部新名

- **WHEN** 列举 `skills/` 下的 skill 目录
- **THEN** 28 个目录均以 `aind-` 开头，且不存在 `and-` 开头的 skill 目录

#### Scenario: 命令面新名

- **WHEN** 在 opencode 宿主执行 `and update` / `aind update` 后查看命令面
- **THEN** 生成 28 个 `aind-*.md` 命令文件，旧 `and-*.md` 不存在

### Requirement: CLI 命令统一为 aind

CLI 安装器命令 SHALL 为 `aind`（`init` / `update` / `list` / `forget` / `upgrade` / `--version`）；旧命令 `and` SHALL NOT 由新包提供，旧 `@andops/cli` 在迁移后卸载。

#### Scenario: 新命令可用

- **WHEN** 安装 `@aindops/cli` 新版本并执行 `aind --version`
- **THEN** 返回版本号；`aind --help` 列出 `init/update/list/forget/upgrade`

#### Scenario: 旧命令不保留

- **WHEN** 卸载旧 `@andops/cli` 后执行 `and --version`
- **THEN** 命令不存在；目标项目脚本中的 `and ...` 调用点由升级报告列出

### Requirement: 项目文件命名统一为 .aindops*

项目装配面文件 SHALL 为 `aindops.yaml` 与 `.aindops-manifest.json`；`~/.andops` SHALL 迁移为 `~/.aindops`；已退役的 `.andops-norms.json` SHALL 删除（备份保留），不重命名。

#### Scenario: 迁移后无旧文件

- **WHEN** `aind upgrade` 成功完成某项目
- **THEN** 该项目只有 `aindops.yaml`、`.aindops-manifest.json`；不存在 `andops.yaml`、`.andops-manifest.json`、`.andops-norms.json`（备份目录除外）

#### Scenario: 主目录切换

- **WHEN** `aind upgrade --home` 完成
- **THEN** `aind list` 从 `~/.aindops/installs.json` 读取；旧 `~/.andops` 已删除，备份保留

### Requirement: 一次性升级命令

`aind upgrade` SHALL 提供一次性迁移：`--dry-run` 先预览、`--all` / `--project` / `--home` / `--repo` 指定范围、`--yes` 执行；逐项目备份、改声明 / 清单 / 技能目录 / 命令文件、删除退役文件、守恒计数并输出报告；重复执行 SHALL 幂等。

#### Scenario: 预览零写入

- **WHEN** 执行 `aind upgrade --dry-run --all`
- **THEN** 输出逐项目动作清单与备份路径，文件系统零写入

#### Scenario: 幂等与报告

- **WHEN** 对已迁移项目再次执行 `aind upgrade`
- **THEN** 跳过已新名项，报告 `already-migrated`，不重复删除或改写

#### Scenario: 升级命令退役

- **WHEN** 升级版本之后的下一版 CLI 发布
- **THEN** `aind upgrade` 不再出现在 `aind --help`，命令被移除

### Requirement: 旧名退役与历史面豁免

旧 `and-*` 技能名 SHALL 登记为 retired（old → new，`since: 2026-11-30`）并由旧名守卫扫活跃面残留；历史面 `dev-notes/`、`openspec/changes/archive/`、`articles/` SHALL NOT 回改；协议 token `<!-- andops:pointer -->` 与 `<!-- andops:snapshot ... -->` SHOULD 保留，不随本 change 改名。

#### Scenario: 活跃面零残留

- **WHEN** 对活跃面（docs / norms / SKILL / references / cli / deploy / 根 AGENTS）执行旧名扫描
- **THEN** 零命中；历史面与兼容测试夹具不报红

#### Scenario: 历史面不变

- **WHEN** 检查 `dev-notes/` 与 `openspec/changes/archive/` 中的旧 skill 名
- **THEN** 文本保持原样，不因本 change 被改写
