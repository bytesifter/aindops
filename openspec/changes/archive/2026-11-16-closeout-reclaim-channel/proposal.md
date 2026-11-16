# Proposal

## Why

已合并、内容完全可由 git 还原的工作树，**没有任何合法出口**，导致 admit → discard → tidy 三方活锁：

- `and-feature-admit` 合并后按生命周期契约回收获分支临时对象，遇未跟踪件时 `git worktree remove` 被拒 → 记「异常 / 未收敛」交 `and-feature-discard`。
- `and-feature-discard` 乙档（已合并载体残留）先按 `skills/_shared/references/safety-redlines.md` §三 三条判据证明「内容可由 git 还原」，而判据①是「无未跟踪文件」——只要现场带任何未跟踪件就不满足 → 记「不应删（附因）」，对象原地保留。
- 下一轮 `and-env-tidy` 盘点又枚举到同一批对象（尖端 SHA 逐条不变），再次交 discard；循环成立，每轮吞吐趋近于零。

根因不是「对象难删」，而是**判据把「内容已在 git 里的过期副本」与「真未知内容」同等对待**：判据①按「文件是否存在」判定，而不是按「内容是否可还原」判定。同时 `--force` 禁令是按「合并状态」切的（已合并对象一律不许 force），使得「已合并 + 脏」成为既不能 force、又过不了甲乙两档的死区。

`git` 的实测行为把这条死区钉死了：只要目标路径上存在未跟踪文件，`git merge --ff-only` 就拒绝（**即使内容与待合入 blob 逐字节相同**，见 design §Decisions D3 的 spike 证据）。因此「先把工作区对齐成干净」这条思路不成立，必须改成「逐件证明内容可还原 → 定向清理 → 正常移除」。

现在做，是因为收口链正在加固（同批 change 覆盖读取面与标准收敛），而这条是**写入面的唯一堵点**：不修它，读取面把残留枚举得再全，也无法收敛。

## What Changes

- **判据①改写为「无不可还原内容」**：`skills/_shared/references/safety-redlines.md` §三 的可删性判据从「① 无未跟踪文件」改为「① 无**不可还原**内容」，并同步改写与之矛盾的判据③（否则「删未跟踪件」永远不满足「被删文件在 HEAD 中受跟踪」）。逐件判定的证据分两档：**同路径同 blob**（最强：`<ref>:<同路径>` 存在且 blob 相等）与 **blob ref 可达**（内容在任一 ref 可达对象集内）。判据同时 [必须] 覆盖**忽略文件**（`git status --ignored`），因为实测 `git worktree remove` 对只含忽略文件的现场**直接成功并连带删除**，忽略文件是当前判据的盲区。
- **`--force` 禁令按「可还原性」解释性收窄**（不是放开）：禁令的本意是「不得跳过内容可还原性判定」；白名单驱动的 `git clean -fd -- <路径>` **先逐件判定再动手**，不属跳过判定，因此不属 `--force`；`-D` / `--force` / `worktree remove --force` 仍全面禁止（`and-feature-discard` 甲档的未合并对象例外不变）。
- **删除路径收为三条通道**（判据正文只在 `safety-redlines.md` §三 与 `reclaim-contract.md` §二/§三，其余处只写指针）：
  - 通道 1「已干净」：工作区已无未跟踪 / 未忽略 / 未修改件 → `git worktree remove` → `git branch -d`。
  - 通道 2「白名单清理」：有未跟踪 / 已修改件，但**逐件可还原** → 取证生成白名单 → `git clean -fd -- <白名单>` / `git restore -- <路径>` → `git worktree remove` → `git branch -d`。**这是本轮的主通道**。
  - 通道 3「甲档」：含不可还原件 → 不删，出丢失清单，逐对象人工授权（归 `and-feature-discard` 甲档）。
- **`and-feature-admit` 与 `and-feature-discard` 只写指针**：合并后回收义务、乙档删除序列改为引用上述判据与通道，正文不复述（`skills/and-feature-admit/SKILL.md` 的回收义务句、`skills/and-feature-discard/references/discard-standards.md` §五 乙档序列）。
- **目标机侧同通道**：skill 经 ssh 直驱目标机 git 执行通道 1 / 2（`hash-object` 取证 → 白名单 `git clean` → `worktree remove`），仍 [禁止] `--force`；[禁止] 用 `rm` 等非 git 手段操作目标机文件（`git clean` 属 git 载体动作，不属「操作非 git 文件」）。
- **条件性收口**（不满足条件即记原因跳过、不阻断）：
  - **F-53**：入口 `deploy/deploy.sh` 未暴露 `prune` 动词，应用制品 / 缓存清理无执行通道 → 补动词与治理侧调用点。
  - **F-36**：`recycle` 对含 Running pod 的 ns 判「无引用」会误删集群共享 runner 镜像 → 判据增共享镜像保留集 / 运行态拒收回。
  - **F-51**：C 表 `blocked` 行无终态推进 owner 与触发器 → 定义 owner 与回写点（`audit` 发现对象已消失 → `reclaimed`；`delete` 后 → `deleted`）。

**非目标（本 change 明示不做）**：不改盘点枚举与报告小节（归 `closeout-residue-surface`）；不重写 qualify / admit 两份标准正文的编排化（归 `refactor-closeout-standards`）；不新建 spec；不在本 change 内执行任何真实删除。

## Capabilities

### New Capabilities

无。本 change 的 `.openspec.yaml` 已声明 `skip_specs: true`：改的是 skill 判据、删除通道与 skill 编排，不产生新的 spec 级行为。

### Modified Capabilities

无（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 安全地板 | `skills/_shared/references/safety-redlines.md` §三（判据①/③ 改写、忽略文件、`git clean` 与 `--force` 的边界） |
| 回收契约 | `skills/_shared/references/reclaim-contract.md` §二（判据表）、§三（四态账 + 「对齐可回收」路径与 proof 证据） |
| admit | `skills/and-feature-admit/SKILL.md`（合并后回收义务 → 指针） |
| discard | `skills/and-feature-discard/references/discard-standards.md` §五（乙档序列 → 通道 2 指针）、`skills/and-feature-discard/SKILL.md`（义务句） |
| 生命周期 | `skills/_shared/references/lifecycle-object-contract.md`（F-51 的 `blocked` 终态 owner / 触发器） |
| 入口 | `deploy/deploy.sh`（F-53 `prune` 动词；F-36 `recycle` 判据）——条件性 |
| 规范 | `norms/AGENTS-deploy.md` §3.2 / §八（F-36 / F-53 的判据与归属指针，仅在确需时补一行指针） |
| 守卫 | `skills/_shared/tests/check_skill_contracts.py`、`check_lifecycle_object_list.py`（契约文本与 C 表闭合） |

关联台账：**F-38**（主症：已合并工作树含未跟踪件致回收无出口）、**F-51**、**F-53**、**F-36**。
