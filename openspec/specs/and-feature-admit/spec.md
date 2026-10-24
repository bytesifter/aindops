# and-feature-admit Specification

## Purpose

本项目采用 `and-feature-admit` skill（master 侧集成收口）。集成行为的唯一权威标准为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

对齐版本: 0.4.5

## Requirements

### Requirement: 集成 skill 采用声明

本项目采用 `and-feature-admit` skill：在 master worktree 内完成变更收口闭环——合并门禁判定、feature→master 合并、推送 master、change 归档、固化 master（M 链收口提交）。主干**结构**变更（feature→master 合并、change 归档、收口结构提交）唯一归本 skill；**证据类产物**（各 skill 产出的报告）由产出 skill 各自提交并推送，不属本 skill 排他范围。执行上下文门禁、合并门禁判据与执行细则的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文，仅保留采用声明与指针。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 master 侧集成收口能力
- **THEN** 本 spec 存在且声明采用 `and-feature-admit` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: 执行上下文门禁

`and-feature-admit` 的执行入口为 **master worktree**，操作对象为 feature 分支（合并）、master（M 链收口）、change（归档）。当前会话位于非 master worktree 时 SHALL 拒绝执行并报告。

#### Scenario: 非 master worktree 拒绝

- **WHEN** 在非 master worktree 的会话中调用 and-feature-admit
- **THEN** skill SHALL 停下并报告「集成须在 master worktree 执行」

#### Scenario: master worktree 放行

- **WHEN** 在 master worktree 的会话中调用 and-feature-admit
- **THEN** skill SHALL 继续执行集成流程

### Requirement: 合并门禁消费验证证据

`and-feature-admit` SHALL 在 feature→master 合并前执行合并门禁判定，判据数据源为 `and-feature-qualify` 产出的 `summary.json`（`dev-notes/test-reports/<feature>/`）与测试计划（`dev-notes/test-plans/<feature>/`）。门禁 SHALL 消费证据的状态与代码指纹，[禁止] 解析报告正文推断结果。门禁未通过 SHALL NOT 合并，且 SHALL 将未通过原因记入报告。

#### Scenario: 门禁通过才合并

- **WHEN** 计划声明需要的各层证据齐备、其 `status` 均为 `pass`，且代码指纹与待合并代码一致
- **THEN** skill SHALL 执行 feature→master 合并

#### Scenario: 门禁未过不合并

- **WHEN** 合并门禁判定未通过
- **THEN** skill SHALL NOT 合并，并记录未合并原因

#### Scenario: 证据缺失不合并

- **WHEN** 计划声明需要的某层证据缺失
- **THEN** skill SHALL NOT 合并，并记录缺失的层

#### Scenario: 证据与代码不符不合并

- **WHEN** 证据记录的代码指纹与待合并代码不一致
- **THEN** skill SHALL NOT 合并，并将该证据记为过期（视同未执行）

#### Scenario: 状态非通过不合并

- **WHEN** 某层证据的 `status` 为 `fail` 或 `not_executed`
- **THEN** skill SHALL NOT 合并，并记录该层状态与原因

### Requirement: 合并后归档

`and-feature-admit` SHALL 在 feature 分支合并进 master 后执行 change 归档（openspec 归档流程）；合并未完成 SHALL NOT 归档。

#### Scenario: 合并后归档

- **WHEN** feature 分支已合并进 master
- **THEN** skill SHALL 执行该 change 的归档流程

#### Scenario: 未合并不归档

- **WHEN** feature 分支尚未合并进 master
- **THEN** skill SHALL NOT 归档该 change

### Requirement: master 收口提交（本次产物限定）

`and-feature-admit` SHALL 在 feature→master 合并与 change 归档完成后，对 master 工作区执行收口提交（M 链）。收口提交（结构产物 + 本轮证据）归 `and-feature-admit`：[必须] 收口提交范围限定**本次运行产物**，[禁止] 以 `git add -A` 扫描全工作区；出现超出本次产物的改动（他人改动等**非证据类**滞留）→ SHALL 停下报告、[禁止] 擅自纳入。各产出 skill 的**证据类产物**由其各自提交并推送，不构成「超出本次产物」。集成验证证据在推送之后产出，SHALL 由后续证据提交入库。收口 SHALL NOT 以 change 的 in-progress 状态门控；HEAD 领先 origin/master 时 SHALL 推送 master。

#### Scenario: 归档后按本次产物收口

- **WHEN** 合并与归档完成且 master 工作区的改动仅限本次运行产物
- **THEN** skill SHALL 提交本次运行产物，并在 HEAD 领先 origin/master 时推送 master

#### Scenario: 超出本次产物停下

- **WHEN** master 工作区含非本次运行产物的**非证据类**改动（他人代码改动 / 历史滞留实现）
- **THEN** skill SHALL 停下报告该改动，SHALL NOT 将其纳入本次收口

#### Scenario: 证据类残渣不阻断收口

- **WHEN** master 工作区含其他 skill 产出的**证据类**产物（报告）
- **THEN** skill SHALL NOT 因该残留停下问人；该产物由产出 skill 各自提交推送

#### Scenario: 集成验证证据留存

- **WHEN** 集成验证在推送之后产出证据报告
- **THEN** skill SHALL 经后续证据提交使其入库并推送

#### Scenario: in-progress change 不阻断收口

- **WHEN** master 上存在 in-progress change
- **THEN** skill SHALL NOT 因该状态阻断收口

### Requirement: 可选预热驱动

`and-feature-admit` 在 master 集成验证（部署 master + 完整测试）部署目标环境前，项目部署入口暴露**基础镜像预热**抓手（如 `warm` 动词）时 SHALL 于构建前驱动该抓手，使构建基础镜像就绪；入口未暴露该抓手时 SHALL 跳过并记「不适用」，SHALL NOT 臆断预热方式。基础镜像预热归应用侧（本 skill 驱动入口），SHALL NOT 依赖机器域提供。

#### Scenario: 入口暴露预热抓手时驱动

- **WHEN** master 集成验证进入构建步骤，且项目部署入口暴露基础镜像预热抓手
- **THEN** skill SHALL 于构建前驱动该抓手，使基础镜像就绪后再构建

#### Scenario: 入口未暴露预热抓手

- **WHEN** 项目部署入口未暴露基础镜像预热抓手
- **THEN** skill SHALL 跳过预热并记「不适用」，SHALL NOT 臆断预热方式
