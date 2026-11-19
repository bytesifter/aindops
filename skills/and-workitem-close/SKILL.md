---
name: and-workitem-close
version: 0.3.0
description: "工作项台账关闭（能力 · 治理线单写者 · 执行入口=master worktree）：把已交付 / 已拒绝的条目移入索引段，写关闭依据与日期；归档 change 时复核其派发项已关闭；写动作以独立提交结束。当需要关闭台账项、做归档复核时使用。反触发：登记（走 and-workitem-register）、定级（走 and-workitem-grade）、派发（走 and-workitem-dispatch）、准出 / 准入 / 看管 / 废弃主流程（走 and-feature-qualify / and-feature-admit / and-env-tidy / and-feature-discard）。"
metadata:
  requires:
    bins: [python, git]
---

# and-workitem-close 台账关闭（能力 · 单写者）

本 skill 是**台账关闭**的唯一入口：关闭并移入索引、写依据与日期；归档 change 时复核其派发项。它不登记、不定级、不派发。

**执行入口**：**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。
**标准权威源**：`../and-workitem-register/references/ledger-standards.md`（台账操作唯一权威）。
**共享引擎**：`../_shared/scripts/ledger/ledger.py`（`precommit` 落库前置校验）。

## 执行入口

**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `close` | 能力 | 治理 | execute | — | — | ledger, report |

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `ledger` | 目标台账 | `dev-notes/issues.md` 或 `dev-notes/backlog.md` |
| `id` | 要关闭的编号 | 无（须显式） |
| `change` | 关闭依据（change 名 / commit） | 无（须显式） |

## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- [禁止] 编造关闭依据；关闭 [必须] 带 change / commit / 报告指针。
- 关闭不是 gate：本 skill 不判质量、不合并。
- 共享安全地板见 `../_shared/references/safety-redlines.md`。

## 义务

- **[义务]** 关闭：移入「已交付 / 已拒绝（索引）」段，写关闭依据与日期；编号不复用。
- **[义务]** 归档 change 时复核其**派发项**已关闭；未关闭 → 逐条列出去向，[禁止] 静默丢。
- **[义务]** 输出关闭结果（编号 / 依据 / 日期）供调用方报告留痕。
- **[义务] 落库**：写动作结束 [必须] 以独立提交结束——checker 双绿 → `git add dev-notes/issues.md dev-notes/backlog.md`（[禁止] `-A`）→ 提交 `docs(ledger): close <编号…>` → 领先 `origin/master` 即 push。判据 `../and-workitem-register/references/ledger-standards.md` §九。

## 停止（目标塌）

台账缺失 / 编号不存在 / 关闭依据不可读 → 停、报告；[禁止] 无依据关闭。

## 标准驱动

- 关闭 / 索引 / 归档复核 [必须] 引用 `../and-workitem-register/references/ledger-standards.md`。
- 台账 schema / 状态闭集遵循 `./dev-notes/issues.md` / `./dev-notes/backlog.md` 文件头。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `../_shared/scripts/ledger/ledger.py` | `precommit`（落库前置校验：两个台账 checker） |

## 反触发

- 登记 → `and-workitem-register`；定级 → `and-workitem-grade`；派发 → `and-workitem-dispatch`。
- 准出 / 准入 / 看管 / 废弃主流程 → `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责关闭动作。
- 标准由 `and-workitem-register` 承载，本 skill 只引用、不复制。
