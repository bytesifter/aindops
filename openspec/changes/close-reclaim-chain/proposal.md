# Proposal：close-reclaim-chain

## Why

回收链断开表现为**一个细节判断卡死整环**，其根源是职责与设计口径不一致，并非另一处 bug：设计文档写的是「tidy 只看、discard 动」（`docs/technical/skill-system/governance-loop.md` §4「盘点与执行分离」，tidy 只读盘点、无删除权），实现却演化成「tidy 看 + 动、discard 只动未合并、admit 只动本轮」，于是三类对象无人认领——**已合并载体**（113 条 `origin/feature/*` 远端分支，实测 0 未合并）、**测试过程产物**（101 上 48 Completed pod / 58 Job）与**归档债**（2 个 complete change）；同时入口 `recycle` 把「镜像引用判据取不到」升级为全局硬停，连 `ns` 删除与域 GC 一并阻断（21/21 对象 rc=2）。五轮准入/看管只能「记账 + 保留」，残留只增不减，而每一轮新增仍在继续。

## What Changes

- **入口：回收判据解耦与持有期**
  - `recycle`：七类快照**逐类**采集并保留 `kubectl` 的失败摘要（报因点名失败类型，不再是一句「七类未取全」）；候选镜像为空集时**免采快照**（无判定对象，不构成判据缺口）；`ns` 删除与域 GC 不再受镜像判据失败牵连（镜像 tag 判据失败只锁 tag）。
  - **Job 持有期**：`test` 提交的 Job 增 `ttlSecondsAfterFinished`，终态收证后由入口清理；`sweep_orphans` 对账覆盖对象侧（Job / pod），不再只清 hostPath 域。
- **admit：主回收清单补全，出口改指 discard**
  - 生命终点回收从 4 项扩为 **6 件套**：本地工作树 + 本地分支、远端 feature 分支、目标机工作树、`ns` + 镜像 tag、**测试过程产物（Job / pod / 一次性域）**、change 归档。
  - 未收敛项去向由「交 `and-env-tidy` 兜底」改为「交 `and-feature-discard` 兜底」，使兜底出口唯一。
- **tidy：退回只读盘点（拉回设计）**
  - 交出代码对象删除权（本地 / 目标机工作树、分支、`ns` / 镜像 tag 的兜底执行），仅保留三项自有动作：会话闲置回收、孤儿记录空壳清理、制品 / 缓存占用分析（经入口 `prune`，人工确认）。
  - 治理报告新增**第三稳定小节「已合并载体残留（无主）」**：远端 feature 分支（A 类，每条带尖端 SHA）、脏目标机工作树（附「可由 git 还原」判据结论）、未删净的本地工作树 / 分支、未回收的 `ns` / 镜像 tag。
- **discard：成为唯一兜底执行者，承认「无损批量档」**
  - 候选面从两小节扩到三小节（`候选对象（未合并）` / `派生残留（无主）` / `已合并载体残留（无主）`）。
  - 三档语义：**甲档**未合并对象（有损，逐对象授权 + 丢失清单，现状）；**乙档**已合并载体残留（无损，批量清单 + 一次授权 + 全量尖端 SHA 落报告，新增）；**丙档**已合并集群残留（`ns` / 镜像 tag，经入口显式指认，现状）。
  - 红线改写：已合并对象 git 载体 **[禁止] 逐对象废弃**，仅可经**乙档批量兜底**回收——理由是无损（提交已在 master，SHA 是索引），授权形态变了、门槛不降。
- **契约新增**：`skills/_shared/references/reclaim-contract.md`——对象矩阵（产生者 / 归属 / 载体 / 授权）、可删性判据、四态账（已回收 / 已不存在 / 不应删 / 失败）、**新不变量「`deploy.sh` 的回收动词只由 `admit`（主）与 `discard`（兜底）驱动，`tidy` 只读枚举」**。
- **载体句对齐**：三处把本地工作树删除写死为 `DELETE /api/worktree` 的条款（`admit` SKILL、`discard` 标准 §四、`safety-redlines` §三）改为 **git 原生 + 判据不变**（已合并 + 内容可由 git 还原 + 删除终态四项核查），解除在 DSH 宿主上的 `N/A` 死锁。
- **文档口径统一（4 处）**：`docs/technical/skill-system/governance-loop.md` §4、`docs/architecture/business.md` §「技能执行域」、`docs/user-guide/ops-skills-manual.md` §and-env-tidy 步骤、`and-env-tidy` SKILL 义务段——统一为「tidy 只读盘点（会话回收除外）/ admit 主回收 / discard 兜底」。
- **存量归零（一次性 episode，非每轮动作）**：远端分支 113 → 0、`ns` 2 → 0、归档债 2 → 0、本地滞留 worktree 4 → 0、Completed pod 观察下降；每轮只做 O(本轮) 执行 + O(残留) 对账。

## Capabilities

### New Capabilities

无。本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 入口 | `deploy/deploy.sh`（recycle 段 / `job_submit` / `sweep_orphans`）、`deploy/README.md`（动词契约）、`deploy/tests/entry-contract.test.sh`（recycle 场景矩阵 + Job 清理） | 3 文件 |
| 契约 | 新增 `skills/_shared/references/reclaim-contract.md` | 1 文件 |
| 规范 | `norms/AGENTS-deploy.md` §八 清理归属（补「集群一次性负载」「远端分支」两类 + 空判据精化一句）、§3.2 第 2 步 | 1 文件 3 处 |
| skill | `and-feature-admit`（SKILL 回收清单 + 标准 §四 载体句）、`and-env-tidy`（SKILL 义务 + `governance-standards` §四 / §八）、`and-feature-discard`（SKILL + `discard-standards` §二 / §三 / §五 / §六）、`_shared/references/safety-redlines.md` §三 | 4 skill / 6 文件 |
| 文档 | `docs/technical/skill-system/governance-loop.md`、`docs/architecture/business.md`、`docs/user-guide/ops-skills-manual.md` | 3 文件 4 句 |
| 治理执行 | 存量归零：113 远端分支（批量授权）、2 `ns`、2 change 归档、4 本地 worktree、pod 观察 | 1 次 episode |
| 不做（边界） | `prune` 镜像制品清理（本仓零镜像清单，另案）、F-22 读面（`add-dsh-state-reader`）、F-25 / F-26 仓库卫生、F-30 / F-31 门禁语义、F-02 / F-08 入口其他 | — |

**BREAKING**：无。opencode 宿主行为不变；DSH 宿主由 `N/A` 转为可执行。
