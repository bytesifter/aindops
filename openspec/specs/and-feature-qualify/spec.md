# and-feature-qualify Specification

## Purpose

本项目采用 `and-feature-qualify` skill（feature 侧开发后验证）。验证行为的唯一权威标准为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

对齐版本: 0.5.0

## Requirements

### Requirement: 验证 skill 采用声明

本项目采用 `and-feature-qualify` skill：在**当前会话所在 worktree（非 master）**内完成开发后验证闭环——固化（游离态先落 `feature/<change>` 分支，再提交当前 worktree 的代码修改）、同步主干（merge master）、冲突解决、部署目标环境、分层测试、生成测试报告、推送分支。其隐含前提是当前 worktree 有代码修改（本次开发的产物）。执行上下文门禁、验证流程与冲突判定标准的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文，仅保留采用声明与指针。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 feature 侧开发后验证能力
- **THEN** 本 spec 存在且声明采用 `and-feature-qualify` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 有代码修改才进入验证闭环

- **WHEN** 在当前会话所在 worktree（非 master）调用 and-feature-qualify 且该 worktree 有代码修改
- **THEN** skill SHALL 执行验证闭环（固化 → 同步主干 → 冲突解决 → 部署 → 测试 → 报告 → 推送）

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: 执行上下文门禁

`and-feature-qualify` 的执行入口为**当前会话所在的 worktree（非 master）**——`feature/<change>` 分支或游离态（`detached`）均可；操作对象为**当前 worktree**。当前会话位于 master worktree 时 SHALL 拒绝执行并报告，SHALL NOT 产生写操作。游离态下，固化第一步 SHALL 落 `feature/<change>` 分支后再提交与验证。固化归属决策（分支状态 × 会话归属）的唯一权威见 `dev-notes/requirements/restructure-ops-skills/README.md` R7。

#### Scenario: master worktree 拒绝

- **WHEN** 在 master worktree 的会话中调用 and-feature-qualify
- **THEN** skill SHALL 停下并报告「验证须在非 master worktree 执行」，不执行后续步骤

#### Scenario: feature worktree 放行

- **WHEN** 在当前会话的 feature worktree（`feature/<change>`）中调用 and-feature-qualify
- **THEN** skill SHALL 继续执行验证流程

#### Scenario: 当前会话游离态落分支后放行

- **WHEN** 在当前会话所在的游离态 worktree（`detached`，有本次开发改动）中调用 and-feature-qualify
- **THEN** skill SHALL 先落 `feature/<change>` 分支，再继续固化与验证流程

### Requirement: 验证闭环产物

`and-feature-qualify` SHALL 在验证完成后产出两类持久产物：分层测试证据与已推送的 feature 分支。证据 SHALL 按「层 × 应用」组织：每个应用各一份单元证据与一份系统内证据，整个项目一份端到端证据。每份证据 SHALL 含 `summary.json`（机器读，状态取 `pass` / `fail` / `not_executed`，并记录被测代码的树指纹）与由其渲染的 `report.md`（人读）。证据 SHALL 作为 master 侧合并门禁（`and-feature-admit`）的输入。

#### Scenario: 报告与分支双产物

- **WHEN** 验证流程完成
- **THEN** `dev-notes/test-reports/<feature>/` 下 SHALL 存在按「层 × 应用」组织的 `summary.json` 与 `report.md`，且 feature 分支已推送至远端

#### Scenario: 证据绑定代码指纹

- **WHEN** 产出任一层证据
- **THEN** 其 `summary.json` SHALL 记录被测代码的树指纹（排除证据目录自身），使证据可判定是否对应当前代码

#### Scenario: 未执行的层仍产出证据

- **WHEN** 某层因环境不可用等原因未能执行
- **THEN** 该层 SHALL 仍产出 `summary.json` 并记 `status` 为 `not_executed` 与原因，[禁止] 以文件缺省表达未执行

#### Scenario: 端到端证据不按应用拆分

- **WHEN** 产出端到端证据
- **THEN** 整个项目 SHALL 只有一份，不因应用数量增加而拆分

### Requirement: 冲突解决判定

`and-feature-qualify` 在同步主干（merge master）产生冲突时 SHALL 以业务逻辑为判定依据、尽可能 AI-native：经判定无业务冲突的机械冲突 SHALL 尝试自动解决；经判定有业务冲突的语义冲突 SHALL 停下、给出解决建议并交人工解决，SHALL NOT 自动决定语义冲突解法。

#### Scenario: 机械冲突自动解决

- **WHEN** 同步主干产生的冲突经业务逻辑判定为无冲突（如重命名 / 格式 / 无重叠改动）
- **THEN** skill SHALL 尝试自动解决并继续验证流程

#### Scenario: 语义冲突停下交人工

- **WHEN** 同步主干产生的冲突经业务逻辑判定为有冲突（同一逻辑区域双方修改）
- **THEN** skill SHALL 停下、给出解决建议并交人工解决，SHALL NOT 自动决定解法

### Requirement: 部署驱动

`and-feature-qualify` 部署目标环境时 SHALL 驱动项目声明的部署入口（引导实现，不绑定具体项目实现）；项目未声明部署入口时 SHALL 停下报告，SHALL NOT 臆断部署方式。

#### Scenario: 驱动项目部署入口

- **WHEN** 项目已声明部署入口（如环境配置 + 部署编排脚本）
- **THEN** skill SHALL 驱动该入口将当前分支部署到目标环境

#### Scenario: 无部署入口停下报告

- **WHEN** 项目未声明部署入口
- **THEN** skill SHALL 停下报告，SHALL NOT 臆断部署方式

### Requirement: 可选预热驱动

`and-feature-qualify` 部署目标环境前，项目部署入口暴露**基础镜像预热**抓手（如 `warm` 动词）时 SHALL 于构建前驱动该抓手，使构建基础镜像就绪；入口未暴露该抓手时 SHALL 跳过并记「不适用」，SHALL NOT 臆断预热方式。基础镜像预热归应用侧（本 skill 驱动入口），SHALL NOT 依赖机器域提供。

#### Scenario: 入口暴露预热抓手时驱动

- **WHEN** 项目部署入口暴露基础镜像预热抓手，且本 skill 进入构建步骤
- **THEN** skill SHALL 于构建前驱动该抓手，使基础镜像就绪后再构建

#### Scenario: 入口未暴露预热抓手

- **WHEN** 项目部署入口未暴露基础镜像预热抓手
- **THEN** skill SHALL 跳过预热并记「不适用」，SHALL NOT 臆断预热方式
