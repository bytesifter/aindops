# exec-env Specification

## Purpose
定义项目对**执行环境**的声明：落点与格式、解析与回退、以及供各 skill 统一读取的契约，使需要 POSIX shell 的能力不再各自按名探测本机 shell。

## Requirements

### Requirement: 执行环境声明面（本机作用域 · 不入库）

项目 SHALL 支持一个**执行机（本机）作用域**的执行环境声明面 `.opencode/exec-env.local.env`：per-person、gitignored（不入库），以键 `POSIX_SHELL` 声明"运行 POSIX 脚本所用的命令"。

#### Scenario: 按声明解析

- **WHEN** 需要运行一段 POSIX 脚本
- **THEN** 系统 SHALL 读取 `.opencode/exec-env.local.env` 的 `POSIX_SHELL` 作为运行命令

#### Scenario: 缺失回退

- **WHEN** 声明面或键缺失
- **THEN** 系统 SHALL 回退为 `bash`（即挂载本能力之前的行为）

#### Scenario: 不入库

- **WHEN** 该声明面存在
- **THEN** 它 SHALL 被 `.gitignore` 忽略，[禁止] 随仓共享本机解析值

### Requirement: 统一读取契约

需要 POSIX shell 的 skill SHALL 读取执行环境声明并按其命令执行；[禁止] 各自按名（如裸 `bash`）探测或假定本机 shell。

#### Scenario: skill 读声明而非自探

- **WHEN** 某 skill 需要运行一段 POSIX 脚本
- **THEN** 它 SHALL 使用声明面给出的命令，[禁止] 自行按名解析 shell

#### Scenario: 探测收敛到单一处

- **WHEN** 需要发现 / 确认本机可用的 POSIX shell
- **THEN** 该探测 SHALL 仅发生在 `and-env-ready`（配置层），[禁止] 散落在各 skill
