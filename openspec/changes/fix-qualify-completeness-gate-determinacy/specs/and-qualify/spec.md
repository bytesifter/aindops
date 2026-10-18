# Spec Delta

## MODIFIED Requirements

### Requirement: 执行上下文门禁

`and-qualify` 的执行入口为**当前会话所在的 worktree（非 master）**——`feature/<change>` 分支或游离态（`detached`）均可；操作对象为**当前 worktree**。当前会话位于 master worktree 时 SHALL 拒绝执行并报告，SHALL NOT 产生写操作。游离态下，固化第一步 SHALL 落 `feature/<change>` 分支后再提交与验证。固化归属决策（分支状态 × 会话归属）的唯一权威见 `dev-notes/requirements/restructure-ops-skills/README.md` R7。

#### Scenario: master worktree 拒绝

- **WHEN** 在 master worktree 的会话中调用 and-qualify
- **THEN** skill SHALL 停下并报告「验证须在非 master worktree 执行」，不执行后续步骤

#### Scenario: feature worktree 放行

- **WHEN** 在当前会话的 feature worktree（`feature/<change>`）中调用 and-qualify
- **THEN** skill SHALL 继续执行验证流程

#### Scenario: 当前会话游离态落分支后放行

- **WHEN** 在当前会话所在的游离态 worktree（`detached`，有本次开发改动）中调用 and-qualify
- **THEN** skill SHALL 先落 `feature/<change>` 分支，再继续固化与验证流程

#### Scenario: 游离态未跟踪改动不得静默放行

- **WHEN** 在当前会话所在的游离态 worktree 调用 and-qualify，且门禁的确定口径无法解析出该 worktree 实际携带的 changes（例如 change 目录处于未跟踪状态）
- **THEN** skill SHALL 判「不可判定」、列出该 worktree 实际携带的 changes 并交人判，SHALL NOT 以空集通过完整性前置门禁
