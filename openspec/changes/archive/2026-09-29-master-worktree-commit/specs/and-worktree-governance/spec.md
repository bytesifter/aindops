# Spec Delta

## ADDED Requirements

### Requirement: master 工作区提交

治理 skill SHALL 对 master worktree 工作区执行提交逻辑：当 master 工作区存在未提交改动时，若满足全部条件——项目级无 in-progress change（inventory.changes 中不存在 status=in-progress）、存在可关联的终结 change 锚点（inventory.changes 中存在 complete/archived 状态）——SHALL 执行提交链：先落盘治理报告，再 `git -C <master worktree> add -A` 提交 master 分支，随后 push origin master。commit message SHALL 基于关联的终结 change 主题生成。任一条件不满足时 SHALL NOT 提交：有 in-progress change 视为迭代在飞不收口；无可关联 change 锚点视为无业务上下文，治理 SHALL NOT 臆断提交 master。master worktree 目录本身仍保持自保护（执行入口，永不清理）。

#### Scenario: master 脏且无进行中 change 且有锚点

- **WHEN** master 工作区有未提交改动，且项目级无 in-progress change，且存在 complete/archived 的 change
- **THEN** skill SHALL 先落盘治理报告，再 `git add -A` + commit 到 master（message 引用关联 change 主题），随后 push origin master

#### Scenario: 有 in-progress change 不收口

- **WHEN** master 工作区脏但项目存在任一 in-progress change
- **THEN** skill SHALL 保留 master 工作区不提交，报告「迭代在飞，master 不收口」

#### Scenario: 无可关联 change 锚点不提交

- **WHEN** master 工作区脏且无 in-progress change，但不存在 complete/archived 的 change
- **THEN** skill SHALL NOT 提交，报告「无 change 锚点，不臆断提交 master」

#### Scenario: 治理报告随提交入库

- **WHEN** master 提交链执行且治理报告已先落盘
- **THEN** 治理报告 SHALL 随本次提交进入版本库，作为版本化治理证据留存

### Requirement: master 工作区提交的推送边界

治理 skill SHALL 对 master 工作区提交执行 push origin master（与固化链推送逻辑一致）。master 分支推送失败（远端拒绝/网络错误）SHALL 停下报告，进入停止纪律处理，SHALL NOT 静默忽略或强制推送。

#### Scenario: 推送失败即停

- **WHEN** master 提交后 `git push origin master` 失败
- **THEN** skill SHALL 停下报告推送失败，进入异常处理，SHALL NOT 使用 `--force` 重推

## MODIFIED Requirements

### Requirement: master worktree 执行入口

治理 skill SHALL 仅当当前会话 checkout 在 master 分支时执行；非 master 会话 SHALL 拒绝并说明。清理类操作在 master worktree 执行，固化类操作经 `git -C <目标目录>` 定向。master worktree 工作区默认 SHALL NOT 被修改，唯一例外是「master 工作区提交」需求定义的提交链（先落盘报告 → add -A → commit → push），该例外 SHALL 仅在 master 工作区脏且满足提交条件时触发。master worktree 目录自身始终自保护，SHALL NOT 被清理。

#### Scenario: 在 master worktree 中执行

- **WHEN** 当前会话 checkout 在 master 分支
- **THEN** 门禁通过，SHALL 执行完整治理流程

#### Scenario: 非 master 会话被拒

- **WHEN** 当前会话不在 master 分支（feature 或游离态）
- **THEN** skill SHALL 拒绝执行并说明原因

#### Scenario: master 工作区提交为唯一修改例外

- **WHEN** master 工作区脏且满足「master 工作区提交」需求的条件
- **THEN** skill SHALL 通过提交链修改 master 工作区（提交代码），master worktree 目录自身仍自保护不被清理
