# Design

## 上下文与约束

- 目标机 101 的 bare 仓 `~/.andops/repos/andops.git` 是分支 ref 的唯一现场；部署基准工作树 `~/.andops/worktrees/andops/master` checkout 该仓的 `master` 分支，因此 `fetch origin master:master` 会被 git 拒（refusing to fetch into branch checked out at worktree）。
- 现有乙档判据（`discard-standards.md` §五）与 admit 回收序列表述为「`git -C <bare> branch -d <分支>`」，判据基准隐式为 bare 仓 HEAD。
- 安全地板 `skills/_shared/references/safety-redlines.md`：已合并对象 [禁止] `-D` / `--force`；`update-ref -d` 属旁路动作，历史用法必须逐对象授权 + ancestor 复核 + SHA 留痕。
- 盘点引擎 `skills/_shared/worktree_inventory.py` 的 `_branch_tip_facts` 在**本地对象库**计算 `merged_to_master`（对本地 master），即「已合并」的事实源在本地已具备。

## 决策

### D1 判据基准 = 本地 master 为事实源，目标机 `-d` 只是把关，不是事实源

`branch -d` 保留为 git 侧把关（失败即停的纪律不变），但其拒绝语义拆两态：`baseline-stale`（基线落后）与 `unmerged`（真未合并）。归因判据统一用本地 `merge-base --is-ancestor <tip> origin/master`（不改写本地对象库，只读）。

理由：把「判据」与「守卫」分离——判据由本地可复核事实承担，守卫由 git 承担；避免把对目标机状态的依赖当判据。

### D2 基线对齐前置为主线（裁决①）

序列（目标机侧动作前）：

1. 读 bare `master` 尖端与 `origin/master` 尖端，比较是否落后；
2. 落后即快进：优先 `git -C ~/.andops/worktrees/andops/master fetch origin master && git -C ~/.andops/worktrees/andops/master merge --ff-only FETCH_HEAD`（经基准工作树推进，绕开「checked out」拒绝）；
3. 复核 bare `master` = `origin/master`，把前后 SHA 写入报告（基线对齐留痕）；
4. 对齐失败 → 记 `baseline-stale:unrefreshed`，其余对象照常处置，本对象按 D3 降级通道处置。

### D3 降级通道（裁决② 收紧形态，不作默认）

前置四件（缺一不可）：① 本地 `merge-base --is-ancestor <tip> origin/master` 通过并复跑一次；② 目标机该 ref 尖端 SHA 与本地记录一致（未变）；③ 已获逐对象授权（甲档形态）；④ 动作前把尖端 SHA 写入报告（还原线索）。
满足后以 `git -C <bare> update-ref -d refs/heads/<分支>` 删除，报告记 `path=authorized-baseline-stale`。**该通道不扩张到未合并对象**，也不改变安全地板的禁止项。

### D4 判据单一权威

本节 D1-D3 是「基线 / 假拒」主题的唯一正文；`close-residue-ref-loop` 只引用、不复述。两 change 的落点分工：admit §四 = 回收序列（基线刷新编排）；discard §五 / §八 = 乙档判据与通道前置。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| 快进把目标机基线推到别人未预期的提交 | 只 `--ff-only`、只对 `master`、前后 SHA 双留痕；ff 失败即停不改写 |
| `update-ref -d` 绕过全部 git 守卫 | 四件前置 + 逐对象授权 + 报告记 `path`；未合并对象不可用 |
| 两 skill 判据漂移 | D4 单一权威 + 同批（`close-residue-ref-loop`）只指针引用 |

## 上游引用

- 愿景：`docs/charter.md` §七
- 架构：`docs/architecture/lines/environment.md`
- 契约：`docs/reference/contracts/reclaim.md`（通道划分）
- 规范：`norms/AGENTS-deploy.md`、`skills/_shared/references/safety-redlines.md` §三 / §四
- 问题台账：F-141（本 change）、F-87（同批，授权批次主题）
