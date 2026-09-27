# Spec Delta

## ADDED Requirements

### Requirement: 推送状态分析

skill 的分析模式 SHALL 对比当前分支与远端（origin）的关系，输出领先 / 落后 / 未跟踪状态。本项 SHALL 在只读分析中一并输出，与 master 差异维度并列，不修改任何状态。

#### Scenario: 输出与 origin 关系

- **WHEN** 当前 worktree 有分支且存在远端 origin
- **THEN** skill SHALL 输出当前分支相对 origin 的关系（领先 N / 落后 M / 未跟踪）

#### Scenario: 无远端跟踪

- **WHEN** 当前分支尚无远端跟踪
- **THEN** skill SHALL 报告"未跟踪"，作为提交前判断是否需 `push -u` 的依据

### Requirement: 提交未提交工作

skill 的提交模式 SHALL 检查当前 worktree 工作区是否存在未提交改动；存在时 SHALL 基于当前会话内容总结生成 commit message（kebab-case / 主题化），展示给用户确认，确认后执行 `git add -A` 与 `git commit`。无未提交改动时 SHALL 报告并跳过提交。提交 SHALL NOT 在未获用户确认时执行。

#### Scenario: 有未提交改动经确认提交

- **WHEN** 当前 worktree 有未提交改动且用户确认提交
- **THEN** skill SHALL 生成 commit message、执行 `git add -A` + `git commit`，并报告提交 hash

#### Scenario: 无未提交改动

- **WHEN** 当前 worktree 工作区干净
- **THEN** skill SHALL 报告无未提交改动并跳过提交步骤

### Requirement: 提交模式收尾链

skill 的提交模式 SHALL 按顺序执行完整收尾链：提交未提交工作（如存在）→ 落分支（游离态时经确认基于当前 HEAD `git switch -c`；已有分支跳过）→ 合并主干 → 推送远端。链中每个写操作 SHALL 单独经用户确认，SHALL NOT 连续执行未确认的写操作。模式 3（独立收尾）SHALL 并入本模式，无独立收尾模式。

#### Scenario: 完整收尾链

- **WHEN** 调用者要求执行提交模式且当前 worktree 在分支上
- **THEN** skill SHALL 依次执行提交（如存在改动）→ 合并 master → 推送远端，每步确认

#### Scenario: 游离态落分支在提交后

- **WHEN** 当前 worktree 为游离态且调用提交模式
- **THEN** skill SHALL 先提交工作（基于当前游离 HEAD），再经确认基于当前 HEAD 落分支，之后合并与推送

## MODIFIED Requirements

### Requirement: 差异分析与冲突预判（只读）

skill SHALL 提供只读的**分析模式**（默认模式）：对比当前 worktree 的当前分支与主干分支（master）的差异，输出差异清单与合并结论（可安全合并 / 有冲突 / 无法合并），并对比当前分支与远端 origin 的关系（领先/落后/未跟踪）。本模式 SHALL NOT 修改工作区、不创建分支、不执行合并、不提交。

#### Scenario: 输出差异与冲突结论

- **WHEN** 当前 worktree 有分支且与 master 存在差异
- **THEN** skill SHALL 输出差异清单（文件级）、合并结论（可安全合并 / 有冲突 / 无法合并）与 origin 关系

#### Scenario: 游离态差异分析

- **WHEN** 当前 worktree 处于游离态（detached HEAD）
- **THEN** skill SHALL 报告当前为游离态、无可推分支，并按当前 HEAD 与 master 的差异输出结论，SHALL NOT 臆断分支名

### Requirement: 合并主干到当前分支

skill SHALL 支持将主干分支（master）的最新代码合并到当前 worktree 的当前分支，方向为主干 → 当前分支，作为**提交模式收尾链**的一环（提交 → 落分支 → 合并 → 推送）。合并仅在用户确认后执行。合并产生冲突时 SHALL 停下来，分析冲突文件并**给出解决建议与具体解决方案**，展示给用户确认，确认后按其解决并重新合并；SHALL NOT 自动决定冲突解法。

#### Scenario: 合并主干成功

- **WHEN** 用户确认合并且当前分支与 master 无冲突
- **THEN** skill SHALL 将 master 合并入当前分支并报告合并结果

#### Scenario: 合并冲突报告

- **WHEN** 合并 master 产生冲突
- **THEN** skill SHALL 报告冲突文件清单并停止，SHALL NOT 自动解决冲突

#### Scenario: 合并冲突给出解决方案

- **WHEN** 合并 master 产生冲突且用户要求解决指引
- **THEN** skill SHALL 报告冲突文件清单、分析冲突并给出解决建议与具体方案，经用户确认后按方案解决并重新合并，SHALL NOT 自行决定冲突解法
