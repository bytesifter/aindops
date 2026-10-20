# and-env-ready Specification

## Purpose
本项目采用 `and-env-ready` skill（项目智能诊断与配置自理）。其行为标准唯一权威为 skill 内部文件 `skills/and-env-ready/references/readiness-standards.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 项目诊断 skill 采用声明

本项目采用 `and-env-ready` skill：对当前项目做**智能诊断**（配置 / skill / 机器 / 项目实现 / 制品），对**配置问题**做修复，并提供**整备**（制品预热与声明生成）与**就绪度报告**。执行上下文、诊断阶梯、语义判定、修复白名单、整备动作与边界红线的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用项目诊断能力
- **THEN** 本 spec 存在且声明采用 `and-env-ready` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: 可分发

`and-env-ready` SHALL 随 `and init` / `and update` 分发到任意项目（与仅本仓、`metadata.distribute:false` 的 `and-machine-manage` 相反），并在源仓库与下游项目均可用。

#### Scenario: 下游项目可得

- **WHEN** 在非 AndOps 的项目中执行 `and init` / `and update`
- **THEN** 目标项目 `.opencode/` 下 SHALL 出现 `and-env-ready`（command 与 skill 副本）

#### Scenario: 源仓库内可用

- **WHEN** 在 AndOps 仓库内使用
- **THEN** `and-env-ready` SHALL 可用

### Requirement: 作用对象（宽诊断）

`and-env-ready` 的作用对象 SHALL 覆盖当前项目的**五个面**：**配置**（`.opencode` 声明 + 机器声明面 `machines/` + 项目层面 `deploy/` 配置与项目级声明）、**skill**（工具面 / 漂移）、**机器**（**环境就绪**：经入口就绪读面 `check --json` 观测；机器底座就绪的权威归 `and-machine-manage`，本 skill 只读不判）、**项目实现**（入口契约的**可观测形态**：入口存在、标准动词具备、就绪读面形态）、**制品**（镜像清单齐备性与命名）。诊断 SHALL 为**只读**。

#### Scenario: 五面诊断

- **WHEN** 执行 `and-env-ready` 自检
- **THEN** 输出涵盖配置 / skill / 机器 / 项目实现 / 制品五面，各自判绿 / 红 / 跳过 + 原因

#### Scenario: 诊断只读

- **WHEN** 诊断机器或项目实现
- **THEN** `and-env-ready` SHALL NOT 写机器、SHALL NOT 改实现

### Requirement: 能力边界（诊断宽 · 修复窄 · 不修能力）

`and-env-ready` SHALL 具备**诊断**（五面，只读）与**修复配置问题**（缺补 / 错正，写配置声明）。它 SHALL NOT 修**能力问题**（实现缺陷 / 运行态缺陷 —— 因不懂 `deploy/` 实现）；遇能力问题 SHALL 只**报告 + 引导**（机器能力 → `and-machine-manage`；运行态 → ops 三件套 / 入口）。配置修复 [必须] 经确认、幂等、复检为绿，且 [禁止] 覆盖项目已有值。

#### Scenario: 修配置问题

- **WHEN** 配置声明出现缺键 / 错值 / 错位 / 不自洽
- **THEN** `and-env-ready` 生成或修正该配置声明，经确认后复检为绿

#### Scenario: 能力问题只报告

- **WHEN** 发现 `deploy.sh` 实现缺陷（语义不符）或运行态异常
- **THEN** `and-env-ready` SHALL NOT 修改实现 / 运行态，只报告并引导到责任方

### Requirement: 整备与声明生成

`and-env-ready` SHALL 提供**整备**：红项 [必须] 经**入口**驱动（制品预热 `warm`、就绪读面 `check`），[禁止] 本 skill 直接动机器 / registry；并 SHALL 生成缺失的**本机 / 项目声明**（机器指针 `.opencode/machines/active`、项目级声明 `deploy/project.yaml`）。

#### Scenario: 驱动入口整备

- **WHEN** 制品就绪面判红（本地 registry 缺清单镜像）
- **THEN** `and-env-ready` [必须] 经**入口** `warm` 整备（或引导），SHALL NOT 自行推送镜像

#### Scenario: 生成声明

- **WHEN** 机器指针或项目级声明缺失
- **THEN** `and-env-ready` 生成之（经确认 · 幂等 · 复检为绿）

### Requirement: 就绪度报告

`and-env-ready` SHALL 产出**就绪度报告**（人读 + `--json`），含逐面状态（绿 / 红 / 跳过 + 原因）、整体结论与红项**下一步引导**（诊断 / 修复 / 人工）。

#### Scenario: 报告产出

- **WHEN** 执行 `and-env-ready`（含 `--json`）
- **THEN** 输出合法、含逐面状态与整体结论，并给出红项引导
