# worktree 环境治理报告 20261119-124353

- 时间：2026-11-19 12:43:53
- 应用：andops（`project_id_source=dsh`，会话首帧 `identity.cwd` 反向命中；projectID 空值系 DSH 装配面无 OpenCode project 表）
- 执行入口：M（= D:/code/andops，master worktree）
- 数据面：dsh 装配面 · `session_source=dsh` · `worktree_source=git`（宿主无注册表，E3 记 N/A）· `idle_source=file-mtime`；`data_plane` 全绿：`changes=ok · sessions=ok · attribution=ok · target_branches=ok · stashes=ok · worktrees=ok`；`inventory_source=self-run:复用件 20261116-worktree-audit-closeout-inflight 已过期（master tip 7f94ff98 → 39ca3af5，期间两轮 admit 变更了 3 棵树终态，复用会失真）`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.5（`skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：`.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days`；折算 = dsh 会话文件 `session.v4.jsonl.zstd` mtime）

## 要点（先看这里）

- 需要你处理：3 项 — W2 的 13 件未跟踪内容**不可由 git 还原**（`align-norm-tiers` / `align-assembly-face` / `add-duplicate-implementation-audit` / `requirements-harvest`）；目标机 3 棵残留树 + 2 条孤儿分支待回收；5 条已归档会话目录仍占盘。
- 本轮动作：固化 0 / 清理 0 / 回收 26（含纯会话 26）；\`prune\` 无本项目候选。
- 未完成 / 异常：无停止；W1 / W2 属 **feature 态脏**，按红线不由本 skill 固化（归 \`and-feature-qualify\`）；2 项记账见「异常」。

## 总览（一行一会话）

> 行键＝会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×38 | M | -> | []（无活跃 change） | 活跃 12 / 闲置 26 | 保留 12 / 归档 26 |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | dsh-bf4c3105-6c56 | 无会话残留；已并入 master（尖端 `34f9061c`）；4 件未跟踪全部 `blob-reachable` |
| worktree | W2 | W2 | feature/closeout-refactor | 无会话残留（所属会话 a38e5d8b 已归档）；已并入 master（尖端 `1e4e5328`）；13 件未跟踪**全部不可还原** |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| （无） | — | — | 本项目无未合并对象：W1 / W2 均已并入 master，`feature_branches` 仅 `feature/closeout-refactor` 且 `merged_to_master=true`、`ahead=0` |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。与「应用制品 / 缓存占用」节分工：本节由 **ns 归属标注 × 分支台账**驱动（判归属），后者由 **registry 占用画像**驱动（析容量）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| （无） | — | 集群侧只读枚举：本项目 ns（前缀 `andops` / 归属标注 `andops-ns-owner`）= **0 条**；`kubectl get ns` 仅含 `default` / `kube-*` / `ingress-nginx` / `local-path-storage` / `monitoring` 与**他项目** `myagent-master` / `myagent-feature-speed-up-verify-drive` / `mynewapi-master`（非本项目对象，按反触发不处理） | — |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收（`and-feature-admit` 生命终点）之后仍残留的**已合并 git 载体**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**（远端删除不可回滚，SHA 是索引）。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1（D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56） | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 主回收未执行（非本轮 admit 对象）；**判据① 全部满足**：4 件未跟踪全 `blob-reachable`（`fix-contract-test-ns-leak` 四件，blob `7c635f86` / `5c448c20` / `b1e1ddd7` / `fcb88cb7`）→ 乙档；所属会话无（可直删） |
| W2（D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35） | local-worktree | 1e4e532817786f165f119bf3645c6c19a9e0d1e0 | 主回收未执行（非本轮 admit 对象）；**判据① 未满足**：13 件未跟踪**全部 `unreachable`**（丢失清单见下表）→ **不可按乙档**，须逐对象授权（甲档形态，`path=authorized`） |
| 目标机 `/root/.andops/worktrees/andops/converge-dev-notes-strata` | target-worktree | a9b2952b | detached 树，端点 `a9b2952b` 已为 master 祖先（`merge-base --is-ancestor` 成立）；内容可由 git 还原 → 乙档 |
| 目标机 `/root/.andops/worktrees/andops/master-t2-20261115-001218` | target-worktree | 0f1d60b4 | detached 树，端点 `0f1d60b4` 已为 master 祖先；内容可由 git 还原 → 乙档 |
| 目标机 `/root/.andops/worktrees/andops/master-t2-20261115-103758` | target-worktree | 6305e193 | detached 树，端点 `6305e193` 已为 master 祖先；内容可由 git 还原 → 乙档 |

**W2 丢失清单（13 件，逐件 `path | blob | proof`）**：

| path | blob | proof |
|------|------|-------|
| `dev-notes/analysis/20261115-requirements-harvest/report.md` | `0b6d5500e73263812de653ad54d0e84efdaf005b` | unreachable |
| `openspec/changes/add-duplicate-implementation-audit/.openspec.yaml` | `7ebe6cfc8d0c876ee8b556c3e8f3913d1bbc0a34` | unreachable |
| `openspec/changes/add-duplicate-implementation-audit/design.md` | `f3573f016080c2fc73df195fb2b28f1c7341a257` | unreachable |
| `openspec/changes/add-duplicate-implementation-audit/proposal.md` | `1181f1d39e0b434f129aa2b57bf9d0da1c94592e` | unreachable |
| `openspec/changes/add-duplicate-implementation-audit/tasks.md` | `12bf0c930a913a3b17434b1d2ad892564f568be0` | unreachable |
| `openspec/changes/align-assembly-face/.openspec.yaml` | `30a7f1218e57beaca967d14b7a567639022ad8fb` | unreachable |
| `openspec/changes/align-assembly-face/design.md` | `36a2ef0bff901a207732f5e767515b6c2dd960d5` | unreachable |
| `openspec/changes/align-assembly-face/proposal.md` | `ef20a86ab13db788cc01a73feb71b1ca01070daf` | unreachable |
| `openspec/changes/align-assembly-face/tasks.md` | `fbde41b4763f951b12fff9edb18ef323b49e3bd4` | unreachable |
| `openspec/changes/align-norm-tiers/.openspec.yaml` | `5537dc14bda0a795460c5e764207848d8b6426dc` | unreachable |
| `openspec/changes/align-norm-tiers/design.md` | `4daaa3eeadc7387d78ff5159fb539e3c7f30f2d5` | unreachable |
| `openspec/changes/align-norm-tiers/proposal.md` | `ce890e37276eb6e142c2a8ec4fa899314e5464f1` | unreachable |
| `openspec/changes/align-norm-tiers/tasks.md` | `a2cc10317aa33edfe2307de09ed8edc23bd53c3c` | unreachable |

- **已合并载体残留（无主）**：**契约小节**——主回收后仍残留的已合并 git 载体（远端 `feature` 分支 / 目标机工作树 / 本地工作树 / 分支）；逐条带**尖端 SHA**，由 `and-feature-discard` **乙档**批量授权回收（W2 因不可还原降**逐对象授权**），本 skill 只读枚举、[禁止] 自动删。

## 目标机分支残留（无主）

> **契约小节**（`and-feature-discard` 候选来源）：目标机 bare 仓（`~/.andops/repos/<project>.git`）中**无工作树承载**的分支 ref——已合并孤儿与未合并孤儿两类（被工作树占用的分支不进本节，见「残区」）。数据面 = 盘点 JSON 的 `target_branches`，三类由 `worktree_attached` / `merged_to_master` 二元组投影。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `feature/recycle-chain-convergence` | orphan-merged | `018d5690d88a4a7df7a2c984ed0c0e8e020f80b7` | 主回收未执行（上轮 admit 只删远端 ref，bare 仓本地分支未删） |
| `feature/retire-skill-type-doctrine` | orphan-merged | `55d164fef750d133086f05ce95fcf4cca08c54a3` | 同上 |

- **目标机分支残留（无主）**：`target_branches_source=observed`（3 条：`attached=1` 为 `master`（被 `/root/.andops/worktrees/andops/master` 占用，不入本节）/ `orphan_merged=2` / `orphan_unmerged=0`）。**候选 ≠ 授权**：删除仍按 `../../and-feature-discard/references/discard-standards.md` 的授权与复验执行。

## 已归档会话（可删候选）

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：宿主归档面（`archivedSessionIds`）命中且会话目录仍存在的会话——已归档 ≠ 已删除，目录仍占盘。数据面 = 盘点 JSON 的 `archived_sessions`。[禁止] 随人读层重排改名或改列语义。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `667c8d9b-355c-4b8e-9e38-6ec43a53a6e5` | 【数据恢复占位会话】 这条会 | D:/code/andops | 39,635 B | 3.07 |
| `aff36d82-2484-49ee-8308-fde3149e0f9f` | 会话归档与删除功能开发 | D:/code/andops | 1,248,460 B | 3.00 |
| `be63b007-f1e7-4f9c-9fa4-f71493c7d59d` | 路线图第七行高优问题 | D:/code/andops | 29,096 B | 3.06 |
| `f64d0d9f-3297-4739-9ef1-cca25544be39` | 需求/问题管理skill | D:/code/andops | 1,631,554 B | 0.10 |
| `a38e5d8b-d165-4b9a-b916-0420f8bdea2b` | 【数据恢复占位会话】 这条会 | D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35 | 39,644 B | 3.07 |

- **已归档会话（可删候选）**：`archived_sessions_source=observed`。「可删候选」[禁止] 读作授权：删除经 `and-feature-discard` 的 `delete_session`（前置已归档、`dry_run` 预览后执行），[必须] 逐对象授权并展示丢失清单。注意 `a38e5d8b` 的落点目录 = W2 —— 与「已合并载体残留」的 W2 删除前置相关（W2 所属会话已归档，前置已满足）。

## stash 残留

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：`git stash` 堆栈里长期未对账的保全条目。数据面 = 盘点 JSON 的 `stashes`；「可还原」按 `../../_shared/references/safety-redlines.md` §三 判据机械投影（改动件是否在可达对象集内）。[禁止] 随人读层重排改名或改列语义。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| （无） | — | — | `stashes_source=git`，堆栈 0 条 |

- **stash 残留**：`stashes_source=git`；空集按模板落行。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：tidy / discard 只读本轮 C 实例行；`audit` / `delete` 动作结果回写对应行的 `state`。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| session-1 | session | session-f64d0d9f-3297-4739-9ef1-cca25544be39 | ephemeral | host | admit | archived | archive-session | -> | 上轮 admit 归档；本轮审计命中于 `archived_sessions`（目录 1.63 MB 仍在） | null | null | null |

- 本轮 tidy 为 `audit` + `archive-session` 阶段动作，C 表只读；无 `blocked` 行可推进（上轮 admit 已使本迭代 ephemeral 对象全部到终态）。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| （无） | — | — | — | — |

- 本轮**无游离态对象**：两棵非入口树（W1 / W2）均 checkout 在分支上（W1 = `dsh-bf4c3105-6c56`、W2 = `feature/closeout-refactor`），属 **feature 态脏** → 按 `governance-standards.md` §三 红线，本 skill [禁止] 固化，保留并交 `and-feature-qualify`；M 为执行入口自保护。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | （无） | — |
| branch | （无） | — |
| session | 见下「回收」节 | — |

- 无「已合并 + 干净」的代码终端态对象：W1 / W2 均脏且携不可还原或需乙档的内容（残留清单见「已合并载体残留（无主）」），删除归 `and-feature-discard`；`changes=[]`（无活跃 change，change 门控不产生额外保留）。

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| （本轮无） | — | 残留 3 棵见「已合并载体残留」 | 本项目 ns = 0（无需回收） | 无应用镜像（零工作负载） |

- **主回收在 `and-feature-admit` 合并该分支时执行**；本轮 admit（`20261119-104831`）已回收其自身对象的 ns / 工作树 / 分支。本 skill 只读枚举：目标机 `/root/.andops/worktrees/andops/` 尚存 3 棵历史 detached 树（端点均已是 master 祖先）与 2 条 bare 仓孤儿分支，全部交 `and-feature-discard`（乙档），[禁止] 自行删除。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| （本项目应用镜像） | 0 | — | — | 不适用：零工作负载项目，`build` 零镜像产出，recycle 候选空集 |
| `andops/runner-go` / `andops/runner-node` / `andops/runner-python` | 3（各 1 tag 面） | registry 数据目录不可读（未测得） | 机器域基础 runner 镜像 | 保留：机器域对象，归 `and-machine-manage`，不属本 skill 处理面 |

- 依据：本轮**机器岗线下 registry 占用画像未提供** → 以只读 catalog（`/v2/_catalog` + `/v2/andops/tags/list`）作替代观测；`/v2/andops/tags/list` 返回 `NAME_UNKNOWN`（本项目命名空间下无 repository）= 零应用镜像。
- [必须] 本 skill **不自动删**；人工从本报告确认后，经入口 `prune` 执行。本轮无本项目候选 → `prune` 不适用（无候选即空操作，未执行）。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| （本轮无 recycle 类对象） | — | — | — |

- `recycle` 处置要求「未合并干净分支」或「已合并+干净+change in-progress 且会话过期」，本轮无此类对象；W1 / W2 属 feature 态脏，不进 recycle。

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 | `0166fc5e` / `0d7ddc25` / `20d2293a` / `31507064` / `56e9af07` / `5aeae647` / `722f2d98` / `7b1ee817` / `8c472fc4` / `96d49d41` / `96dcd68e` / `d88f0b78` / `eac85a76` / `fb7e90d5`（14 条 top-level） | 2.1 – 3.0 天 | **已归档**（dsh `archive_session`，14/14 成功；`检出清理=scheduled` 1 条 / `unknown` 13 条——只陈述状态，不作工作树已删的证据） |
| master 会话（subagent） | `04d5451e` / `28f3d2d9` / `2c4c8f19` / `36a01313` / `4979ad8f` / `4fc3f393` / `927cf4c4` / `9732692b` / `a906fac2` / `cf8b7477` / `db56398b` / `fbff5a8e`（12 条子会话） | 2.2 – 2.9 天 | **随父归档**（DSH 归档面仅登记 top-level；父会话已归档，子会话沿父继承，未单独调用工具） |
| master 会话（当前） | `82d97f82` | 0.0 天 | **保留**（会话 id 级自保护，无条件） |

- 「先固化后回收」前提：26 条均为 **master 目录会话**，无 worktree / 分支载体 → 纯会话回收，按 `governance-standards.md` §五 豁免该前提。
- 复核：宿主 `workspace.json` 的 `global.archivedSessionIds` 由 13 条增至 **27 条**（+14）；重跑盘点 `sessions` 38 → **12**、`archived_sessions` 5 → **19**。

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| `18778bb5`「好——草案直接贴在下面（代」 | 活跃 | 0.6 天 | keep |
| `25494f08`「非代码改动工作树跳过测试」 | 活跃 | 0.8 天 | keep |
| `38fe3781`「Feature Admit Command」 | 活跃 | 0.6 天 | keep |
| `4055b7b1`「确认后续并行迭代」 | 活跃 | 0.6 天 | keep |
| `82b8dac3`「andops会话回收与worktree清理」 | 活跃 | 0.1 天 | keep |
| `82d97f82`「Feature Admit Command」 | 活跃 | 0.0 天 | keep（当前会话，自保护） |
| `8ea38c6d`「AI原生循环闭环理念与文档审核」 | 活跃 | 1.9 天 | keep |
| `b9b9ec0e`「Admit Feature Command」 | 活跃 | 1.0 天 | keep |
| `d1e56862`「问题与需求优先级判定」 | 活跃 | 0.7 天 | keep |
| `e3d1e1e7`（标题为空） | 活跃 | 0.0 天 | keep（阈值内；标题缺失，属新建会话） |
| `e679730d`「分析andops需求开启新迭代」 | 活跃 | 0.7 天 | keep |
| `e6d9dafe`「修正 qualify 门禁阻断逻辑」 | 活跃 | 2.0 天 | keep（未达 2 天阈值） |

- 其余 26 条闲置超阈值会话的明细（id / 标题 / 闲置天数）见「纯会话回收」节。

### 保留

| 对象 | 原因 |
|------|------|
| M | 执行入口自保护（`is_master=true`） |
| W1 | **feature 态脏（归 `and-feature-qualify` 固化）**；且属已合并载体残留（乙档，交 discard） |
| W2 | **feature 态脏（归 `and-feature-qualify` 固化）**；且含 13 件不可还原未跟踪内容（逐对象授权，交 discard） |
| 12 条活跃会话 | 闲置未达 2 天阈值 / 当前会话自保护 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| （无） | 无合并冲突态（两棵脏树 `in_merge=false`） | — |

### 异常

| 停止点 | 原因 |
|--------|------|
| 无停止 | 本轮无「目标塌」类停止：无 git 拒绝、无标准未覆盖对象、无显式中断 |
| 记账 1 | `archive_session` 的 `检出清理` 值：1 条 `scheduled` / 13 条 `unknown`。`unknown` 表示宿主未能判定检出清理排期（这些会话落点均在 M，无 worktree 载体），非失败；按标准只陈述状态，**不当作工作树已删的证据**。 |
| 记账 2 | 既有生成物漂移 `.dsh/.andops-manifest.json` 与 `norms/business/.andops-norms.json` 在本轮盘点 / 归档后出现改动（F-49 生成锁域在册）→ 已 `git restore` 复位，不纳入本次提交。 |
| 记账 3 | 机器岗线下 registry 占用画像本轮未提供 → 「应用制品 / 缓存占用」以只读 catalog 替代观测，registry 数据目录不可读（占用未测得），记「未测得」；入口 `prune --dry-run` 输出「候选=空集 / `not_applicable`」（本项目零工作负载，无应用镜像候选）。 |
| 记账 4 | 台账：F-72 复议触发点本轮命中，已复议并更新证据 / 去向（W3 四件可还原走乙档、W4 十三件不可还原降逐对象授权）；新登记 **F-100**（目标机一次性域历史残留无清理路径，P2）；两条随独立台账提交 `9b723c51` 落库推送。 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| `/root/.andops/tmp/andops/`（历史一次性域残留：`a.*` / `w.*` / `andops-unit-*` 3 个域 / `governance-orphan-20261113` / `master-dirty-backup-20261113` / `t2-20261114-140507` / `stale-evidence-20261105` / 若干 `.sh` `.log`） | 一次性域 | 4.8 MB | 入口 | 入口「用后即清」/ `prune` | 该路径不再出现在下轮盘点该节 | 首次 |
| `/root/.andops/backup/evidence-20261118-222358` | 声明落点之外（备份区） | 596 MB | 未归类 | 保守保留 + 报告标注待归类 | 下轮仍记「未归类」并附一次归类建议 | 首次 |
| `/root/.andops/evidence/{20261113-233740,20261114-093604}` | 声明落点之外（旧 T2 证据） | 1.7 MB | 人 | 人判保留 / 处置 | 下轮记「已处置」或「保留（人判）」 | 首次 |
| `/root/work/`（调试脚本 + `build.log` + `dissolve/` + `spike/`） | home 根 | 1.7 GB | 人 | 物主确认后由人删除 | 同上 | 首次 |
| `/root/toolhive.tar` | home 根 | 32 MB | 人 | 物主确认后由人删除 | 同上 | 首次 |
| `/root/save101.sh` | home 根 | 140 B | 人 | 物主确认后由人删除 | 同上 | 首次 |
| `/root/]*`（0 字节、文件名含通配符残留） | home 根 | 0 B | 未归类 | 保守保留 + 待归类（疑似 shell 通配误操作产物） | 下轮仍记「未归类」 | 首次 |
| `/root/.andops/worktrees/myagent` / `mynewapi` | 他项目落点 | 6.3 GB / 34 MB | — | 不处理（非本项目对象，按反触发） | — | — |

- 依据：目标机只读盘点（`ls -la` / `du -sh`）+ owner 三分；**本 skill [禁止] 自行删除**，清理归物主（入口 `prune` / 人）。
- 验收：下一轮报告该条状态 [必须] 前进（`已处置` 或 `保留（人判）`），[禁止] 连续两轮同值且无原因。

## 图例

- 短把手：M = D:/code/andops（master worktree，完整路径只在图例出现一次）；W1 = D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56；W2 = D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35。
- 会话：`master 会话 ×38` ⇒ 明细见结果节「会话明细」（归档后活跃 12 条）。
