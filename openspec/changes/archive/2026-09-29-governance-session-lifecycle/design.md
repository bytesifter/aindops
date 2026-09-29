# Design

## Context

项目治理（`project-governance-anchor`，未归档）以"会话存在即活跃"保护沙箱，无时间信号，空壳会话/闲置沙箱无限堆积。推演结论：会话对话内容对 git 不可见——git 状态（已合并+干净）只能证明代码工作完成，不能证明会话无新内容；会话生命周期须由最后活动时间驱动。本 change 引入**双信号模型**，动机见 proposal.md Why，需求见 spec。

## Goals / Non-Goals

**Goals:**
- 双信号驱动：代码对象（分支/worktree）由 git 状态驱动，会话对象由会话闲置时间驱动。
- 固化无条件：有可固化内容即固化（每次治理），不等过期/change 状态。
- 代码终端态直接清理：已合并+干净+change 非 in-progress（或孤儿已合并）→ 删分支+worktree，不等会话闲置。
- 会话闲置回收：`time_updated` 距今 > `session_idle_days`（默认 15）→ 删会话（工作已固化后）。
- 未合并对象：分支保留（待合并/进行中），沙箱会话按闲置回收（recycle）。
- 保留既有边界：master 执行入口、合并 feature→master 划出、git 拒绝即停、`-C` 锁定、报告落盘。

**Non-Goals:**
- 不做 feature→master 合并（审核能力，人守出口）。
- 不实现时间驱动自动触发（形态 A 会话内自主，B/C 后续演进）。
- 不做会话内容语义分析（闲置时间是"无新内容"的务实代理，不做 NLP 判断）。
- 不做跨项目治理。

## Decisions

### D1 双信号模型：git 管代码，闲置管会话

```
代码对象（分支/worktree）  <- git 状态驱动: 已合并 master + 工作区干净 = 终端态, 直接清
会话对象（对话, git 不可见） <- 闲置时间驱动: time_updated 距今 > session_idle_days = 过期, 回收
固化动作                  <- 无条件: 有可固化内容即固化, 不等过期
```

- **理由**：git 的 `dirty`/`merged`/`clean` 只能证明文件与提交层面的完成；会话里的讨论/决策/笔记是 git 完全不可见的，唯一可得的"没有新内容"代理是 `time_updated` 距今多久。二者信号源不同，必须分治。
- **备选**：统一用 git 状态（终态即全清含会话）——被否，会误删仍有对话价值的会话；统一用闲置时间——会推迟已终端态代码对象的清理。

### D2 session_idle_days 默认 15

`agents-defaults.yaml` §worktree_governance 新增 `session_idle_days: 15`。语义是**会话闲置阈值**（time_updated 距今），区别于已废弃的 worktree 年龄阈值（`inactive_threshold_days`）。skill 运行时读取，不内嵌常量。

- **理由**：用户明确"会话闲置 15 天回收"；默认值走权威源（§六.5 默认值分离）。

### D3 固化无条件

固化链（提交 → 游离态落分支 → 合并 master→feature 同步 → 推送）对任何有可固化内容的对象执行，每次治理都做，SHALL NOT 等待会话过期或 change 状态。游离态视为 feature 前置状态，落分支是核心动作。

- **理由**：防止会话工作只存在本地而丢失是治理的初衷，固化应尽早、无条件，而非等闲置后才保。
- **风险缓解**：commit message 自动生成后展示，可 `git commit --amend`；提交可 reflog 回退。

### D4 代码终端态直接清理

分支已合并 master + 工作区干净 + change 非 in-progress（或孤儿已合并）→ 删 worktree + 删分支。git 状态足以判定代码对象完成，SHALL NOT 因会话未闲置而推迟。脏则先固化（先固化后清理）。

- **理由**：用户确认"已合并 master + 干净 + change 非 in-progress 时四对象代码侧全部到达最终态"，无需会话闲置再等。
- **边界**：分支删除受 git 自然约束——被活跃会话 worktree checkout 的分支，需先删 worktree 才能删分支；治理执行顺序先删 worktree 再删分支即可，无需额外门控。

### D5 recycle 处置（未合并 → 回收沙箱会话，保留分支）

未合并分支：分支保留（in-progress → 迭代在飞；否则 pending_merge 待审核），其沙箱与会话按会话闲置判定回收。处置值增加 `recycle`（回收沙箱+会话，保留分支），与 `cleanup`（全删含分支）区分。

- **理由**：分支是 git 工作载体（保留），沙箱会话是可丢弃的过程产物（闲置即回收）；合并是审核能力（分支留给审核合并）。

### D6 孤儿分支按代码状态判定

孤儿（无 change）分支：已合并+干净 → 代码终端态删分支（已合并=完成）；未合并 → 保留待合并。会话无论孤儿与否，仍按闲置时间单独判定（git 不可见对话内容）。

- **理由**：用户确认孤儿无 change 可判时，"已合并=完成"对代码对象成立；但会话内容仍不可见，必须闲置确认。

### D7 存量处置

关闭 `project-governance-anchor`（complete 未归档，模型被本 change 取代，不归档其 spec delta）；其实现（引擎/SKILL/规范）由本 change 任务修订。主 specs 残留 `and-worktree-manage`、`and-stale-cleanup` 一并移除。

## Risks / Trade-offs

- [会话删除不可逆（对话历史丢失）] → 删除前保证代码工作已入 git + 闲置 15 天缓冲；治理报告先落盘。
- [time_updated 可靠性（API 精度/时区）] → 数据源已有该字段；阈值判定容错（缺失时间戳视为过期，由规范定义）。
- [固化无条件可能提交不完整工作] → commit message 自动生成 + 可 `amend`；提交可回退。
- [孤儿分支误删] → 已合并=master 有完整工作，删除不丢内容；未合并孤儿一律保留待合并。
- [recycle 与 cleanup 语义区分出错] → 处置值显式定义（recycle 保留分支 / cleanup 全删），SKILL 按值执行。

## Migration Plan

1. `agents-defaults.yaml` 新增 `session_idle_days: 15`；修订规范 `norms/AGENTS-worktree-governance.md`（双信号、会话闲置、代码终端态、固化无条件）。
2. `_shared/worktree_classify.py` 会话判定改 time_updated 阈值、处置增 `recycle`、代码终端态分治；`worktree_inventory.py`/`gate.py` 保持（数据已含 time_updated，门控不变）。
3. 修订 `skills/and-worktree-governance/SKILL.md` + references（双信号、recycle、报告含会话状态）。
4. 关闭 `project-governance-anchor` change 目录（不归档其 spec delta）。
5. 归档本 change（主 specs：governance 重定义 ADDED，manage/stale-cleanup REMOVED）。
6. 回滚：git revert 本 change 相关提交；固化可 reflog 回退。

## Open Questions

- 孤儿已合并分支的关联会话若存在且活跃（time_updated 新）——分支删（代码终端态）但会话保留（对话可能继续），下次治理再判。此细节不改 spec 行为边界，实现按双信号各自判定即可。
- 会话缺失 `time_updated`（旧会话/API 异常）——规范定义"视为过期或按孤儿"，可在实现后按实况迭代规范。
