# Spec Delta

## Purpose

worktree 三模式（分析/清理/固化）的固化环节：依赖 `and-worktree-analyze` 的分类结果，对目标 worktree 执行收尾固化链（提交 → 落分支 → 合并 master → 推送），合并 master 默认直接执行、仅在冲突时停下来探索，防止 AI 会话工作只存在本地 worktree 而丢失。

## ADDED Requirements

### Requirement: 依赖 analyze 前置盘点

skill SHALL 在固化前先加载 `and-worktree-analyze` 完成当前应用的全量盘点分类，基于其对话上下文中的分类结果确认目标 worktree 归属「活跃可固化」；调用者未先运行 analyze 时，skill SHALL 先执行 analyze 的盘点步骤（同一会话内），SHALL NOT 在无盘点结果的情况下直接执行固化。

#### Scenario: 已运行 analyze 后固化

- **WHEN** 调用者在本会话已运行 analyze 且目标 worktree 分类为「活跃可固化」
- **THEN** skill SHALL 基于该结果确认目标并进入固化流程

#### Scenario: 未运行 analyze 直接固化

- **WHEN** 调用者未先运行 analyze 即要求固化
- **THEN** skill SHALL 先执行盘点分类（复用 analyze 步骤），再进入固化流程，SHALL NOT 跳过盘点

### Requirement: 单 worktree 作用域限定

skill SHALL 只处理调用者指定的目标 worktree（默认当前工作目录，调用者可显式指定 analyze 分类结果中的其他活跃 worktree），SHALL NOT 读取、修改或推送其他 worktree 的工作区内容与分支。

#### Scenario: 只作用于目标 worktree

- **WHEN** 调用者指定某 worktree 为固化目标
- **THEN** skill 的提交、分支、合并、推送操作 SHALL 只作用于该 worktree，SHALL NOT 触碰其他 worktree

### Requirement: 提交未提交工作

skill SHALL 检查目标 worktree 工作区是否存在未提交改动；存在时 SHALL 基于当前会话内容总结生成 commit message（主题化一句话），展示给用户确认，确认后执行 `git add -A` 与 `git commit`。无未提交改动时 SHALL 报告并跳过提交。提交 SHALL NOT 在未获用户确认时执行。

#### Scenario: 有未提交改动经确认提交

- **WHEN** 目标 worktree 有未提交改动且用户确认提交
- **THEN** skill SHALL 生成 commit message、执行 `git add -A` + `git commit`，并报告提交 hash

#### Scenario: 无未提交改动

- **WHEN** 目标 worktree 工作区干净
- **THEN** skill SHALL 报告无未提交改动并跳过提交步骤

### Requirement: 落分支经用户确认

目标 worktree 处于游离态（detached HEAD）时，skill SHALL 基于当前会话内容总结生成 kebab-case 候选分支名并展示给用户确认，确认后基于当前 HEAD 执行 `git switch -c <候选名>`；已有分支的 worktree SHALL 跳过分支创建。分支创建 SHALL NOT 在未获用户确认时执行。

#### Scenario: 游离态落分支经人确认

- **WHEN** 目标 worktree 为游离态且调用者要求固化
- **THEN** skill SHALL 生成候选分支名并询问用户确认，确认后 SHALL 基于当前 HEAD 执行 `git switch -c <候选名>`，未确认 SHALL 不执行

#### Scenario: 已有分支跳过创建

- **WHEN** 目标 worktree 已在分支上
- **THEN** skill SHALL 跳过分支创建，直接使用现有分支继续合并与推送

### Requirement: 合并主干默认直接执行

skill SHALL 将主干分支（master）的最新代码合并到目标 worktree 的当前分支，方向为主干 → 当前分支。**默认直接执行**：先用 `git merge-tree master HEAD` 预判合并结果，无冲突时 SHALL 直接执行合并并报告结果，无需额外确认；合并产生冲突或预判异常时 SHALL 停下来，报告冲突文件清单、分析冲突并给出解决建议与具体方案，经用户确认后按其方案解决并重新合并，SHALL NOT 自动决定冲突解法。

#### Scenario: 预判无冲突直接合并

- **WHEN** `git merge-tree` 预判目标分支与 master 无冲突
- **THEN** skill SHALL 直接执行 `git merge master` 并报告合并结果，无需用户再次确认

#### Scenario: 合并冲突停下探索

- **WHEN** 合并 master 产生冲突
- **THEN** skill SHALL 停下并报告冲突文件清单，分析冲突、给出解决建议与具体方案，经用户确认后按其方案解决并重新合并，SHALL NOT 自动决定冲突解法

#### Scenario: 预判异常停下

- **WHEN** `git merge-tree` 命令自身报错（如引用不存在）
- **THEN** skill SHALL 停下并报告无法合并的原因，SHALL NOT 直接执行合并

### Requirement: 推送远端

skill SHALL 支持将目标 worktree 的当前分支推送到远端（origin）。当前分支无远端跟踪时 SHALL 建立跟踪（`git push -u origin <分支>`）；已有跟踪时 SHALL 执行普通推送。推送 SHALL 在用户确认后执行。

#### Scenario: 首次推送建立跟踪

- **WHEN** 当前分支尚无远端跟踪且用户确认推送
- **THEN** skill SHALL 执行 `git push -u origin <当前分支>` 建立跟踪并推送

#### Scenario: 已有跟踪的推送

- **WHEN** 当前分支已有远端跟踪且用户确认推送
- **THEN** skill SHALL 执行普通推送并报告结果

### Requirement: 固化收尾链

skill SHALL 按顺序执行完整固化链：提交未提交工作（如存在）→ 落分支（游离态经确认；已有分支跳过）→ 合并主干（默认直接执行，冲突才停下探索）→ 推送远端（确认后）。链中除「合并默认直接执行」外，其余写操作 SHALL 单独经用户确认，SHALL NOT 连续执行未确认的写操作。

#### Scenario: 完整固化链

- **WHEN** 调用者要求固化某目标 worktree 且其在分支上
- **THEN** skill SHALL 依次执行提交（如存在改动）→ 合并 master（预判无冲突直接执行）→ 推送远端（确认后）

#### Scenario: 游离态固化链

- **WHEN** 目标 worktree 为游离态且调用者要求固化
- **THEN** skill SHALL 先提交工作（基于当前游离 HEAD），再经确认基于当前 HEAD 落分支，之后合并与推送
