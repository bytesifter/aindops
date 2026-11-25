# 并行判据实跑样例（change add-dispatch-parallel-criteria 任务 5.2）

- 采集时间：2026-11-24 14:47（+08:00）
- 命令：`ledger.py dispatch-plan --ledger dev-notes/issues.md --ledger dev-notes/backlog.md --ledger dev-notes/milestones.md --root .`
- 原始输出：`parallel-sample.json`（同目录）

## 结论

| 项 | 值 | 说明 |
|---|---|---|
| 活批次 | 3（`entry-contract-convergence` / `reclaim-chain-closure` / `workitem-object-model`） | 已合并 / 已回收 / 历史承接的批次按「树不在现场」「`承接: 历史…`」两条规则排除，不再进入判定 |
| `batch_conflicts` | **0** | 三批互不相交——本轮人工分析结论（三批零交集可并行）由引擎复算确认 |
| `suggestion` | `conflict_hint` | 候选侧仍有真实信号：33 条候选 × 在途批次的文件级冲突（如 F-108 与 `norms/AGENTS-docs.md`、D-23 与 `deploy/deploy.sh`、F-118 与 `skills/_shared/worktree_inventory.py`） |
| 声明面生效 | 是 | `workitem-object-model` 批次来源为 `declared`（读 change 工件 `## 触碰路径`）；另两批为 `derived` |

## 与任务原文的偏差（如实记录）

任务 5.2 原写「`suggestion == parallel_ok` 且 `conflicts` 为空」。实跑表明该期望不成立且不应成立：`suggestion` 的语义是「**候选**与在途批次是否抢文件」，而 90 条开放候选必然有若干与在途批次共享文件（这正是判据要提示的价值）；三批之间能否并行由 `batch_conflicts` 表达，实测为 0。故本任务口径改为「`batch_conflicts == 0`（三批零交集）+ 候选侧冲突明细如实列出」，不改引擎语义。

## 派生噪声的收敛过程（实现反馈）

首版派生面过宽，出现两类假冲突，已按以下规则收敛：

1. 已合并 / 已回收 / 历史承接批次不再算「在途」（树不在现场即排除；`承接: 历史…` 直接跳过）。
2. 派生路径只认**文件形态**（含扩展名）：台账证据列里的裸目录（`norms/`、`docs/`）与任何文件都必然前缀相同，计入只会制造噪音；`declared` 面仍允许显式目录前缀（那是人工声明意图）。
