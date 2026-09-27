# Design

## Context

现状：opencode 只开放原子清理能力（`session delete` / `worktree remove` / `session list` 等），没有老化筛选与级联清理编排；会话关闭后 worktree 与 feature 分支残留堆积（当前仓库 9 个会话 worktree、7 个游离态、`opencode.db` 1.78 GB）。现有 `and-worktree-manage` 只做单 worktree 收尾（提交→落分支→合并→推送），反触发明确排除「跨 worktree 批量操作」与「worktree 删除」。本 skill 与其互补。动机详见 proposal.md - Why。

探索阶段已实测验证的 opencode server API 契约：

```
GET  /api/session?project=<id>&limit=&cursor=   会话清单（含 location.directory、time.updated）
DELETE /api/session/{sessionID}                  删会话及子会话（204）
GET  /api/worktree?projectID=<id>               项目已保存 worktree 清单（含 strategy）
DELETE /api/worktree  body:{projectID,directory,force}  按记录的 strategy 删除（含 forceRequired 错误语义）
GET  /api/vcs/status /branch /base /diff        只读 VCS 信息（无分支删除端点）
```

关键事实：`session.list` 返回的 `location.directory` 直接给出会话工作目录，是会话→worktree 映射的权威来源；`worktree.list` 返回的 inventory 带 `strategy`（如 `git`），`worktree.remove` 只删除已保存的 worktree。

## Goals / Non-Goals

**Goals:**
- 在当前应用的 master 工作区上，安全地筛选并清理「feature 类型、已合并、三种时间维度同时超过阈值」的会话/分支/worktree 三元组
- 分析模式只读盘点并输出候选清单与附注；清理模式确认后级联执行
- 与 `and-worktree-manage` 反触发互补，无职责重叠

**Non-Goals:**
- 不清理游离态 worktree（无 feature 分支归属）、非 `feature/*` 分支、`master` 分支
- 不自动清理无沙箱会话（location 不在 opencode worktree 根下），只进分析报告
- 不提供 `force` / `-D` 强制删除路径
- 不做提交、合并、推送（那是 `and-worktree-manage` 的职责）
- 不触碰 opencode.db 本身（会话删除即其数据清理；VACUUM 属 opencode 内部事务）

## Decisions

**D1 门禁：`git symbolic-ref --short HEAD == master`**
清理模式强制门禁，分析模式放宽（只读）。理由：master 是「已合并」判定的权威基准，且 master worktree 工作区状态可预期；游离态/功能分支上的工作区状态不可靠。备选（允许任何分支执行）被否：会让「合并到 master」的判定基准漂移。

**D2 当前应用限定：全程携带 projectID 过滤**
会话清单用 `GET /api/session?project=<当前会话 projectID>`，worktree 清单用 `GET /api/worktree?projectID=<当前>`。git 命令天然限定当前仓库（`git worktree list` 只列当前仓库 worktree）。备选（全量拉取后本地过滤）被否：API 原生支持 project 过滤，语义更干净且减少数据量。实测确认两个端点均支持 project/projectID 参数。

**D3 三个独立时间源（实测可行）**
| 维度 | 数据源 | 实测命令/字段 |
|------|--------|--------------|
| 会话 | API `session.time.updated` | `GET /api/session?project=...` |
| 分支 | git `committerdate` | `git for-each-ref --format='%(committerdate:iso)' refs/heads/feature/*` |
| worktree | git reflog 最后时间 | `git -C <dir> reflog -1 --format=%cd` |
三者互不依赖，取「同时超过阈值」可显著降低误删概率。备选（单一维度判定）被否：用户明确要求三种同时满足；实测三个数据源均稳定可用（含游离态 worktree 的 reflog）。

**D4 候选主键：feature 分支为锚，worktree/会话为附属**
候选集合以 `refs/heads/feature/*` 分支为锚：分支 → 由 `git worktree list` 找出 check out 它的 worktree → 由 worktree 目录匹配 `session.location.directory` 找到关联会话。游离态 worktree 无分支锚，天然排除。备选（以 worktree 为锚）被否：会纳入游离态残留，与「只清 feature 分支」冲突。

**D5 清理顺序硬约束：worktree → branch → session**
`git worktree remove`（释放分支）→ `git branch -d`（被 checkout 的分支才能删）→ `opencode session delete`。顺序颠倒会因「分支被 worktree checkout」报错。每个写操作单独确认（对齐 `and-worktree-manage` 的交互式确认纪律）。

**D6 会话→worktree 映射：`location.directory` 精确匹配 worktree 目录**
一个会话可能对应一个 worktree 目录（`session.location.directory` 与 `worktree.list` 的 directory 完全一致）。映射不上（location 在普通目录）→ 无沙箱会话，只进报告。备选（按 projectID 宽泛关联）被否：无法唯一确定会话与 worktree 的归属。

**D7 阈值参数化：默认 15 天，调用者覆盖**
n 天作为 skill 调用参数，缺省 15。与规范体系「默认值分离」哲学一致：可迭代默认值不写死在规范，skill 的 references 或调用参数承载。备选（硬编码进 spec）被否：spec 描述行为契约，默认值属于可迭代实现细节。

## Risks / Trade-offs

- [会话删除不可逆] → 级联顺序把 `session delete` 放最后；每个写操作单独确认；清理前分析模式必须已跑过并展示清单
- [误判「已合并」]（本地 master 落后于远端）→ 以本地 master 为基准，分支删除用 `git branch -d`（安全删除，未完全合并自动失败），失败即停，不用 `-D`
- [`worktree.remove` 仅对 opencode 保存过的 worktree 有效] → 以 `worktree.list` 返回的 inventory 为准，不在 inventory 的目录不删
- [opencode API 版本漂移] → skill 记录所用端点与实测版本；API 调用失败时回退到等价 CLI（`opencode session list/delete`）并报告
- [会话与 worktree 映射缺失导致漏清] → 无沙箱会话只进报告不清理，属设计内保守行为，不算缺陷
- [跨平台路径差异] → 目录判断用规范路径解析，不依赖平台特定的路径分隔符假设；Windows 下路径以 `\` 展示但比较前统一归一化

## Open Questions

无。探索阶段已与用户确认全部决策（门禁、feature 分支限定、15 天阈值、三种同时满足、当前应用限定、无沙箱只报告、自保护）。
