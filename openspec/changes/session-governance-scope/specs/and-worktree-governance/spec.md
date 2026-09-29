# Spec Delta

## ADDED Requirements

### Requirement: 纯会话治理范畴

治理 skill SHALL 将无独立 worktree/分支处置归属的会话作为一等治理对象纳入会话闲置驱动判定。master worktree 上的非当前会话（`location.directory` 指向 master worktree 且非执行入口会话）与游离会话（`location.directory` 为空，或不属于任何 git worktree）SHALL 按会话闲置时间处置：闲置超 `session_idle_days` 回收（仅删除会话记录，不删除任何 worktree/分支），活跃保留。master worktree 对象 SHALL 保持自保护（执行入口，永不删除），但其上的非当前会话 SHALL NOT 因该对象保护被连带豁免。执行治理的当前会话 SHALL 无条件保留（会话 id 级保护），即使闲置超阈值 SHALL NOT 删除。

#### Scenario: master 非当前会话纳入治理

- **WHEN** 项目存在指向 master worktree 的历史会话（非当前会话）且闲置超阈值
- **THEN** skill SHALL 回收该会话（仅删除会话记录，不删除 master worktree 或任何分支），报告「master 会话过期回收」

#### Scenario: 游离会话纳入治理

- **WHEN** 项目存在 directory 为空或不属于任何 git worktree 的会话且闲置超阈值
- **THEN** skill SHALL 回收该会话，报告「游离会话过期回收」

#### Scenario: 当前会话无条件保留

- **WHEN** 执行治理的当前会话闲置超阈值
- **THEN** skill SHALL 无条件保留该会话（会话 id 级保护），报告「执行入口会话，保留」

#### Scenario: master 非当前活跃会话保留

- **WHEN** 指向 master worktree 的非当前会话在闲置阈值内
- **THEN** skill SHALL 保留该会话，报告「会话活跃，可能产生新内容」

## MODIFIED Requirements

### Requirement: 会话闲置回收

治理 skill SHALL 对会话 `time_updated` 距今超过 `session_idle_days`（默认 15，可配置）的过期会话执行回收：其关联代码工作已固化后，SHALL 删除会话；活跃会话（阈值内）SHALL 保留（可能产生 git 不可见的新内容）。会话删除不可逆，删除前 SHALL 保证代码工作已入 git。「先固化后回收」前提仅适用于回收会删除代码载体（worktree/分支）的场景；纯会话回收（仅删除会话记录，不删除任何 worktree/分支）无代码损失，SHALL 豁免该前提，直接按闲置时间回收。

#### Scenario: 过期会话回收

- **WHEN** 会话闲置超阈值，且其代码工作已固化（或为纯会话回收，无代码载体被删除）
- **THEN** skill SHALL 删除该会话，报告「会话过期回收」

#### Scenario: 活跃会话保留

- **WHEN** 会话 `time_updated` 在阈值内
- **THEN** skill SHALL 保留会话与其沙箱，报告「会话活跃，可能产生新内容」
