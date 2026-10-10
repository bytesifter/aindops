# and-doctor Specification

## Purpose
定义 `and-doctor` skill 的采用声明与行为契约：对 AndOps 在一个项目里的 **`.opencode` 配置层**做**自检**与**智能修复**。行为正文在 skill 内部 `references/`（随 skill 分发），本 spec 仅保留采用声明与指针。

## Requirements

### Requirement: 自检与修复 skill 采用声明

本项目采用 `and-doctor` skill：对 AndOps 在项目内的 `.opencode` 配置层（工具面 / 指针 / 声明面 / 机器声明面 / 执行环境配置面）做自检与智能修复，使其他 and-* skill 可用。执行上下文、自检阶梯、语义判定、智能修复与边界红线的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文，仅保留采用声明与指针。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 AndOps 配置层自检与智能修复能力
- **THEN** 本 spec 存在且声明采用 `and-doctor` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: 可分发

`and-doctor` SHALL 随 `and init` / `and update` 分发到任意项目（与仅本仓、`metadata.distribute:false` 的 `and-machine` 相反），并在源仓库与下游项目均可用。

#### Scenario: 下游项目可得

- **WHEN** 在非 AndOps 的项目中执行 `and init` / `and update`
- **THEN** 目标项目 `.opencode/` 下 SHALL 出现 `and-doctor`（command 与 skill 副本）

#### Scenario: 源仓库内可用

- **WHEN** 在 AndOps 仓库内使用
- **THEN** `and-doctor` SHALL 可用

### Requirement: 作用对象与边界

`and-doctor` 的作用对象 SHALL 为**当前项目**的 **`.opencode` 配置层**（工具面 / 指针 / 声明面 / 机器声明面 / 执行环境配置面）。它与**部署环境**（ops 三件套 `and-qualify` / `and-admit` / `and-tidy`）、**机器**（`and-machine`）分属不同对象；[禁止] 审 `deploy/*` 实现、[禁止] 直连集群 / 机器、[禁止] 重复机械安装动作（归 `and` CLI）。

#### Scenario: 机器写动作重定向 and-machine

- **WHEN** 涉及机器运行时或机器修复
- **THEN** `and-doctor` SHALL NOT 自行处理，交由 `and-machine`

#### Scenario: 机械安装归 and CLI

- **WHEN** 工具面漂移（skills / commands 副本不一致）
- **THEN** `and-doctor` SHALL 引导经 `and` CLI 对齐，SHALL NOT 自行拷贝或删除 skill 文件

#### Scenario: 执行环境以「声明」归配置层

- **WHEN** 涉及**执行机本地环境**（本机 shell / 工具链）
- **THEN** `and-doctor` SHALL 以其**声明面**承载（写 `.opencode` 该本地面），[禁止] 判运行态、[禁止] 动机器；**部署环境就绪**（部署运行时）SHALL 仍归 ops 三件套 / `and-machine`
