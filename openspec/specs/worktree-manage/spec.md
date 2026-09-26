# worktree-manage Specification

## Purpose
worktree 收尾管理 skill 的行为契约：在单个 worktree 作用域内，分析当前分支与主干差异并预判合并冲突（只读），以及交互式地落分支、合并主干、推送远端，防止 AI 会话工作只存在本地 worktree 而丢失。

## Requirements

### Requirement: 单 worktree 作用域限定

worktree 管理 skill SHALL 只处理当前 worktree 的工作区与当前 HEAD 状态，SHALL NOT 读取、修改或推送其他 worktree 的工作区内容与分支。skill SHALL 将当前 worktree 判定为调用时所在的工作目录。

#### Scenario: 只作用于当前 worktree

- **WHEN** 用户在 worktree A 中调用本 skill
- **THEN** skill 的分析、分支、合并、推送操作 SHALL 只作用于 worktree A，SHALL NOT 触碰其他 worktree

### Requirement: 差异分析与冲突预判（只读）

skill SHALL 提供只读能力：对比当前 worktree 的当前分支与主干分支（master）的差异，输出差异清单，并给出合并结论（可安全合并 / 有冲突 / 无法合并）。本能力 SHALL NOT 修改工作区、不创建分支、不执行合并。

#### Scenario: 输出差异与冲突结论

- **WHEN** 当前 worktree 有分支且与 master 存在差异
- **THEN** skill SHALL 输出差异清单（文件级）与合并结论（可安全合并 / 有冲突 / 无法合并）

#### Scenario: 游离态差异分析

- **WHEN** 当前 worktree 处于游离态（detached HEAD）
- **THEN** skill SHALL 报告当前为游离态、无可推分支，并按当前 HEAD 与 master 的差异输出结论，SHALL NOT 臆断分支名

### Requirement: 交互式分支名确认

在需要创建分支时（当前 worktree 游离态或调用者要求新分支），skill SHALL 基于当前会话内容总结生成 kebab-case 候选分支名，并展示给用户确认；SHALL NOT 在未获用户确认的情况下执行分支创建。已有分支的 worktree SHALL 跳过分支创建。

#### Scenario: 游离态落分支经人确认

- **WHEN** 当前 worktree 为游离态且调用者要求执行收尾
- **THEN** skill SHALL 生成候选分支名并询问用户确认，用户确认后 SHALL 基于当前 HEAD 执行 `git switch -c <候选名>`，未确认 SHALL 不执行

#### Scenario: 已有分支跳过创建

- **WHEN** 当前 worktree 已在分支上
- **THEN** skill SHALL 跳过分支创建，直接使用现有分支继续后续合并与推送

### Requirement: 合并主干到当前分支

skill SHALL 支持将主干分支（master）的最新代码合并到当前 worktree 的当前分支，方向为主干 → 当前分支。合并仅在用户确认后执行。合并产生冲突时 SHALL 报告冲突文件清单并停止，不自动解决冲突。

#### Scenario: 合并主干成功

- **WHEN** 用户确认合并且当前分支与 master 无冲突
- **THEN** skill SHALL 将 master 合并入当前分支并报告合并结果

#### Scenario: 合并冲突报告

- **WHEN** 合并 master 产生冲突
- **THEN** skill SHALL 报告冲突文件清单并停止，SHALL NOT 自动解决冲突

### Requirement: 推送远端

skill SHALL 支持将当前 worktree 的当前分支推送到远端（origin）。当前分支无远端跟踪时 SHALL 建立跟踪（`git push -u`）。推送仅在用户确认后执行。

#### Scenario: 首次推送建立跟踪

- **WHEN** 当前分支尚无远端跟踪且用户确认推送
- **THEN** skill SHALL 执行 `git push -u origin <当前分支>` 建立跟踪并推送

#### Scenario: 已有跟踪的推送

- **WHEN** 当前分支已有远端跟踪且用户确认推送
- **THEN** skill SHALL 执行普通推送并报告结果

### Requirement: 分支命名规范预留规范驱动接口

skill SHALL NOT 内置固定的分支命名规则常量。当前分支名由 AI 基于会话内容生成候选并经用户确认；skill 实现 SHALL 预留从规范体系（项目根 `AGENTS.md` 指向的 `AGENTS-*.md`）运行时抽取分支命名规则的接口，未来规范就绪后据此生成候选名。

#### Scenario: 未来规范驱动生成候选名

- **WHEN** 项目规范体系已定义分支命名规范
- **THEN** skill SHALL 按抽取的分支命名规则生成候选名，并经用户确认后使用
