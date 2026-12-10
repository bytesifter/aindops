---
name: aind-workitem-dispatch
version: 0.4.5
description: "工作项批次派发（流程 · 治理线单写者 · 执行入口=master worktree）：取数（两本台账全量排序 + 在途从承接派生 + 弃选理由）→ 候选呈现、人确认选 N 条 → 写台账锁定 N 条（已派发 / 已立项 + 三段承接）→ checker → 独立提交推送 → 建一棵 worktree + feature 分支 → 会话迁入，交回 /openspec-propose 立本批 change。当需要从台账一次派发一批高价值项、把它们锁进同一迭代时使用。反触发：登记（走 aind-workitem-register）、定级（走 aind-workitem-grade）、关闭（走 aind-workitem-close / 归口 admit）、已承接树内的开发（走 propose / apply-change）。"
metadata:
  requires:
    bins: [python, git]
---

# aind-workitem-dispatch 工作项派发（流程 · 单写者）

本 skill 是**台账批次派发**的唯一入口：六步序列把**一批**开放项锁进同一迭代、同一工作树。它不登记、不定级、不关闭。

**执行入口**：**master worktree**（全程，含建树）；[禁止] 在 feature worktree 执行。
**标准权威源**：`./skills/aind-workitem-register/references/ledger-standards.md`（派发判据见 §八）。
**共享引擎**：`./skills/_shared/scripts/ledger/ledger.py`（`append` 唯一写入口 + `dispatch-plan` / `dispatch-verify` / `precommit`）。

## 执行入口

**master worktree**（全程，含建树）；[禁止] 在 feature worktree 执行。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `dispatch` | 流程 | 治理 | observe→assess→prepare→execute | 已派发并承接就绪 | 人工确认 | ledger, report |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `governance`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **Step 0（入口自查）**：确认执行入口 = master worktree（`git branch --show-current` 输出 `master`，PWD 与 `git rev-parse --show-toplevel` 一致）；不符即停。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `feat_dir` | 必填 | — | 文本 | skills/_shared/scripts/ledger/ledger.py --feat-dir | 停止并报原因 |
| `items` | 必填 | — | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --item | 停止并报原因 |
| `batch` | 可选 | 当天 `YYYY.MM.DD` | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `ledger` | 可选 | `dev-notes/issues.md` + `dev-notes/backlog.md` + `dev-notes/milestones.md`（T 册 `dev-notes/tasks.md` 不参与取数） | 编号 / 清单 | skills/_shared/scripts/ledger/ledger.py --ledger | 取声明默认 |

- `feat_dir`：批次主题名（kebab-case）——worktree / 分支 / 迭代目录名由它派生，**一次派发只有一个**
- `items`：本批台账编号清单（可跨 `issues.md` / `backlog.md`；条数由人挑，无硬上限）
- `batch`：批次日期（迭代目录前缀）
- `ledger`：目标台账（两本默认全读）

批次内每个编号各对应一个 change 名（取该行「去向」列的拟立名；无拟立名的编号不入批）。


## 安全红线（永久 · 不随档位放宽）

- **单写者**：只在 master worktree 写台账；[禁止] feature 侧直接改。
- **先锁定后建树**：append `dispatch` 事件（落盘即提交）→ `precommit` 复核 → push，**锁定成功判据 = 提交已推送**；[禁止] 在台账落库前建树。
- [禁止] 编造候选 / 弃选理由；[禁止] 自算承接三段（按 `batch` + `feat_dir` 派生，[禁止] 写占位值）。
- 建树失败 → 异常记账，台账行保留；[禁止] 回滚台账掩盖建树失败。
- 共享安全地板见 `./skills/_shared/references/safety-redlines.md`。

## 义务

- **[义务]** 表行插入 [禁止] 带前导 / 尾随空行、[禁止] 以「表尾 + 空行 + 标题」为插入锚；写入后 [必须] 跑 `check_issue_ledger` / `check_demand_backlog` 复核。
- **[义务]** 终态复核 [可] 在 **master 侧或目标树内**执行（双入口；结果带 `entry` 字段指明位置，[禁止] 以「树内跑不了」当作跳过复核的理由）。

- **[义务] 六步序列**（判据 `./skills/aind-workitem-register/references/ledger-standards.md` §八）：
  1. 取数（`ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md`，全量排序 / 在途从承接派生 / 弃选理由）；[必须] 先读 `assignment_state`：`stale` 行按 `stale_in_flight` 的 `recommendation` 处置（`close` → 交 `aind-workitem-close`；`redispatch` → 本 skill 派发），`legacy` 行走 `legacy_in_flight` 交人一次性收尾（判据指针 `./skills/aind-workitem-register/references/ledger-standards.md` §八.1，[禁止] 在本文件复述判据正文）；
  2. 候选呈现，**人确认要派哪些**（门；可挑任意 N 条，全拒即结束，无台账写入）；呈现 [必须] 同时给出 `parallel` 判定（`parallel_ok` / `conflict_hint` / `undeclared`）与冲突路径明细：有冲突时给「合批 / 拆批」建议，判定不阻断，人仍是唯一门；
  3. 写台账：**逐条**置 `已派发(<change_i>)`（需求侧 `已立项(<change_i>)`），「去向」记三段 `承接: <批次>-<feat_dir>/<feat_dir>/feature/<feat_dir>`（同一批次全部同值）；
  4. checker 双绿 → **一个**独立提交 `docs(ledger): dispatch <编号…> → <feat_dir>` → push；
  5. 建**一棵** worktree（`git worktree add .agents/worktrees/<feat_dir> -b feature/<feat_dir>`）；
  6. 会话迁入该树，交回 `/openspec-propose` 立本批 change（迭代页脚 `**change 清单**` 声明本批全部 change）。
- **[义务]** 机械校验先于写动作：`ledger.py dispatch-verify --feat-dir <feat_dir> --item <编号…> --ledger …` 须 ok（master 自检 + 三名一致 + 条目命中）；终态复核加 `--require-worktree`。
- **[义务] 落库**：判据 `./skills/aind-workitem-register/references/ledger-standards.md` §九-§十（append `dispatch` 事件即提交 / 投影对拍复核 / 红即停）。
- **[义务]** 报告留痕（候选 / 确认的 N 条 / 锁定 / 建树 / 迁入）。

## 停止（目标塌）

非 master / 台账缺失 / 候选不可得 / 人全拒 / 提交未推送 / 建树失败（记账后停）/ 条目在台账无命中 / 承接含占位值 → 停，报告原因。

## 标准驱动

- 派发六步、取数判据、失败矩阵、承接格式、落库 [必须] 引用 `./skills/aind-workitem-register/references/ledger-standards.md`。
- 取数判据消费 `./norms/flow/AGENTS-priority.md` §五-§六；数值取 `agents-defaults.yaml` `priority` 段。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 脚本（实现体）

| 位置 | 作用 |
|------|------|
| `./skills/_shared/scripts/ledger/ledger.py` | `append`（dispatch 事件落盘即提交）/ `dispatch-plan`（两本台账取数 / 在途派生）/ `dispatch-verify`（三名 + 条目校验）/ `precommit`（投影对拍 + 结构断言） |

## 反触发

- 登记 → `aind-workitem-register`；定级 → `aind-workitem-grade`；关闭 → `aind-workitem-close`。
- 已承接树内的开发（change 已派发、会话已迁入）→ 走 propose / apply-change，[禁止] 再跑 dispatch。
- change 工件的生成与实施 → `/openspec-propose` / `/openspec-apply-change`；dispatch 只负责「锁定 + 建树 + 迁入」。

## 与共享模块的协作边界

- 台账结构与格式由 `check_issue_ledger.py` / `check_demand_backlog.py` 守卫；本 skill 只负责派发动作。
- 标准由 `aind-workitem-register` 承载，本 skill 只引用、不复制。
