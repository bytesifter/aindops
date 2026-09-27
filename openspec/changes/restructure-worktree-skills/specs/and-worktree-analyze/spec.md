# Spec Delta

## Purpose

worktree 三模式（分析/清理/固化）的统一前置盘点入口：只读盘点当前应用的全部 worktree、会话与分支，按分类口径展示状态，产物经对话上下文传递给清理与固化 skill，不落盘。

## ADDED Requirements

### Requirement: 只读盘点当前应用

skill SHALL 只读盘点当前应用（调用会话的 projectID 所属项目）内的全部 worktree、会话与 feature 分支：worktree 清单经 `GET /api/worktree?projectID=<当前>`，会话清单经 `GET /api/session?project=<当前>`，分支清单经 `git for-each-ref` 限定 `refs/heads/feature/*`。本模式 SHALL NOT 删除、修改或创建任何对象。

#### Scenario: 盘点当前应用全部对象

- **WHEN** 调用者请求分析当前应用的 worktree 状态
- **THEN** skill SHALL 输出当前 projectID 下的全部 worktree、会话与 feature 分支清单，且 SHALL NOT 修改任何对象

#### Scenario: 数据源按 projectID 过滤

- **WHEN** skill 调用 opencode API 获取会话与 worktree 清单
- **THEN** SHALL 携带当前 projectID 过滤参数，SHALL NOT 无过滤地全量获取

### Requirement: 分类展示

skill SHALL 将盘点的对象按分类口径展示，每项标注其归属分类：**活跃可固化**（有会话关联且未超龄，可进入固化）、**超龄可清理**（feature 分支已合并 master 且任一相关对象超过不活跃阈值，可进入清理）、**游离态**（detached HEAD worktree，仅提示）、**无沙箱**（会话 location 不在 opencode worktree 根下，仅提示）、**非 feature 分支**（本地分支不以 `feature/` 为前缀，仅提示）。分类结果 SHALL 包含判定依据（各维度时间与阈值）。

#### Scenario: 输出分类清单与依据

- **WHEN** 调用者请求分析
- **THEN** skill SHALL 输出按分类分组的清单，每项含分类归属与判定依据（时间维度、阈值、已合并状态）

#### Scenario: 游离态与无沙箱仅提示

- **WHEN** 盘点结果含游离态 worktree 或无沙箱会话或非 feature 分支
- **THEN** skill SHALL 将其列入提示分类展示，SHALL NOT 将其标记为可清理或可固化

### Requirement: 产物不落盘

skill SHALL 将分类盘点结果仅输出到对话上下文，SHALL NOT 写入任何中间文件、临时 JSON 或磁盘产物；清理与固化 skill 通过调用者传递的上下文消费该结果。

#### Scenario: 分析产物仅经上下文传递

- **WHEN** skill 完成分类盘点
- **THEN** 结果 SHALL 只存在于对话上下文，SHALL NOT 在磁盘创建任何产物文件

#### Scenario: 清理与固化引用上下文结果

- **WHEN** 调用者在同一会话内随后调用清理或固化 skill
- **THEN** 该 skill SHALL 基于本次对话中的分类结果选择目标，SHALL NOT 依赖任何落盘文件
