# Design

## Context

见 `proposal.md` - Why。设计侧三件事实：

1. 取数所需的全部数据已有现成只读引擎：台账开放集（本 skill 解析）、在途集（`worktree_inventory.py` / `dsh_sessions.py`）、文件面交集（`worktree_branch_changes.py` 分支改动路径 × 台账「证据」列的 `path:line` 指针）；取数判据（`priority.pick_n` / `bands.p0_min` / 保底）已由 `AGENTS-priority.md` §五-§六 立法，`agents-defaults.yaml` 供数。dispatch 是消费方，不新立法。
2. `AGENTS-openspec.md` §六 三段式迁移检查规定：专属 worktree 存在 → propose 迁入；不存在 → propose 新建。dispatch 建树后，后续 propose 自然命中原地继续，无需改 §六。
3. 单写者红线（只在 master 写台账）已有立法；dispatch 全程在 master worktree 执行，建树动作发生在锁定**之后**，不违反红线。

## Goals / Non-Goals

**Goals：**

- 「派发」从契约步骤名变成有门、有终态、可机械复核的流程 mode；
- 承接事实可复核：台账行 / worktree / 分支 / 提交四方一致；
- 取数结果可复算：同输入同候选，弃选理由逐条留痕。

**Non-Goals：**

- 不做受理 / 合并 / 复发语义（D-15，留 v2）；
- 不改 `AGENTS-openspec.md` §六、`loops.md` / `objects.md`、`AGENTS-priority.md`；
- 不把 register / grade / close 的提交义务并入本 change（归 `commit-ledger-writes`，本 change 只立 dispatch 自己的提交标杆）。

## Decisions

### D1 select 并入 dispatch，单 mode（用户裁决 2026-11-18）

「选」不是独立需求，是「派」的前半段；拆两个 mode 会把人工确认点悬在两 mode 之间。备选「独立只读 `select` mode」被否：取数结果没有独立消费场景，候选表不被确认就毫无意义。

### D2 dispatch 类型 = 流程，不是能力

有人工确认门 + 终态 + 停止纪律，满足 `mode-schema.md` §二 flow 判据：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|---|---|---|---|---|---|---|
| `dispatch` | 流程 | 治理 | observe→assess→prepare→execute | 已派发并承接就绪（提交已推送 + 树已建 + 会话已迁入） | 人工确认 | ledger, report |

### D3 锁定先于建树（用户裁决 2026-11-18）

worktree / branch 名按幂等键（`AGENTS-openspec.md` §六：worktree 名 = change 名，分支 = `feature/<change>`）从 change 名**派生**，先写进台账不是编造。反过来先建树后写台账，写失败会留无记录孤儿树。失败矩阵：

| 步骤 | 失败处置 |
|---|---|
| 3 写台账 / 4 提交推送 | 停；回退本次改动，台账不落半截状态 |
| 5 建树 | 停；异常记账，**台账行保留**（名字确定性派生，排除障碍后重试）；确要放弃由 master 侧追加更正行 |
| 6 迁入 | 停；树与台账均完好，仅会话未迁，重入即可 |

### D4 机械核心下沉 ledger.py，AI 只做两件事

`ledger.py` 新增：`parse_open_rows()`（复用两个 checker 的解析逻辑，单一实现）、`plan_dispatch()`（排序 + `priority` 消费 + 在途 / 文件面对账输入装配 + 弃选理由字段）、`verify_dispatch_targets()`（master 自检 + 三名一致 + worktree 存在）。AI 只做：候选表的人读呈现与理由补全、台账行的实际编辑。判据仍归 AI / 调用方（沿 skill 既有分工）。

### D5 承接记录落在「去向」列，不改列 schema

状态闭集不动（`已派发(<change>)` / `已立项(<change>)` 仍合法，现有正则 `已派发\([^)]+\)` 直接过）。「去向」列追加约定格式 `承接: <迭代>/<worktree>/<branch>`。checker 断言：状态为 `已派发` / `已立项` 的行，「去向」须含 `承接:`；存量 F-08 / F-09 两行随本轮迁移为新格式（迁移属台账数据修订，由本 change 的 apply 一并完成并留痕）。

### D6 建树用 git 原生命令，不走 create_worktree 工具

dispatch 是流程 mode，建树 = `git worktree add <路径> -b feature/<change>`（路径 `.agents/worktrees/<change>`），随后 AI 自迁会话。工具（DSH `create_worktree`）以会话当前目录解析基准，从 master 树调用才正确；流程里显式写 git 命令 + 前置条件（当前在 master），不依赖宿主工具可用性。

## Risks / Trade-offs

- [取数与人工判断冲突（分数高但用户不选）] → 门就是干这个的：确认时可选任意候选或全拒；全拒 = 无台账写入、报告结束。
- [在途集不可得（宿主会话目录缺失）] → `data_plane` 三态：`unobserved:<原因>` 时对账降级为「在途未知」标注，候选仍出，理由列注明；[禁止] 把缺数据读成「无在途」。
- [并发 dispatch（两个 master 会话同时派发）] → 锁定提交是串行化点：写前 `git pull --ff-only`，提交前复核台账 mtime / 内容，冲突即停交人（与 `commit-ledger-writes` 共用判据）。
- [checker 断言收紧导致历史报告不可复算] → 断言只约束台账现状，不回溯历史报告；报告随归档冻结原则不变。

## 验证面

`test_workitem_ledger.py`（新函数单测）→ `check_issue_ledger.py` / `check_demand_backlog.py`（新断言 + 存量迁移后双绿）→ `check_norms.py <仓库根>` → `local_copy_sync.py` + `check_skill_copy_sync.py` → 全仓 `git grep "承接:" dev-notes` 与台账现状一致。
