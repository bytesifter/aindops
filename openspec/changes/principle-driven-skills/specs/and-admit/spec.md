# Spec Delta

## MODIFIED Requirements

### Requirement: 集成 skill 采用声明

本项目采用 `and-admit` skill：在 master worktree 内完成变更收口闭环——合并门禁判定、feature→master 合并、推送 master、change 归档、固化 master（M 链收口提交）。主干**结构**变更（feature→master 合并、change 归档、收口结构提交）唯一归本 skill；**证据类产物**（各 skill 产出的报告）由产出 skill 各自提交并推送，不属本 skill 排他范围。执行上下文门禁、合并门禁判据与执行细则的唯一权威为 skill 内部文件（`references/`，随 skill 分发），本 spec SHALL NOT 复述行为规则正文，仅保留采用声明与指针。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用 master 侧集成收口能力
- **THEN** 本 spec 存在且声明采用 `and-admit` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为正文变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

### Requirement: master 收口提交（本次产物限定）

`and-admit` SHALL 在 feature→master 合并与 change 归档完成后，对 master 工作区执行收口提交（M 链）。收口提交（结构产物 + 本轮证据）归 `and-admit`：[必须] 收口提交范围限定**本次运行产物**，[禁止] 以 `git add -A` 扫描全工作区；出现超出本次产物的改动（他人改动等**非证据类**滞留）→ SHALL 停下报告、[禁止] 擅自纳入。各产出 skill 的**证据类产物**由其各自提交并推送，不构成「超出本次产物」。集成验证证据在推送之后产出，SHALL 由后续证据提交入库。收口 SHALL NOT 以 change 的 in-progress 状态门控；HEAD 领先 origin/master 时 SHALL 推送 master。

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
