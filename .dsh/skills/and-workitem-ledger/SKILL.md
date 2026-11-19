---
name: and-workitem-ledger
version: 0.1.0
description: "工作项台账（能力，治理线单写者）：把收口 / 治理过程中发现的 F 项与 D 项按「查重 → 登记 → 定级 → 派发 / 暂缓 → 关闭」写入 dev-notes/issues.md / backlog.md；评分按 AGENTS-priority §七 原子记法，关闭移入索引。供 and-feature-admit / and-env-tidy / and-feature-discard 共用，消除三处「顺手登记」的重复。反触发：准出 / 准入 / 看管 / 废弃的主流程编排（分别走 qualify / admit / tidy / discard）；代码修复；审计分级。"
metadata:
  requires:
    bins: [python]
---

# and-workitem-ledger 工作项台账（能力 · 治理线 · 单写者）

本 skill 是 **F/D 台账登记 / 定级 / 关闭的唯一能力**：读入「实施发现 + 待登记清单」，查重后写入 `dev-notes/issues.md` / `dev-notes/backlog.md`，按 `AGENTS-priority.md` §七 记分与档位，关闭时移入索引。它不做 gate，不修代码，不替代准出 / 准入 / 看管 / 废弃主流程。

**标准权威源**：`references/ledger-standards.md`（skill 内部唯一权威）；台账 schema 在 `dev-notes/issues.md` / `backlog.md` 文件头；定级判据在 `norms/AGENTS-priority.md`。
> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 目标（终态，AI 判定）

待登记项已逐条核对：已登记 / 合并 / 暂缓（复议点）/ 关闭；评分与档位写入台账；关闭依据与日期入索引；报告留痕。

## 执行入口

master worktree（单写者）；[禁止] 在 feature worktree 修改台账。`dispatch` 全程在 master worktree / master 分支执行（含建树动作）。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `register` | 能力 | 治理 | prepare | — | — | ledger, report |
| `grade` | 能力 | 治理 | assess | — | — | ledger |
| `close` | 能力 | 治理 | execute | — | — | ledger, report |
| `dispatch` | 流程 | 治理 | observe→assess→prepare→execute | 已派发并承接就绪 | 人工确认 | ledger, report |

## 入参

| 参数 | 含义 | 默认 |
|---|---|---|
| `mode` | `register` / `grade` / `close` / `dispatch` | `register` |
| `input` | 待登记清单（报告节 / JSON） | 无（须显式） |
| `ledger` | 目标台账 | `dev-notes/issues.md` 或 `dev-notes/backlog.md` |
| `change` | dispatch 专用：承接 change 名（kebab-case；worktree / 分支名由其派生） | dispatch 必填 |

## 安全红线

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- [禁止] 编造证据 / 分数 / 关闭依据；每条 [必须] 带来源。
- [禁止] `P0 + 暂缓`；`暂缓` [必须] 写可判定复议触发点。
- 本 skill 不做 gate、不修代码、不合并。
- **dispatch 纪律**：先锁定（写台账 → checker → 独立提交 → push）后建树；建树失败异常记账、台账行保留；[禁止] 在台账落库前建树。
- **并发写**（F-68 判据）：写前 `git pull --ff-only` 同步；写时整文件重写，[禁止] 行内拼接；提交前重读盘面复核，与内存版漂移即停交人。

## 义务

- **[义务]** 读入待登记清单，逐条查重（同证据 / 同影响面合并）。
- **[义务]** 按 `AGENTS-priority.md` §七 写「评分」列（`总分 [D1,D2,D3,D4,D5]`）与「优先级」列（P0/P1/P2）。
- **[义务]** 登记 / 更新状态 / 去向；当期不处置标 `暂缓` + 复议触发点。
- **[义务]** 关闭：移入索引，写关闭依据与日期；归档 change 时复核其派发项。
- **[义务]** 输出登记结果（编号 / 评分 / 档位 / 去向）供调用方报告留痕。
- **[义务] 落库**：每个写 mode（`register` / `grade` / `close` / `dispatch`）的写动作结束 [必须] 以独立提交结束——checker 双绿 → `git add dev-notes/issues.md dev-notes/backlog.md`（[禁止] `-A`）→ 提交 `docs(ledger): <mode> <编号…>` → 领先 `origin/master` 即 push。committer = skill 本身；判据 `references/ledger-standards.md` §九（粒度 / 幂等 / 三道并发防线 / 红树回退）。
- **[义务][dispatch]** 六步序列（判据 `references/ledger-standards.md` §八）：① 取数（`scripts/ledger.py dispatch-plan`，排序 / 在途对账 / 弃选理由）→ ② 候选呈现，**人确认是否开始**（门；全拒即结束，无台账写入）→ ③ 写台账 `已派发(<change>)`，「去向」记 `承接: <迭代>/<worktree>/<branch>` → ④ checker → 独立提交 `docs(ledger): dispatch <编号> → <change>` → push（**锁定成功判据 = 提交已推送**）→ ⑤ 建 worktree（`git worktree add .agents/worktrees/<change> -b feature/<change>`；失败异常记账，台账行保留）→ ⑥ 会话迁入新树，交回 `/openspec-propose` 立 change。
- **[义务][dispatch]** 机械校验先于写动作：`scripts/ledger.py dispatch-verify --change <change>` 须 ok（master 自检 + 三名一致）；终态复核加 `--require-worktree`。

## 停止（目标塌）

台账缺失 / 待登记清单不可读 / 编号冲突无法查重 / 台账 schema 非法 → 停，报告原因；[禁止] 猜编号、猜证据。

## 标准驱动

- 登记 / 定级 / 关闭 / 查重 / 索引 [必须] 运行时引用 `references/ledger-standards.md`。
- 定级判据 / 记法 / 保底 / 分带遵循 `./norms/AGENTS-priority.md` §四-§七。
- 台账 schema / 状态闭集遵循 `./dev-notes/issues.md` / `./dev-notes/backlog.md` 文件头。

## 反触发

- 准出 / 准入 / 看管 / 废弃主流程 → `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard`，不在本 skill。
- 代码修复 / 审计分级 → 不在本 skill。
- 普通文件编辑不触发。
- 已承接树内的开发（change 已派发、会话已迁入）→ 走 propose / apply-change，[禁止] 再跑 dispatch。
- change 工件的生成与实施 → `/openspec-propose` / `/openspec-apply-change`；dispatch 只负责「锁定 + 建树 + 迁入」。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责登记动作。
- 评分计算可调 `scripts/ledger.py`；判断仍归 AI / 调用方。

**最后更新**：2026-11-18
**版本**：0.2.0
