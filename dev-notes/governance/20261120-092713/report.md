# worktree 环境治理报告 20261120-092713

- 时间：2026-11-20 09:27:13
- 应用：andops（`project_id_source=dsh`，会话首帧 `identity.cwd` 反向命中；projectID 空值系 DSH 装配面无 OpenCode project 表）
- 执行入口：M（= D:/code/andops，master worktree）
- 数据面：dsh 装配面 · `session_source=dsh` · `worktree_source=git`（宿主无注册表，E3 记 `N/A`）· `idle_source=file-mtime`；`data_plane` 全绿：`changes=ok · sessions=ok · attribution=ok · target_branches=ok · stashes=ok · worktrees=ok`；`inventory_source=self-run:复用件 20261116-worktree-audit-closeout-inflight 已过期（其盘点时点早于本轮 admit 20261119-211552，两棵 feature worktree / 目标机分支 / 会话面均已变化，复用会失真）`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.5（`skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：`.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days`；折算 = dsh 会话文件 `session.v4.jsonl.zstd` mtime）

## 要点（先看这里）

- 需要你处理：3 项 — W2（`dsh-c51d59cd`）13 件未跟踪**不可由 git 还原**（丢弃需逐对象授权）；目标机 3 棵残留树 + 3 条孤儿分支 ref 待 `and-feature-discard` 回收；22 条已归档会话目录仍占盘（含本轮归档 2，甲档逐对象授权删除）。
- 本轮动作：固化 0 / 清理 0 / 回收 2（纯会话归档 2）；空壳残目录 1 处置；`prune` 无本项目应用制品候选。
- 未完成 / 异常：无停止；W1 / W2 属 **feature 态脏**，按红线不由本 skill 固化（归 `and-feature-qualify`）；本轮 admit 对象（split-skills）本地载体 / ns / 目标机树均已收敛，唯一余项为目标机 bare ref（见「目标机分支残留」）。

## 总览（一行一会话）

> 行键＝会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×15 | M | -> | []（无活跃 change） | 活跃 13 / 闲置 2 | 保留 13 / 归档 2 |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | dsh-bf4c3105-6c56 | 无会话残留；已并入 master（尖端 `34f9061c`）；4 件未跟踪全部 `blob-reachable` → 乙档候选 |
| worktree | W2 | W2 | feature/closeout-refactor | 无会话残留（所属会话 `a38e5d8b` 已归档）；已并入 master（尖端 `1e4e5328`）；13 件未跟踪**全部不可还原** → 逐对象授权 |
| 残目录 | `.agents/worktrees/redefine-product-theme` | -> | -> | 未注册空壳目录（0 文件、`.gitignore` 覆盖）→ 空目录清理 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| （无） | — | — | 本项目无未合并对象：W1 / W2 均已并入 master；本地唯一 feature 分支 `feature/closeout-refactor` 的 `merged_to_master=true`、`ahead=0`；目标机 3 条分支 ref 均 `merged_to_master=true` |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| （无） | — | 集群 `kubectl get ns` 只读枚举：无 `andops` 前缀 / 无 `andops-ns-owner` 标注的 ns（`myagent-*` / `mynewapi-*` 属他项目，按反触发不处理） | — |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收（`and-feature-admit` 生命终点）之后仍残留的**已合并 git 载体**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**（远端删除不可回滚，SHA 是索引）。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1（D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56） | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 主回收未执行（非 admit 对象）；**判据① 全部满足**：4 件未跟踪全 `blob-reachable`（上轮复核 blob `7c635f86` / `5c448c20` / `b1e1ddd7` / `fcb88cb7`）→ 乙档；所属会话无 |
| W2（D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35） | local-worktree | `1e4e532817786f165f119bf3645c6c19a9e0d1e0` | 主回收未执行；**判据① 未满足**：13 件未跟踪全部 `unreachable`（丢失清单见上轮 `dev-notes/governance/20261119-124353/report.md`，本轮盘点复核同 F-72）→ **不可乙档**，须逐对象授权（甲档形态，`path=authorized`） |
| 目标机 `/root/.andops/worktrees/andops/feature/converge-dev-notes-strata` | target-worktree | `a9b2952b` | detached 树，端点已为 master 祖先；内容可由 git 还原 → 乙档（上轮已列，未处置） |
| 目标机 `/root/.andops/worktrees/andops/master-t2-20261115-001218` | target-worktree | `0f1d60b4` | detached 树，端点已为 master 祖先；内容可由 git 还原 → 乙档（上轮已列，未处置） |
| 目标机 `/root/.andops/worktrees/andops/master-t2-20261115-103758` | target-worktree | `6305e193` | detached 树，端点已为 master 祖先；内容可由 git 还原 → 乙档（上轮已列，未处置） |

- **本轮 admit 对象收敛复核**：`feature/split-skills-single-mode` 本地工作树 / 本地分支 / 远端分支 / 目标机工作树 / `andops-feature-split-skills-single-mode` ns 均已消失（不属本节）；唯一余项是目标机 bare 仓的 `feature/split-skills-single-mode` ref（见下节）。

## 目标机分支残留（无主）

> **契约小节**（`and-feature-discard` 候选来源）：目标机 bare 仓（`~/.andops/repos/<project>.git`）中**无工作树承载**的分支 ref——已合并孤儿与未合并孤儿两类（被工作树占用的分支不进本节，见「残区」）。数据面 = 盘点 JSON 的 `target_branches`，三类由 `worktree_attached` / `merged_to_master` 二元组投影。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `feature/recycle-chain-convergence` | orphan-merged | `018d5690d88a4a7df7a2c984ed0c0e8e020f80b7` | 主回收未执行（上轮 admit 只删远端 ref，bare 仓本地分支未删） |
| `feature/retire-skill-type-doctrine` | orphan-merged | `55d164fef750d133086f05ce95fcf4cca08c54a3` | 同上 |
| `feature/split-skills-single-mode` | orphan-merged | `cbc8f0c9a44772d1e82a740e0391b822af116384` | 本轮 admit 对象的 bare ref：工作树 / ns / 本地 / 远端已收，bare 分支 ref 未在 admit 回收范围 → 残留（尖端为 ref 滞后值，已为 master 祖先） |

- **目标机分支残留（无主）**：`target_branches_source=observed`（4 条：`attached=1` 为 `master`（被 `/root/.andops/worktrees/andops/master` 占用，不入本节）/ `orphan_merged=3` / `orphan_unmerged=0`）。**候选 ≠ 授权**：删除仍按 `../../and-feature-discard/references/discard-standards.md` 的授权与复验执行。

## 已归档会话（可删候选）

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：宿主归档面（`archivedSessionIds`）命中且会话目录仍存在的会话——已归档 ≠ 已删除，目录仍占盘。数据面 = 盘点 JSON 的 `archived_sessions`。[禁止] 随人读层重排改名或改列语义。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `667c8d9b-355c-4b8e-9e38-6ec43a53a6e5` | 【数据恢复占位会话】 这条会 | D:/code/andops | 0.04 MB | 3.94 |
| `a38e5d8b-d165-4b9a-b916-0420f8bdea2b` | 【数据恢复占位会话】 这条会 | D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35 | 0.04 MB | 3.94 |
| `be63b007-f1e7-4f9c-9fa4-f71493c7d59d` | 路线图第七行高优问题 | D:/code/andops | 0.03 MB | 3.92 |
| `aff36d82-2484-49ee-8308-fde3149e0f9f` | 会话归档与删除功能开发 | D:/code/andops | 1.19 MB | 3.86 |
| `fb7e90d5-ce5f-488e-bc3d-8d4b62faad5a` | Spec中不应指定测试机器 | D:/code/andops | 0.26 MB | 3.85 |
| `5aeae647-5c8f-4338-ad07-ec6af8d4f842` | Admit feature for session | D:/code/andops | 0.68 MB | 3.83 |
| `56e9af07-9b27-4b91-8056-55c5b66afbba` | 构建迁移至K8s探讨 | D:/code/andops | 0.36 MB | 3.69 |
| `0166fc5e-9d80-41cb-a1be-a81559f4d4a5` | And Env Tidy Command | D:/code/andops | 3.12 MB | 3.55 |
| `7b1ee817-0aa8-4c10-a98f-ce9ed12ff3d5` | /openspec-explore ## 你说得对：这 | D:/code/andops | 0.42 MB | 3.49 |
| `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626` | Admit feature for session | D:/code/andops | 1.35 MB | 3.48 |
| `eac85a76-c4f0-46da-b316-e989f1ab9685` | 数据恢复占位会话 | D:/code/andops | 0.48 MB | 3.48 |
| `722f2d98-6fe0-4a4e-8894-ee6d8de2b333` | 查看各 worktree 的在途变更 | D:/code/andops | 0.65 MB | 3.48 |
| `8c472fc4-8cc2-45f9-81f1-b325ae6413d9` | 规划下一轮并行迭代开发 | D:/code/andops | 0.28 MB | 3.43 |
| `31507064-f3ec-41c2-85fb-eddbcbcb085c` | 审计 worktree 与 skill 流程 | D:/code/andops | 0.82 MB | 3.43 |
| `96d49d41-40c1-45a5-8b8e-17219b90a26c` | /openspec-explore ## 一、先看“要 | D:/code/andops | 0.45 MB | 3.42 |
| `20d2293a-a482-4779-b360-43593a4c9656` | 审计AI-native主题与实现 | D:/code/andops | 0.51 MB | 3.42 |
| `0d7ddc25-e097-4436-82f4-1df99bcd230c` | Feature admission command | D:/code/andops | 0.79 MB | 3.0 |
| `f64d0d9f-3297-4739-9ef1-cca25544be39` | 需求/问题管理skill | D:/code/andops | 1.56 MB | 0.96 |
| `c5c2007c-aa4f-4c5f-aabc-bf4921f79adc` | 新增 skill 合并后未生效原因 (1) | D:/code/andops | 0.25 MB | 0.85 |
| `96dcd68e-fb83-4ea9-b46d-cd7d2ed6d20a` | 未完成功能与优先项梳理 | D:/code/andops | 1.99 MB | 0.55 |
| `8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8` | AI原生循环闭环理念与文档审核 | D:/code/andops | 0.51 MB | 2.72 |
| `e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33` | 修正 qualify 门禁阻断逻辑 | D:/code/andops | 0.82 MB | 2.81 |

- **已归档会话（可删候选）**：`archived_sessions_source=observed`（`archived_sessions=22`：本轮行动前 20 条 + 本轮归档 2 条）。「可删候选」[禁止] 读作授权：删除经 `and-feature-discard` 的 `delete_session`（前置已归档、`dry_run` 预览后执行），[必须] 逐对象授权并展示丢失清单。`a38e5d8b` 的落点目录 = W2 —— W2 所属会话已归档，删除前置已满足。

## stash 残留

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：`git stash` 堆栈里长期未对账的保全条目。数据面 = 盘点 JSON 的 `stashes`；「可还原」按 `../../_shared/references/safety-redlines.md` §三 判据机械投影（改动件是否在可达对象集内）。[禁止] 随人读层重排改名或改列语义。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| （无） | — | — | — |

- **stash 残留**：`stashes_source=observed`；本项目 `git stash` 堆栈为空。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：tidy / discard 只读本轮 C 实例行；`audit` / `delete` 动作结果回写对应行的 `state`。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| session-1 | session | session-8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8 | ephemeral | host | tidy | archived | archive-session | null | 闲置 2.72 天；`archive_session(wait_cleanup_ms=15000)` → 已归档；复核 `archived_sessions` = true | null | null | null |
| session-2 | session | session-e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33 | ephemeral | host | tidy | archived | archive-session | null | 闲置 2.81 天；`archive_session(wait_cleanup_ms=15000)` → 已归档；复核 `archived_sessions` = true | null | null | null |

- 本轮 tidy 为 `audit` + `archive-session` 阶段动作，C 表只读既有实例；本表两行为本轮待归档会话，归档结果在结果节回写。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| （无） | — | — | — | — |

- 仅游离态（detached）worktree 固化；feature 态固化归 `and-feature-qualify`，本 skill 不执行。W1 / W2 均为 feature 态脏对象，按红线保留并报告（见「保留」节）。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| （无代码对象） | — | — |
| empty-dir（残区空壳） | `.agents/worktrees/redefine-product-theme` | 已删除（0 文件、非 git 动作）；复核目录消失 |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| （无本轮对象；存量见交接面小节） | — | — | — | — |

- **目标机工作树**归 skill（`git worktree remove`）；**ns + 镜像 tag** 归入口 `recycle --env <活跃环境> --branch <分支>`（幂等）。**主回收在 `and-feature-admit` 合并该分支时执行**；本 skill **只读枚举 + 出清单**，残留交 `and-feature-discard`（乙 / 丙档），[禁止] 自行删除。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `andops`（应用镜像清单 = 空） | 0 | — | 0 | 保留（零工作负载无应用制品） |
| `andops/runner-{go,node,python}`（测试执行载体） | 平台件 | — | — | 保留（平台件，不随分支回收；判据 `machine-standards.md` §4.14） |

- 依据：机器岗提供的 registry 占用画像**本轮未提供（线下缺失）**；以 `deploy/project.yaml` 的空应用镜像清单 + 分支台账判定。
- [必须] 本 skill **不自动删**；人工从本报告确认后，经入口 `prune` 执行。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| （无 attach 会话对象） | — | — | — |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 | session-8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8（AI原生循环闭环理念与文档审核） | 2.72 天 | 已归档（dsh `archive_session`，可恢复；检出清理 `unknown`，分支始终保留） |
| master 会话 | session-e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33（修正 qualify 门禁阻断逻辑） | 2.81 天 | 已归档（dsh `archive_session`，同上） |

- 复核：重新盘点后 `sessions=13`（原 15）、`archived_sessions=22`（原 20），两条 id 均 `archived=true`；[禁止] 删除会话文件——归档为可恢复动作。

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| `18778bb5-9411-4fa4-ad4a-f0d02ee66c55`（好——草案直接贴在下面（代） | 活跃 | 1.42 | keep |
| `25494f08-3a79-4ae5-ab3c-a8b289aa5b2d`（非代码改动工作树跳过测试） | 活跃 | 1.65 | keep |
| `32d4b823-f637-41d7-84dc-b03711012142`（版本号改为 1.1/1.2/1.3） | 活跃 | 0.01 | keep |
| `38fe3781-db82-4804-82a7-95e0cbe76d12`（Feature Admit Command） | 活跃 | 1.42 | keep |
| `4055b7b1-c54f-4d90-8872-bc33487468c7`（确认后续并行迭代） | 活跃 | 0.55 | keep |
| `7268df9b-e9b1-4590-b400-bf0b149a4e44`（Feature admit slash command，当前会话） | 活跃 | 0.00 | keep（会话 id 级保护） |
| `75a6c375-a5b9-4b85-a064-2c8103b3ee00`（/and-workitem-ledger …） | 活跃 | 0.55 | keep |
| `82b8dac3-12ea-461b-81a1-82b296843475`（andops会话回收与worktree清理） | 活跃 | 0.97 | keep |
| `82d97f82-2015-4c8c-b142-7a18ddddade1`（Feature Admit Command） | 活跃 | 0.86 | keep |
| `8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8`（AI原生循环闭环理念与文档审核） | 闲置 | 2.72 | 已归档（dsh） |
| `b9b9ec0e-6ee7-4a81-a9c5-caf08d7739e4`（Admit Feature Command） | 活跃 | 1.90 | keep |
| `d1e56862-e41b-4f8d-84d9-36546073f6ba`（问题与需求优先级判定） | 活跃 | 1.59 | keep |
| `e3d1e1e7-252d-4a13-9833-27cdc3217292`（新增 skill 合并后未生效原因） | 活跃 | 0.53 | keep |
| `e679730d-0d68-4240-bc2b-3d51cf3c284d`（分析andops需求开启新迭代） | 活跃 | 1.53 | keep |
| `e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33`（修正 qualify 门禁阻断逻辑） | 闲置 | 2.81 | 已归档（dsh） |

### 保留

| 对象 | 原因 |
|------|------|
| W1 | feature 态脏（归 `and-feature-qualify` 固化）；已并入 master，4 件可还原 → 乙档残留候选 |
| W2 | feature 态脏（归 `and-feature-qualify` 固化）；13 件不可还原 → 逐对象授权残留候选 |
| 13 条活跃会话 | 闲置 < 2 天（含当前会话 id 级保护） |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| （无） | — | — |

### 异常

| 停止点 | 原因 |
|--------|------|
| （无停止） | 本轮无「目标塌」类停止：无 git 写动作、无单对象删除被拒、无标准未覆盖对象 |
| E3 孤儿记录对账 | `worktree_source=git`（dsh 无工作树注册表）→ 记 `N/A（无注册表）`，[禁止] 以空表构造差集 |
| 目标机 master 工作树 | `/root/.andops/worktrees/andops/master` @ `39ca3af5`（落后 `origin/master` 37）——非本 skill 动作；下一轮 admit / 部署前留意 |
| 盘点复用 | 最近盘点报告 `20261116-worktree-audit-closeout-inflight` 早于本轮 admit，数据面已过时 → `inventory_source=self-run`（记因），未以旧盘面出处置结论 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| `/root/.andops/tmp/andops/`（历史一次性域残留 23 项：`a.*` / `w.*` / `andops-unit-*` 3 个域 / `governance-orphan-20261113` / `master-dirty-backup-20261113` / `t2-20261114-140507` / `stale-evidence-20261105` / 若干 `.sh` `.log`） | 一次性域 | 4.8 MB | 入口 | 入口「用后即清」/ `prune` | 该路径不再出现在下轮盘点该节 | 首次 → 保留（入口未清理；非收证域无 `prune` 覆盖，F-100 在册） |
| `/root/.andops/backup/evidence-20261118-222358` | 声明落点之外（备份区） | 596 MB | 未归类 | 保守保留 + 报告标注待归类 | 下轮仍记「未归类」并附一次归类建议 | 首次 → 保留（未归类；建议按旧证据备份交人判） |
| `/root/.andops/evidence/{20261113-233740,20261114-093604}` | 声明落点之外（旧 T2 证据） | 1.7 MB | 人 | 人判保留 / 处置 | 下轮记「已处置」或「保留（人判）」 | 首次 → 保留（物主未处置，本轮无授权动作） |
| `/root/work/`（调试脚本 + `build.log` + `dissolve/` + `spike/`） | home 根 | 1.7 GB | 人 | 物主确认后由人删除 | 同上 | 首次 → 保留（物主未处置，本轮无授权动作） |
| `/root/toolhive.tar` | home 根 | 31 MB | 人 | 物主确认后由人删除 | 同上 | 首次 → 保留（物主未处置，本轮无授权动作） |
| `/root/save101.sh` | home 根 | 4 KB | 人 | 物主确认后由人删除 | 同上 | 首次 → 保留（物主未处置，本轮无授权动作） |
| `/root/]*`（0 字节、文件名含通配符残留） | home 根 | 0 B | 未归类 | 保守保留 + 待归类（疑似 shell 通配误操作产物） | 下轮仍记「未归类」 | 首次 → 保留（未归类，建议人删） |
| `/root/backups/` | home 根 | 235 MB | 未归类 | 保守保留 + 待归类 | 下轮仍记「未归类」并附归类建议 | 新发现（首次） |
| `/root/.debug/` | home 根 | 176 MB | 未归类 | 保守保留 + 待归类 | 下轮仍记「未归类」并附归类建议 | 新发现（首次） |
| `/root/.andops/worktrees/myagent` / `mynewapi` | 他项目落点 | 6.3 GB / 34 MB | — | 不处理（非本项目对象，按反触发） | — | — |

- 依据：目标机只读盘点（`ls -la` / `du -sh`）+ owner 三分；**本 skill [禁止] 自行删除**，清理归物主（入口 `prune` / 人）。
- 验收：下一轮报告该条状态 [必须] 前进（`已处置` 或 `保留（人判）`），[禁止] 连续两轮同值且无原因。

## 图例

- 短把手：M = D:/code/andops（master worktree，完整路径只在图例出现一次）；W1 = D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56；W2 = D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35。
**最后更新**：2026-11-20
**版本**：0.1
