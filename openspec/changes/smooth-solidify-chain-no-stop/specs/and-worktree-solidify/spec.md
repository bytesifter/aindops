# Spec Delta

## MODIFIED Requirements

### Requirement: 提交未提交工作

skill SHALL 检查目标 worktree 工作区是否存在未提交改动；存在时 SHALL 基于当前会话内容总结生成 commit message（主题化一句话），**直接执行** `git add -A` 与 `git commit` 并报告提交 hash，SHALL NOT 因等待确认而停顿；无未提交改动时 SHALL 报告并跳过提交。commit message 执行后 SHALL 展示给用户，用户不满意可 `git commit --amend` 事后修改。

#### Scenario: 有未提交改动默认提交

- **WHEN** 目标 worktree 有未提交改动且固化链开始执行
- **THEN** skill SHALL 生成 commit message、直接执行 `git add -A` + `git commit`，报告提交 hash，不等待确认

#### Scenario: 无未提交改动

- **WHEN** 目标 worktree 工作区干净
- **THEN** skill SHALL 报告无未提交改动并跳过提交步骤，继续后续链

### Requirement: 落分支默认执行

目标 worktree 处于游离态（detached HEAD）时，skill SHALL 基于当前会话内容按分支名规则生成 kebab-case 候选分支名，**直接执行** `git switch -c <候选名>` 并报告分支名；已有分支的 worktree SHALL 跳过分支创建，直接使用现有分支。分支名执行后 SHALL 展示给用户，不满意可 `git branch -m` 事后修改。分支创建 SHALL NOT 因等待确认而停顿。

#### Scenario: 游离态自动落分支

- **WHEN** 目标 worktree 为游离态且固化链开始执行
- **THEN** skill SHALL 生成候选分支名并直接基于当前 HEAD 执行 `git switch -c <候选名>`，报告结果，不等待确认

#### Scenario: 已有分支跳过创建

- **WHEN** 目标 worktree 已在分支上
- **THEN** skill SHALL 跳过分支创建，直接使用现有分支继续合并与推送

### Requirement: 推送远端默认执行

skill SHALL 将目标 worktree 的当前分支推送到远端（origin）。当前分支无远端跟踪时 SHALL 直接执行 `git push -u origin <分支>` 建立跟踪；已有跟踪时 SHALL 直接执行普通推送。推送 SHALL 默认执行、不因等待确认而停顿；推送失败（如远端拒绝）SHALL 停下并报告原因。推送对象为 `feature/*` 短分支，不触碰 master。

#### Scenario: 首次推送建立跟踪（默认执行）

- **WHEN** 当前分支尚无远端跟踪且固化链执行到推送
- **THEN** skill SHALL 直接执行 `git push -u origin <当前分支>` 建立跟踪并推送，不等待确认

#### Scenario: 已有跟踪的推送（默认执行）

- **WHEN** 当前分支已有远端跟踪且固化链执行到推送
- **THEN** skill SHALL 直接执行普通推送并报告结果，不等待确认

#### Scenario: 推送失败停下

- **WHEN** 推送命令失败（如远端拒绝、网络错误）
- **THEN** skill SHALL 停下并报告失败原因，SHALL NOT 静默忽略

### Requirement: 固化收尾链（无异常不停止）

skill SHALL 按顺序连续执行完整固化链：提交未提交工作（有改动则默认执行，无改动跳过）→ 落分支（游离态默认执行，已有分支跳过）→ 合并主干（默认直接执行，冲突/报错才停下）→ 推送远端（默认执行）。**无异常时 SHALL NOT 停顿等待确认**，连续执行至链尾并汇总报告。仅以下情形 SHALL 停下：`git merge-tree` 预判冲突、合并产生冲突、任何 git 命令失败、调用者显式中断。停止后 SHALL 报告已完成的链步骤与异常原因。

#### Scenario: 完整固化链连续执行

- **WHEN** 调用者要求固化某目标 worktree，且链中各步无异常
- **THEN** skill SHALL 依次执行提交（如有改动）→ 落分支（如游离态）→ 合并 master → 推送远端，全程不停顿，最后汇总报告全部结果

#### Scenario: 合并冲突停下

- **WHEN** 合并 master 产生冲突
- **THEN** skill SHALL 停下并报告冲突文件清单，分析冲突、给出解决建议与具体方案，经用户确认后按其方案解决并重新合并，SHALL NOT 自动决定冲突解法

#### Scenario: 命令失败停下

- **WHEN** 链中某 git 命令失败（commit/merge/push 任一报错）
- **THEN** skill SHALL 停下并报告失败步骤与原因，SHALL NOT 跳过失败步骤继续

#### Scenario: 游离态固化链连续执行

- **WHEN** 目标 worktree 为游离态且调用者要求固化
- **THEN** skill SHALL 先默认提交工作（基于当前游离 HEAD），再默认基于当前 HEAD 落分支，之后连续合并与推送，不停顿
