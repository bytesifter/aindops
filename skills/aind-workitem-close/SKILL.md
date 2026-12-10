---
name: aind-workitem-close
version: 0.4.3
description: "工作项台账关闭（能力 · 治理线单写者 · 执行入口=master worktree）：单件 / 手工通道——把指定条目移入索引段，写关闭依据与日期；批量归口在 aind-feature-admit 归档阶段（按承接反查、幂等执行），本 skill 供无承接行的手工关闭与单件补关。写动作以独立提交结束。当需要手工关闭某条台账项、或补齐单件关闭时使用。反触发：登记（走 aind-workitem-register）、定级（走 aind-workitem-grade）、派发（走 aind-workitem-dispatch）、批次关闭（走 aind-feature-admit）、准出 / 准入 / 看管 / 废弃主流程（走 aind-feature-qualify / aind-feature-admit / aind-env-tidy / aind-feature-discard）。"
metadata:
  requires:
    bins: [python, git]
---

# aind-workitem-close 台账关闭（能力 · 单写者）

本 skill 是台账关闭的**单件 / 手工通道**：关闭指定编号并移入索引、写依据与日期。**批量关闭的归口 = `aind-feature-admit`**（归档后按承接反查、幂等执行）；本 skill 供无承接行的手工关闭与单件补关。它不登记、不定级、不派发。

**执行入口**：**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。
**标准权威源**：`./skills/aind-workitem-register/references/ledger-standards.md`（台账操作唯一权威）。
**共享引擎**：`./skills/_shared/scripts/ledger/ledger.py`（`append` 唯一写入口 + `precommit` 落库前置校验，含投影对拍）。

## 执行入口

**master worktree**（单写者）；[禁止] 在 feature worktree 修改台账。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `close` | 能力 | 治理 | execute | — | — | ledger, report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `ledger` | 可选 | `dev-notes/issues.md` / `dev-notes/backlog.md` / `dev-notes/milestones.md` / `dev-notes/tasks.md` | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --ledger | 取声明默认 |
| `id` | 必填 | — | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --item | 停止并报原因 |
| `change` | 必填 | — | 路径 | skills/_shared/scripts/ledger/ledger.py --change | 停止并报原因 |

- `ledger`：目标台账
- `id`：要关闭的编号
- `change`：关闭依据（change 名 / commit）


## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- [禁止] 编造关闭依据；关闭 [必须] 带 change / commit / 报告指针。
- 关闭不是 gate：本 skill 不判质量、不合并。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`。

## 义务

- **[义务]** 表行插入 [禁止] 带前导 / 尾随空行、[禁止] 以「表尾 + 空行 + 标题」为插入锚；写入后 [必须] 跑 `check_issue_ledger` / `check_demand_backlog` 复核。

- **[义务]** 关闭：移入「已交付 / 已拒绝（索引）」段，写关闭依据与日期；编号不复用。
- **[义务]** 批次关闭 [禁止] 在本 skill 逐条堆叠——承接行存在时归 `aind-feature-admit` 归档阶段批量执行；本 skill 只在无承接行或单件补关时使用。
- **[义务]** 输出关闭结果（编号 / 依据 / 日期）供调用方报告留痕。
- **[义务] 落库**：写动作 [必须] 经 `ledger.py append` 落 `close` 事件（payload = 一句话 / 关闭依据 / 关闭日，映射见 `./skills/aind-workitem-register/references/ledger-standards.md` §十）——落盘即自动提交（committer = ledger CLI）→ `precommit` 复核 → 领先 `origin/master` 即 push；[禁止] 直接编辑投影 md。

## 停止（目标塌）

台账缺失 / 编号不存在 / 关闭依据不可读 → 停、报告；[禁止] 无依据关闭。

## 标准驱动

- 关闭 / 索引 / 归档复核 [必须] 引用 `./skills/aind-workitem-register/references/ledger-standards.md`。
- 台账 schema / 状态闭集遵循 `./dev-notes/issues.md` / `./dev-notes/backlog.md` 文件头。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/ledger/ledger.py` | `append`（唯一写入口：close 事件落盘即提交）/ `precommit`（落库前置校验：投影对拍 + 两个台账 checker） |

## 反触发

- 登记 → `aind-workitem-register`；定级 → `aind-workitem-grade`；派发 → `aind-workitem-dispatch`。
- 准出 / 准入 / 看管 / 废弃主流程 → `aind-feature-qualify` / `aind-feature-admit` / `aind-env-tidy` / `aind-feature-discard`。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责关闭动作。
- 标准由 `aind-workitem-register` 承载，本 skill 只引用、不复制。
