---
name: and-workitem-dispatch
version: 0.3.0
description: "工作项派发（流程 · 治理线单写者 · 执行入口=master worktree）：取数（开放集排序 + 在途对账 + 弃选理由）→ 候选呈现、人确认 → 写台账锁定（已派发 / 已立项 + 承接三名）→ checker → 独立提交推送 → 建 worktree + feature 分支 → 会话迁入，交回 /openspec-propose 立 change。当需要从台账派发下一批高价值可并行项、建立承接树时使用。反触发：登记（走 and-workitem-register）、定级（走 and-workitem-grade）、关闭（走 and-workitem-close）、已承接树内的开发（走 propose / apply-change）。"
metadata:
  requires:
    bins: [python, git]
---

# and-workitem-dispatch 工作项派发（流程 · 单写者）

本 skill 是**台账派发**的唯一入口：六步序列把开放项锁定到承接对象并建树。它不登记、不定级、不关闭。

**执行入口**：**master worktree**（全程，含建树）；[禁止] 在 feature worktree 执行。
**标准权威源**：`../and-workitem-register/references/ledger-standards.md`（派发判据见 §八）。
**共享引擎**：`../_shared/scripts/ledger/ledger.py`（`dispatch-plan` / `dispatch-verify` / `precommit`）。

## 执行入口

**master worktree**（全程，含建树）；[禁止] 在 feature worktree 执行。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `dispatch` | 流程 | 治理 | observe→assess→prepare→execute | 已派发并承接就绪 | 人工确认 | ledger, report |

## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `change` | 承接 change 名（kebab-case；worktree / 分支名由其派生） | 必填 |
| `ledger` | 目标台账 | `dev-notes/issues.md` 或 `dev-notes/backlog.md` |
| `in_flight` | 在途编号清单（逗号分隔或 JSON 文件路径） | 无（缺数据按 `unobserved:<原因>` 降级） |

## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- **先锁定后建树**：写台账 → checker → 独立提交 → push，**锁定成功判据 = 提交已推送**；[禁止] 在台账落库前建树。
- [禁止] 编造候选 / 弃选理由；[禁止] 自算承接三名（按 change 名派生）。
- 建树失败 → 异常记账，台账行保留；[禁止] 回滚台账掩盖建树失败。
- 共享安全地板见 `../_shared/references/safety-redlines.md`。

## 义务

- **[义务] 六步序列**（判据 `../and-workitem-register/references/ledger-standards.md` §八）：
  1. 取数（`ledger.py dispatch-plan`，排序 / 在途对账 / 弃选理由）；
  2. 候选呈现，**人确认是否开始**（门；全拒即结束，无台账写入）；
  3. 写台账 `已派发(<change>)`（需求侧 `已立项(<change>)`），「去向」记 `承接: <迭代>/<worktree>/<branch>`；
  4. checker → 独立提交 `docs(ledger): dispatch <编号> → <change>` → push；
  5. 建 worktree（`git worktree add .agents/worktrees/<change> -b feature/<change>`）；
  6. 会话迁入新树，交回 `/openspec-propose` 立 change。
- **[义务]** 机械校验先于写动作：`ledger.py dispatch-verify --change <change>` 须 ok（master 自检 + 三名一致）；终态复核加 `--require-worktree`。
- **[义务] 落库**：判据 §九（粒度 / 幂等 / 三道并发防线 / 红树回退）。
- **[义务]** 报告留痕（候选 / 确认 / 锁定 / 建树 / 迁入）。

## 停止（目标塌）

非 master / 台账缺失 / 候选不可得 / 人全拒 / 提交未推送 / 建树失败（记账后停）/ git 写失败 → 停，报告原因。

## 标准驱动

- 派发六步、取数判据、失败矩阵、承接格式、落库 [必须] 引用 `../and-workitem-register/references/ledger-standards.md`。
- 取数判据消费 `./norms/AGENTS-priority.md` §五-§六；数值取 `agents-defaults.yaml` `priority` 段。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `../_shared/scripts/ledger/ledger.py` | `dispatch-plan`（取数）/ `dispatch-verify`（三名校验）/ `precommit`（落库前置） |

## 反触发

- 登记 → `and-workitem-register`；定级 → `and-workitem-grade`；关闭 → `and-workitem-close`。
- 已承接树内的开发（change 已派发、会话已迁入）→ 走 propose / apply-change，[禁止] 再跑 dispatch。
- change 工件的生成与实施 → `/openspec-propose` / `/openspec-apply-change`；dispatch 只负责「锁定 + 建树 + 迁入」。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责派发动作。
- 标准由 `and-workitem-register` 承载，本 skill 只引用、不复制。
