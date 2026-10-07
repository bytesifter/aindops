# Spec Delta

## REMOVED Requirements

### Requirement: master 收口提交（M 链）

**Reason**: 旧口径（master 有改动且无 in-progress change 锚点即整体提交）与 skill 策略层（收口仅限本次运行产物、超范围停下）冲突，是 master 脏「双权威、相反动作」的根源，导致分类与集成互相矛盾、脏 master 无人认领。
**Migration**: 由「master 收口提交（本次产物限定）」替代——收口范围限定本次运行产物，超范围改动停下报告，不再以 in-progress 状态门控。

## ADDED Requirements

### Requirement: master 收口提交（本次产物限定）

`and-admit` SHALL 在 feature→master 合并与 change 归档完成后，对 master 工作区执行收口提交（M 链）。master 工作区脏的处置动作唯一归 `and-admit`：[必须] 收口提交范围限定**本次运行产物**（归档产物 + 集成报告），[禁止] 以 `git add -A` 扫描全工作区；出现超出本次产物的改动（master 历史滞留 / 他人改动）→ SHALL 停下报告、[禁止] 擅自纳入。收口 SHALL NOT 以 change 的 in-progress 状态门控；HEAD 领先 origin/master 时 SHALL 推送 master。

#### Scenario: 归档后按本次产物收口

- **WHEN** 合并与归档完成且 master 工作区的改动仅限本次运行产物
- **THEN** skill SHALL 提交本次运行产物，并在 HEAD 领先 origin/master 时推送 master

#### Scenario: 超出本次产物停下

- **WHEN** master 工作区含非本次运行产物的改动（历史滞留 / 他人改动）
- **THEN** skill SHALL 停下报告该改动，SHALL NOT 将其纳入本次收口

#### Scenario: in-progress change 不阻断收口

- **WHEN** master 上存在 in-progress change
- **THEN** skill SHALL NOT 因该状态阻断收口
