# 迭代需求：reclaim-chain-closure

- 分支：feature/reclaim-chain-closure
- 批次：2026.11.24

## 需求清单

- R-1 会话盘点面覆盖「工作树已回收」的孤儿会话目录；任何被跳过的目录 [必须] 落逐类记因，消除静默缺行（F-157）
- R-2 stash 盘点面扩展为「本地 master 树 + 目标机 bare 仓」双源；`restorable` 判据修正为「排除 `refs/stash` 后的可达集」
- R-3 目标机工作树盘点面覆盖 detached 树与 `~/.andops/worktrees/<project>/` 下非注册目录，并给 C 表可落行的 identity 口径（F-85）
- R-4 目标机回收前置「基线对齐」步骤，并把 `branch -d` 的拒绝拆为「基线落后」与「真未合并」两态（F-141）
- R-5 回收授权单元定义为「工作树（如有）+ 其 checkout 的分支 ref」，一次授权覆盖、先树后 ref（F-87）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-5 | P1 | 台账 64；每轮回收后必产生 ref 残留并需二次授权（D2 高频 + D3 不可逆面） |
| R-4 | P1 | 台账 63；每轮准入回收目标机均踩假拒，常态化绕过 `-d` 把关 |
| R-3 | P1 | 台账 61；未枚举对象无法进入授权面，回收候选失真 |
| R-2 | P2 | 台账 49；目标机 stash 长期不在候选面，治理报告 stash 节假绿 |
| R-1 | P2 | 台账 49；漏扫不阻断处置，但面外闲置会话不可见、不可回收 |

## 判据摘要

- R-1：实跑盘点守恒——磁盘会话目录数 = 活跃 + 归档 + 逐类记因之和（本轮 96 = 70 + 19 + 7）；`source_reasons.sessions` 含 `orphan-dirs` 与 `skipped`
- R-2：目标机 3 条 pre-ff 快照 stash 进入 `stashes` 且 `machine` 正确；`stash@{0}` 22 件中 3 件不可达 → `restorable=false`；`--exclude=refs/stash` 位于 `--all` 之前
- R-3：目标机实跑 `target_worktree_summary={attached:1, detached:0, unregistered:2}`、`source=observed`；未观测时 `target_worktrees=null`（[禁止] 空集冒充）
- R-4：bare `master` 由 `8bd1d6f1` 快进至 `8bba241c`（`--ff-only`，前后 SHA 留痕）；无 upstream 的已合并 ref 对齐后 `branch -d` rc=0
- R-5：一个单元（工作树 + 其 ref）一次授权收敛，终态 `refs/heads` 仅剩 `master`、`worktree list` 仅 bare + master

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
