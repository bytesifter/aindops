# Spec Delta

## ADDED Requirements

### Requirement: linked worktree 不作部署目标

`and init` / `and update` 的目标目录为 linked worktree 时 SHALL 拒绝执行并退出非 0，提示在主工作树更新，SHALL NOT 产生任何写入（含 command / skills / 声明面 / 部署清单）。`and update --all` SHALL 默认跳过 linked worktree。仅在显式传入 `--include-worktrees`（只可与 `--all` 连用）时才把 linked worktree 纳入部署。

#### Scenario: init 在 linked worktree 内拒绝

- **WHEN** 用户在 linked worktree 目录内执行 `and init`
- **THEN** CLI SHALL 报错说明「linked worktree 不是安装目标，请在主工作树执行」，退出非 0，SHALL NOT 写入任何文件

#### Scenario: update 在 linked worktree 内拒绝

- **WHEN** 用户在 linked worktree 目录内执行 `and update`
- **THEN** CLI SHALL 报错并退出非 0，SHALL NOT 刷新 command / skills，SHALL NOT 更新部署清单

#### Scenario: --all 默认跳过 linked worktree

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all` 且未传 `--include-worktrees`
- **THEN** CLI SHALL 跳过该路径、SHALL NOT 写入该 worktree，并在计划与报告中给出跳过原因

#### Scenario: --include-worktrees 显式纳入

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all --include-worktrees`
- **THEN** CLI SHALL 按常规部署面更新该 worktree，并保留其登记项

### Requirement: 登记表 worktree 项迁移

`and update --all` 未传 `--include-worktrees` 时 SHALL 把登记表中的 linked worktree 项移出登记表，口径与 `missing` / `not-installed` 一致（先计划、经确认后清理），并在计划与报告中单列数量与路径。迁移 SHALL 幂等：移除后不再产生新的 worktree 登记项。

#### Scenario: 默认迁移移除 worktree 项

- **WHEN** 登记表含 linked worktree 项，执行 `and update --all --yes`
- **THEN** CLI SHALL 在计划中报告该项将被移出登记表，执行后 `and list` SHALL NOT 再列出该路径

#### Scenario: --include-worktrees 不迁移

- **WHEN** 登记表含 linked worktree 项，执行 `and update --all --include-worktrees`
- **THEN** CLI SHALL NOT 移除该登记项

### Requirement: and update --all 批量遍历与 worktree 跳过

`and update --all` SHALL 只遍历安装登记表，SHALL NOT 扫描目录或纳入未登记项目；对每个登记项解析源、判定可达性与安装状态并生成计划。linked worktree 项 SHALL 默认跳过（见「linked worktree 不作部署目标」），仅 `--include-worktrees` 时纳入部署。`--all` SHALL 修复登记表不变式：`missing` / `not-installed` / linked worktree 项 SHALL 被清除（见「登记表不变式自愈」与「登记表 worktree 项迁移」）；`unreachable`（见「登记项可达性判定」）SHALL NOT 被清除。无登记项 SHALL 报告空清单并退出 0。`and update all` SHALL 报错并提示改用 `--all`。

#### Scenario: 只遍历登记项

- **WHEN** 某项目已安装但未登记，另一个项目已登记
- **THEN** `and update --all` SHALL 只遍历已登记项目，SHALL NOT 更新未登记项目

#### Scenario: 登记路径缺失

- **WHEN** 登记项路径不存在且其所在卷根存在
- **THEN** CLI SHALL 标记该项为 `missing`、SHALL NOT 写入该项目，并 SHALL 在确认后将其移出登记表

#### Scenario: 登记路径未安装

- **WHEN** 登记项路径存在但未安装 AndOps
- **THEN** CLI SHALL 标记该项为 `not-installed`、SHALL NOT 写入该项目，并 SHALL 在确认后将其移出登记表

#### Scenario: 卷不可达项不清理

- **WHEN** 登记项路径不存在且卷根亦不存在
- **THEN** CLI SHALL 标记该项为 `unreachable`、SHALL NOT 将其移出登记表、SHALL 继续处理其余项

#### Scenario: linked worktree 默认跳过

- **WHEN** 登记表含 linked worktree 路径，执行 `and update --all`
- **THEN** CLI SHALL 跳过该 worktree、SHALL NOT 写入，并按「登记表 worktree 项迁移」移出登记表

#### Scenario: 空登记表

- **WHEN** 登记表不存在或 `installs` 为空，执行 `and update --all`
- **THEN** CLI SHALL 报告空清单并退出 0，SHALL NOT 扫描当前目录

#### Scenario: and update all 不是正式写法

- **WHEN** 用户执行 `and update all`
- **THEN** CLI SHALL 报错并提示改用 `and update --all`，SHALL NOT 把 `all` 静默忽略或当作项目路径

## REMOVED Requirements

### Requirement: and update --all 批量遍历

**Reason**: 该 requirement 的 worktree 默认包含语义被反转（默认跳过 + 登记表迁移），两个既有 scenario（"worktree 默认包含" / "--skip-worktrees 跳过"）与新规则直接冲突；需求名保留会使归档后的主 spec 自相矛盾。

**Migration**: linked worktree 不再随 `--all` 更新，也不再保留登记项。需要在 worktree 内获取最新 `.opencode` 时，在主工作树更新后由 git 传递；确需批量写入 worktree 时显式传 `--include-worktrees`。其余批量遍历语义（只遍历登记项 / missing / not-installed / unreachable / 空清单 / `and update all` 报错）原样迁入「and update --all 批量遍历与 worktree 跳过」。

## MODIFIED Requirements

### Requirement: 命令面参数校验

CLI SHALL 拒绝未定义参数与不适用组合：`and update all` SHALL 报错提示 `--all`；`--all` / `--include-worktrees` / `--force-agents` / `--strict` / `--dry-run` / `--allow-dirty-source` SHALL 仅用于 `and update`；`--json` SHALL 用于 `and update` / `and list` / `and forget`；`--no-register` SHALL 仅用于 `init` / `update`；`--yes` 与 `--repo` / `--target` SHALL 仅用于 `init` / `update`；`and init` SHALL NOT 接受 `--all` / `--dry-run` / `--strict` / `--json`。`--skip-worktrees` SHALL 视为已退役参数并报错。未知参数 SHALL 报错退出 1。

#### Scenario: update all 报错

- **WHEN** 用户执行 `and update all`
- **THEN** CLI SHALL 报错并提示 `and update --all`，退出 1

#### Scenario: init 拒绝批量参数

- **WHEN** 用户执行 `and init --all` 或 `and init --dry-run`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: --skip-worktrees 仅用于 --all

- **WHEN** 用户执行 `and update --skip-worktrees` 而未传 `--all`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: --include-worktrees 仅用于 --all

- **WHEN** 用户执行 `and update --include-worktrees` 而未传 `--all`
- **THEN** CLI SHALL 报错退出 1

#### Scenario: --skip-worktrees 已退役

- **WHEN** 用户执行 `and update --all --skip-worktrees`
- **THEN** CLI SHALL 报错说明该参数已退役（默认即跳过 worktree，反选请用 `--include-worktrees`），退出 1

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

- **WHEN** 用户执行 `and update --all --yes --json --dry-run --include-worktrees --strict`
- **THEN** CLI SHALL 接受组合并按各参数语义执行
