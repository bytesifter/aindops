# Spec Delta

## Purpose

worktree 三模式（分析/清理/固化）的清理环节：依赖 `and-worktree-analyze` 的分类结果，对当前应用中「已合并 master 且超龄」的 feature 分支做确认后级联清理（worktree → 分支 → 会话），各时间维度独立判定、各自超龄即提示。

## ADDED Requirements

### Requirement: 依赖 analyze 前置盘点

skill SHALL 在清理前先加载 `and-worktree-analyze` 完成当前应用的全量盘点分类，基于其对话上下文中的分类结果选择清理目标；调用者未先运行 analyze 时，skill SHALL 先执行 analyze 的盘点步骤（同一会话内），SHALL NOT 在无盘点结果的情况下自行臆断候选。

#### Scenario: 已运行 analyze 后清理

- **WHEN** 调用者在本会话已运行 analyze 且分类结果含「超龄可清理」项
- **THEN** skill SHALL 基于该结果列出清理候选并请求确认

#### Scenario: 未运行 analyze 直接清理

- **WHEN** 调用者未先运行 analyze 即要求清理
- **THEN** skill SHALL 先执行盘点分类（复用 analyze 步骤），再进入清理流程，SHALL NOT 跳过盘点

### Requirement: 当前应用范围限定与自保护

skill SHALL 只处理当前应用（当前 projectID）内的会话、worktree 与分支，SHALL NOT 处理其他应用对象。skill SHALL 将当前会话及其 worktree 从清理候选中硬性排除，即使其满足全部条件。

#### Scenario: 仅清理当前应用

- **WHEN** skill 执行清理
- **THEN** 只处理当前 projectID 下的对象，其他应用的对象 SHALL NOT 被列出或删除

#### Scenario: 当前会话自保护

- **WHEN** 当前会话或其 worktree 满足清理条件
- **THEN** skill SHALL 将其标记为「当前会话（自保护）」并从候选排除，SHALL NOT 删除

### Requirement: 候选判定——feature 分支已合并 master

skill SHALL 仅将 `refs/heads/feature/*` 类型分支及其关联 worktree 与会话纳入清理候选；候选分支 SHALL 已合并到 master（分支 HEAD 为 master 的祖先，`git merge-base --is-ancestor` 判定）。游离态（detached HEAD）worktree、`master` 分支与非 `feature/*` 前缀分支 SHALL NOT 纳入清理候选，仅提示不清理。

#### Scenario: feature 分支已合并纳入候选

- **WHEN** 某 `feature/*` 分支的 HEAD 是 master 的祖先
- **THEN** 该分支及其 check out 它的 worktree、关联会话 SHALL 纳入清理候选

#### Scenario: 非 feature 分支排除

- **WHEN** 某分支不以 `feature/` 为前缀
- **THEN** 该分支及其关联对象 SHALL NOT 纳入清理候选

#### Scenario: 游离态 worktree 排除

- **WHEN** 某 worktree 处于游离态（detached HEAD，无分支归属）
- **THEN** 该 worktree SHALL NOT 纳入清理候选，SHALL 仅在分析报告中提示

### Requirement: 候选判定——各时间维度独立超龄

skill SHALL 对候选三元组的三个时间维度——会话 `time.updated`、分支 `committerdate`、worktree `reflog` 最后时间——**各自独立**判定是否距今超过不活跃阈值（默认 15 天，调用者可参数覆盖）；任一维度超龄即提示该维度为可清理，并标注其余维度状态。清理执行时 SHALL 仅针对已确认的目标对象，不做「三者同时满足」的强约束。

#### Scenario: 任一维度超龄即提示

- **WHEN** 候选三元组中会话 `time.updated` 距今超过阈值（分支或 worktree 未超龄）
- **THEN** skill SHALL 提示该会话维度可清理，并标注分支与 worktree 维度的剩余时间状态

#### Scenario: 阈值参数覆盖

- **WHEN** 调用者显式指定天数（如「清理 30 天前的」）
- **THEN** skill SHALL 以调用者指定值为阈值判定各维度

### Requirement: 清理模式（确认后级联）

skill SHALL 在用户确认后按固定顺序清理每个候选：先 `git worktree remove <目录>`（释放分支），再 `git branch -d <分支>`，最后 `opencode session delete <id>`。每个写操作 SHALL 单独经用户确认，SHALL NOT 连续执行未确认的写操作；`git branch -d` 失败（分支未完全合并）时 SHALL 停下报告，SHALL NOT 使用 `-D` 强制删除；候选 worktree 工作区脏（有未提交改动）时 SHALL 停下，指引调用者先固化或明确丢弃后再继续。

#### Scenario: 完整级联清理

- **WHEN** 候选为已合并 feature 分支且用户确认清理
- **THEN** skill SHALL 依次执行 `git worktree remove`、`git branch -d`、`opencode session delete`，每步单独确认

#### Scenario: 分支删除失败停止

- **WHEN** `git branch -d` 因分支未完全合并而失败
- **THEN** skill SHALL 停下并报告失败原因，SHALL NOT 使用 `-D` 强制删除，遗留对象 SHALL 保持原状等待用户决策

#### Scenario: 脏 worktree 先固化后清理

- **WHEN** 候选 worktree 工作区有未提交改动
- **THEN** skill SHALL 停下并指引调用者先运行 `and-worktree-solidify` 固化，或明确决定丢弃后再继续清理，SHALL NOT 自行丢弃或提交
