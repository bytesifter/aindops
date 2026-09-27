# stale-cleanup Specification

## Purpose

老化清理 skill 的行为契约：在当前应用的 master 工作区上，对满足「feature 类型分支、已合并到 master、会话/分支/worktree 三种不活跃时间维度同时超过阈值」的会话、分支与 worktree 三元组做只读盘点与确认后级联清理，防止 opencode 会话残留堆积。

## Requirements

### Requirement: master 工作区执行门禁

skill SHALL 校验调用时当前会话的工作目录处于 master 分支（`git symbolic-ref --short HEAD` 解析为 `master`）。清理模式在门禁不通过时 SHALL 拒绝执行并说明原因；分析模式在门禁不通过时 SHALL 仅允许只读分析，SHALL NOT 执行任何删除。

#### Scenario: 在 master worktree 中调用

- **WHEN** 当前会话的工作目录 checkout 在 master 分支
- **THEN** skill 门禁通过，SHALL 允许执行分析模式与清理模式

#### Scenario: 在非 master worktree 中请求清理

- **WHEN** 当前会话的工作目录不在 master 分支（如游离态或其他分支）且调用者要求清理
- **THEN** skill SHALL 拒绝执行清理模式并说明原因（需在 master worktree 的会话中执行）

#### Scenario: 在非 master worktree 中请求分析

- **WHEN** 当前会话的工作目录不在 master 分支且调用者要求分析
- **THEN** skill SHALL 允许执行只读分析并提示门禁限制，SHALL NOT 执行任何删除

### Requirement: 当前应用范围限定

skill SHALL 只处理当前应用（调用会话的 projectID 所属项目）内的会话与 worktree：会话清单以当前 projectID 过滤（`GET /api/session?project=<当前>`），worktree 清单以当前 projectID 查询（`GET /api/worktree?projectID=<当前>`），git 操作天然限定于当前仓库。skill SHALL NOT 处理其他应用（其他 projectID）的会话、worktree 或分支。

#### Scenario: 仅盘点当前应用

- **WHEN** skill 盘点会话与 worktree
- **THEN** 只纳入当前 projectID 下的会话与 worktree，其他应用的对象 SHALL NOT 被列出或删除

#### Scenario: 数据源按 projectID 过滤

- **WHEN** skill 调用 opencode API 获取会话与 worktree 清单
- **THEN** SHALL 携带当前 projectID 过滤参数，SHALL NOT 无过滤地全量获取

### Requirement: 自保护

skill SHALL 将当前会话及其 worktree 从清理候选中硬性排除，即使其满足全部老化条件；SHALL NOT 删除正在执行本 skill 的会话或其工作目录。

#### Scenario: 当前会话满足条件但不清理

- **WHEN** 当前会话及其 worktree 满足全部候选判定条件
- **THEN** skill SHALL 将其标记为「当前会话（自保护）」并从清理候选排除，SHALL NOT 删除

### Requirement: 候选判定——feature 分支且已合并到 master

skill SHALL 仅将 `refs/heads/feature/*` 类型分支及其关联 worktree 与会话纳入清理候选；候选分支 SHALL 已合并到 master（分支 HEAD 为 master 的祖先，`git merge-base --is-ancestor` 判定）。游离态（detached HEAD）worktree、`master` 分支与非 `feature/*` 前缀分支 SHALL NOT 纳入清理候选。

#### Scenario: feature 分支已合并纳入候选

- **WHEN** 某 `feature/*` 分支的 HEAD 是 master 的祖先
- **THEN** 该分支及其 check out 它的 worktree、关联会话 SHALL 纳入候选判定

#### Scenario: 非 feature 分支排除

- **WHEN** 某分支不以 `feature/` 为前缀（如 `validate-article-source-registry`）
- **THEN** 该分支及其关联对象 SHALL NOT 纳入清理候选

#### Scenario: 游离态 worktree 排除

- **WHEN** 某 worktree 处于游离态（detached HEAD，无分支归属）
- **THEN** 该 worktree SHALL NOT 纳入清理候选，SHALL 列入分析报告附注供参考

### Requirement: 候选判定——三种不活跃时间维度同时满足

skill SHALL 仅在会话 `time.updated`、分支 `committerdate`、worktree `reflog` 最后时间三者均距今超过不活跃阈值时，才将对应三元组纳入清理候选；阈值默认 15 天，可由调用者参数覆盖。任一维度未超过阈值 SHALL 排除该候选。

#### Scenario: 三种维度同时超阈值

- **WHEN** 关联会话 `time.updated`、分支 `committerdate`、worktree `reflog` 最后时间均距今超过阈值
- **THEN** 该会话/分支/worktree 三元组 SHALL 纳入清理候选

#### Scenario: 任一维度未超阈值

- **WHEN** 会话、分支、worktree 三个时间维度中至少一个距今未超过阈值
- **THEN** 该三元组 SHALL 排除出清理候选，且 SHALL 在分析报告中说明未满足的维度

### Requirement: 分析模式（只读，默认）

skill SHALL 提供只读分析模式（默认模式）：盘点当前应用内所有会话、`feature/*` 分支与 worktree，输出满足老化条件的候选三元组清单（含各维度时间与未满足项）；并附注参考信息——无沙箱会话（location 不在 opencode worktree 根下）、游离态 worktree 残留、非 feature 分支。本模式 SHALL NOT 删除或修改任何对象。

#### Scenario: 输出候选清单与附注

- **WHEN** 调用者请求分析
- **THEN** skill SHALL 输出候选三元组清单（含判定依据）与三类附注（无沙箱会话 / 游离态残留 / 非 feature 分支），且 SHALL NOT 修改任何对象

#### Scenario: 无候选时报告

- **WHEN** 当前应用内没有任何满足全部条件的候选三元组
- **THEN** skill SHALL 报告「无候选」，SHALL 仍输出附注信息，SHALL NOT 执行任何删除

### Requirement: 清理模式（确认后级联）

skill SHALL 在用户确认后按固定顺序清理每个候选三元组：先 `git worktree remove <目录>`（释放分支），再 `git branch -d <分支>`（游离态 worktree 无分支则跳过该步），最后 `opencode session delete <id>`。每个写操作 SHALL 单独经用户确认，SHALL NOT 连续执行未确认的写操作；`git branch -d` 失败（分支未完全合并到 master）时 SHALL 停下报告，SHALL NOT 使用 `-D` 强制删除。

#### Scenario: 完整级联清理

- **WHEN** 候选三元组含已合并 feature 分支且用户确认清理
- **THEN** skill SHALL 依次执行 `git worktree remove`、`git branch -d`、`opencode session delete`，每步单独确认

#### Scenario: 游离态 worktree 跳过分支步

- **WHEN** 候选 worktree 无分支归属（游离态不在清理范围，仅当调用者显式纳入时）
- **THEN** skill SHALL 跳过 `git branch -d`，直接执行 worktree 删除与会话删除

#### Scenario: 分支删除失败停止

- **WHEN** `git branch -d` 因分支未完全合并而失败
- **THEN** skill SHALL 停下并报告失败原因，SHALL NOT 使用 `-D` 强制删除，遗留的 worktree 与会话 SHALL 保持原状等待用户决策
