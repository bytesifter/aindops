---
name: aind-workitem-grade
version: 0.3.3
description: "工作项台账定级（能力 · 治理线单写者 · 执行入口=master worktree）：按 norms/flow/AGENTS-priority.md §七 原子记法为台账行写入「评分」列（总分 [D1..D5]）与「优先级」列（P0/P1/P2），带证据与档位依据，写动作以独立提交结束。当需要对已登记项打分、定档、复评时使用。反触发：登记（走 aind-workitem-register）、关闭（走 aind-workitem-close）、派发（走 aind-workitem-dispatch）、准出 / 准入 / 看管 / 废弃主流程（走 aind-feature-qualify / aind-feature-admit / aind-env-tidy / aind-feature-discard）。"
metadata:
  requires:
    bins: [python, git]
---

# aind-workitem-grade 台账定级（能力 · 单写者）

本 skill 是**台账定级**的唯一入口：按五维标签与档位规则写评分 / 优先级；不登记、不关闭、不派发。

**执行入口**：**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。
**标准权威源**：`./skills/aind-workitem-register/references/ledger-standards.md`（台账操作唯一权威；承载者 `aind-workitem-register`）。
**共享引擎**：`./skills/_shared/scripts/ledger/ledger.py`（`score` 计算总分与档位；`append` 落 `grade` 事件）。

## 执行入口

**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `grade` | 能力 | 治理 | assess | — | — | ledger |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `ledger` | 可选 | `dev-notes/issues.md` / `dev-notes/backlog.md` / `dev-notes/milestones.md` / `dev-notes/tasks.md` | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --ledger | 取声明默认 |
| `id` | 必填 | — | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --item | 停止并报原因 |

- `ledger`：目标台账（T 册 `dev-notes/tasks.md` 不适用——T 无评分列、不参与定级与派发；选中即停并提示改走 `aind-workitem-close` / `aind-workitem-register`）
- `id`：要定级的编号


## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- [禁止] 编造评分 / 档位依据；每条 [必须] 带五维证据。
- [禁止] `P0 + 暂缓`；`暂缓` [必须] 写可判定复议触发点。
- 定级不是门禁：分数只用于排序与取数，不参与准出 / 准入。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`。

## 义务

- **[义务]** 按 `AGENTS-priority.md` §七 写「评分」列（`总分 [D1,D2,D3,D4,D5]`）与「优先级」列（P0/P1/P2）；档位语义见 §四-§六。
- **[义务]** 每条标签带证据（D1 影响 / D2 频率 / D3 不可逆 / D4 杠杆 / D5 成本），[禁止] 只写等级不写依据。
- **[义务] 落库**：写动作 [必须] 经 `ledger.py append` 落 `grade` 事件（payload = 变更列：评分 / 优先级，映射见 `./skills/aind-workitem-register/references/ledger-standards.md` §十）——落盘即自动提交（committer = ledger CLI）→ `precommit` 复核 → 领先 `origin/master` 即 push；[禁止] 直接编辑投影 md。
- **[义务]** 输出定级结果（编号 / 评分 / 档位）供调用方报告留痕。

## 停止（目标塌）

台账缺失 / 编号不存在 / 证据不足 → 停、报告；[禁止] 猜分数、猜档位。

## 标准驱动

- 定级判据 / 记法 / 保底 / 分带 [必须] 遵循 `./norms/flow/AGENTS-priority.md` §四-§七。
- 台账 schema / 状态闭集 / 落库判据 [必须] 引用 `./skills/aind-workitem-register/references/ledger-standards.md`。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/ledger/ledger.py` | `score`（五维标签 → 总分 / 档位）/ `append`（grade 事件落盘即提交） |

## 反触发

- 登记 → `aind-workitem-register`；关闭 → `aind-workitem-close`；派发 → `aind-workitem-dispatch`。
- 准出 / 准入 / 看管 / 废弃主流程 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责定级动作。
- 标准由 `aind-workitem-register` 承载，本 skill 只引用、不复制。
