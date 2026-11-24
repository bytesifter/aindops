# Design

## 上下文与约束

- **判据出处**：分支可删性判据的正文在 `skills/_shared/references/reclaim-contract.md` §二——「`merge-base --is-ancestor <尖端> master` 成立」，基准是**本地 master**。`skills/_shared/references/safety-redlines.md` §三 管「内容可由 git 还原」，与 ref 合并判定无关，本 change 不引作判据。
- **既有先例**：`safety-redlines.md` §三 末条已给「已合并本地分支被 upstream 误拒」的处置口径——探 upstream → 有则 `git branch --unset-upstream`（**去误因**）→ `git branch -d`（守卫仍把关），并明写「该序列 [禁止] 视为『绕过 git 拒绝』」。
- **现场**：目标机 bare `~/.andops/repos/<project>.git` 的 `master` 长期停在合并前尖端（`39ca3af5` / `8bd1d6f1`），基准工作树 `~/.andops/worktrees/andops/master` checkout 该分支，故 `fetch origin master:master` 被 git 拒（refusing to fetch into checked-out branch）。
- **事实源已在本地**：`worktree_inventory.py` 的 `_branch_tip_facts`（`:562`）在本地对象库算 `merged_to_master`，判据本可自证。

## 决策

### D1 判据与守卫分离（判据出处不变、不新立）

- **判据** = `reclaim-contract.md` §二（对本地 master 的 ancestor 成立），由本地对象库即时复核；
- **守卫** = 目标机 `branch -d`，是 git 的便捷检查，不是判据；
- `-d` 拒绝语义拆两态：`baseline-stale`（基线落后，守卫输入失真）与 `unmerged`（真未合并）。

本 change 不改判据正文；只把执行面「以守卫为判据」的偏离拉回。

### D2 去误因 = 基线对齐（主力处置，先例推广）

**git 语义（实施实测，2026-11-24）**：`branch -d` 的「已合并」检查**先看 upstream、再看 HEAD**——

- ref 配了 upstream 且 upstream 已合并 → 直接放行，**与基线无关**（实测在 bare `master` 陈旧时仍 `rc=0`，仅告警「merged to upstream but not yet merged to HEAD」）；
- ref **无 upstream** → 判据回退为 HEAD（bare `master`），基线陈旧时才会 `not fully merged` 假拒。

故「是否需要对齐」由 `%(upstream)` 决定；对齐只对无 upstream 的 ref 生效。既有先例（`safety-redlines.md` §三 末条摘 upstream）与本节是同一逻辑的两面：**去误因**（摘过期 upstream 或对齐基线）→ 原守卫仍把关。

1. 读 bare `master` 尖端与 `origin/master` 尖端，落后即快进，**经基准工作树推进**（绕开 checked-out 拒绝）：`git -C ~/.andops/worktrees/andops/master fetch origin master && git -C ~/.andops/worktrees/andops/master merge --ff-only FETCH_HEAD`；
2. 复核 bare `master` = `origin/master`，前后 SHA 写入报告（基线对齐留痕）；
3. 对齐后重试 `-d`：通过 = 已回收；仍拒 = 判 `unmerged`，保留 + 记因。

与 `safety-redlines.md` §三 末条的差异只在「误因形态」：那边是 upstream 配置，这边是 bare 基线；**处置结构完全相同**（去误因 → 原守卫仍把关）。

### D3 `update-ref -d` = 去误因失败后的既有 `authorized` 通道复用

前置四件（缺一不可）：① 本地 `merge-base --is-ancestor <tip> origin/master` 通过并复跑一次；② 目标机该 ref 尖端 SHA 与本地记录一致（未变）；③ 已获逐对象授权；④ 动作前把尖端 SHA 写入报告（还原线索）。
报告记 **`path=authorized`**（`reclaim-contract.md` §三 既有 `path` 闭集取值：`clean` / `whitelist` / `authorized`），**不新增取值**；因由另起一栏写 `baseline-stale:unrefreshed`。
**该路径不扩张到未合并对象**，也不改变安全地板 §四 的禁止项。

### D4 判据单一权威

本节 D1-D3 是「基线 / 假拒」主题的唯一正文；`close-residue-ref-loop` 只引用、不复述。落点分工：admit §四 = 回收序列（基线对齐编排）；discard §五 / §八 = 乙档判据与去误因序列。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| 快进把目标机基线推到别人未预期的提交 | 只 `--ff-only`、只对 `master`、前后 SHA 双留痕；ff 失败即停不改写 |
| `update-ref -d` 绕过全部 git 守卫 | 四件前置 + 逐对象授权 + `path=authorized` 记因；未合并对象不可用 |
| 有人把 `path=authorized` 扩成新取值 | D3 明写复用既有闭集，评审时按 `reclaim-contract.md` §三 判 |
| 两 skill 判据漂移 | D4 单一权威 + `close-residue-ref-loop` 只指针引用 |

## 上游引用

- 愿景：`docs/charter.md` §七
- 架构：`docs/architecture/lines/environment.md`
- 契约：`docs/reference/contracts/reclaim.md`（通道划分）、`skills/_shared/references/reclaim-contract.md` §二 / §三（判据与 `path` 闭集）
- 守卫：`skills/_shared/references/safety-redlines.md` §三（去误因先例）/ §四（未合并授权）
- 问题台账：F-141（本 change）、F-87（同批，授权批次主题）
