# worktree 环境治理报告 20261121-191500

- 时间：2026-11-21 19:12:24
- 应用：andops（dsh 宿主源链：会话首帧 `identity.cwd` = `D:/code/andops`）
- 执行入口：D:/code/andops（master worktree）
- 数据面：dsh desktop（`session_source=dsh` / `worktree_source=git` → E3 注册表对账记 `N/A（无注册表）`）；`changes=ok · sessions=ok · attribution=ok · target_branches=observed · stashes=ok · worktrees=ok`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.5（`skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：dsh `idle_source=file-mtime`；声明面 `<声明面根>/andops.yaml` 的 `skills.and-env-tidy.idle_days`）
- 盘点取源：`inventory_source=self-run:最近一份 and-worktree-audit 报告为 2026-11-16（20261116-worktree-audit-closeout-inflight），早于本日四轮 admit 回收与环境变更，复用面已过期`；`inventory_scope=全量（无过滤）`
- 引擎：`worktree_inventory.py` + `worktree_classify.py --idle-days 2`（只读判定）

## 要点（先看这里）

- 需要你处理：**3 类** —— ① 9 个已合并 git 载体残留（本地 5 行 + 目标机分支 4 条）待 `and-feature-discard` 乙档授权；② `runs` 体积超线（13.37MB / 预算 12.58MB，1934 件）需台账登记观察项；③ 目标机 home 根 5 项游离物（含 32MB `toolhive.tar`）待物主确认。
- 本轮动作：固化 **0** / 清理（代码对象）**0**（不属本 skill）/ 回收 **7**（纯会话归档；另 12 条子会话因宿主通道不可用而保留，见「异常」）
- 未完成 / 异常：无阻断；`target_branches` 归属标注缺失（ns 无 `*-ns-owner` label），按 ns 前缀兜底判主

## 总览（一行一会话）

> 行键＝会话；master 会话（N:1）折叠为一行 `master 会话 ×56`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| `master 会话 ×56`（当前会话 `72a9953b` 在内） | M | -> | ->（无活跃 change） | 活跃 37 / 闲置 19 | 保留 37 / 归档 19 |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | `feature/closeout-report-conformance` | 已合并、工作区干净、无会话 → 已合并载体残留（无主） |
| worktree | W2 | W2 | `dsh-e87f0e4b-0e97` | 已合并（`656bc6c9` 为 master 祖先）、工作区干净、无会话 → 已合并载体残留（无主） |
| branch | `split-ring-planning-two-parts` | -> | `split-ring-planning-two-parts` | 已合并（同 `656bc6c9`），无工作树承载、无会话 → 已合并载体残留（无主） |
| 残目录 | `worktrees/andops/dev-notes/`（目标机） | ->（未注册） | -> | 非 git 注册对象、仅含 `governance/`（8 KB）→ 未归类，见「声明落点之外的游离物」 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| W3 | worktree | ->（3 个 change 已归档） | 未合并 master（尖端 `a964446d`）；门禁 evidence 未兑现，待回 `and-feature-qualify` 补证据 + 同步主干后重走准入；沙箱与会话按闲置判定回收（保留分支） |

## 派生残留（无主）

> **契约小节**：集群侧 ns 归属标注 × 分支台账。归属标注（`*-ns-owner`）缺失 → 按 ns 前缀（`deploy/project.yaml` 的 `namespace: andops`）兜底判主。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| —（本轮无派生残留） | — | ns `andops-feature-reclaim-and-fingerprint-scope` 归属分支 `feature/reclaim-and-fingerprint-scope` **活且未合并** → 有主保留；其余本项目 ns 无 | — |

- 说明：ns 均无 `*-ns-owner` 归属标注，按前缀兜底；`mynewapi-master` 属另一项目（非本项目 ns，不处理）。镜像候选为空集（零工作负载），`recycle` 判据不适用。

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收之后仍残留的已合并 git 载体。逐条带尖端 SHA。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1 `D:/code/andops/.agents/worktrees/closeout-report-conformance` | local-worktree | `cb3cd21720af56ef4369f22e8034b231a34e41b1` | 主回收未执行（该分支非本轮 admit 对象）；`status --porcelain -uall` 0 行 → 内容可由 git 还原 |
| `feature/closeout-report-conformance` | local-branch | `cb3cd21720af56ef4369f22e8034b231a34e41b1` | 同上；已并入 master（`merge-base --is-ancestor` 成立） |
| W2 `D:/code/andops/.agents/worktrees/dsh-e87f0e4b-0e97` | local-worktree | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | 主回收未执行（无归属会话的存量通用 worktree）；`status --porcelain -uall` 0 行 → 可由 git 还原 |
| `dsh-e87f0e4b-0e97` | local-branch | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | 同上；已并入 master |
| `split-ring-planning-two-parts` | local-branch | `656bc6c9ad236f820d0df219b0915c4ba8225a89` | 无工作树承载、已并入 master；主回收未覆盖（同名无 `feature/` 前缀的存量分支） |

## 目标机分支残留（无主）

> **契约小节**：目标机 bare 仓（`~/.andops/repos/andops.git`）中**无工作树承载**的分支 ref。数据面 `target_branches` = `observed`（6 条，其中 2 条被工作树占用：`master` / `feature/reclaim-and-fingerprint-scope`）。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| feature/article-quality-overhaul | orphan-merged | 1a6c453829da3fed7d6c6f48f90649bc74c4e6ff | 主回收未覆盖目标机 bare 仓本地 ref |
| feature/ledger-systemization | orphan-merged | 8c03eeb1ff5eec0c7a5a512ed41b643a0ebb9b73 | 主回收未覆盖目标机 bare 仓本地 ref |
| feature/skill-input-hardening | orphan-merged | dfcd8e6cb4ab0685e17fa1169b7ba5247c701de8 | 主回收未覆盖目标机 bare 仓本地 ref |
| feature/split-ring-planning-two-parts | orphan-merged | 7b090969e16833ce7c8d093b3b98f2fdcd366621 | 主回收未覆盖目标机 bare 仓本地 ref |

- 说明：4 条均为**已合并孤儿**（admit 已删除远端 ref 与工作树，但目标机 bare 仓的本地 branch ref 仍在）。**候选 ≠ 授权**，删除归 `and-feature-discard` 乙档。

## 已归档会话（可删候选）

> **契约小节**（`and-feature-discard` 甲档候选来源 · 需逐对象授权）：已归档 ≠ 已删除，目录仍占盘。数据面 `archived_sessions` = `observed`。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 158d7e60-844e-41cf-a117-6d896070e353 | OpenSpec 适配探索 | D:/code/andops | 0.04 MB | 0.99 |
| 32d4b823-f637-41d7-84dc-b03711012142 | 版本号改为 1.1/1.2/1.3 | D:/code/andops | 1.65 MB | 1.27 |
| b904100d-4653-436b-b1e9-70954bc23a8d | Workitem dispatch command | D:/code/andops | 1.86 MB | 1.14 |
| e25c25ca-0d24-4939-af5f-6df7e6492d28 | 台账系统化裁决批 | D:/code/andops | 2.21 MB | 0.04 |

- 说明：`e25c25ca` 为本轮 admit 归档的 `feature/ledger-systemization` 会话；其余 3 条为历史轮次归档。删除须 `delete_session`（前置已归档 + `dry_run` 预览）逐对象授权。

## stash 残留

> **契约小节**：`stashes` = `observed`，空集。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| —（空集） | — | — | — |

## 生命周期对象清单

> **C 表**（只读本轮实例行）：本轮 tidy 无归属迭代的 C 行需推进（`audit` 未发现 blocked 行对象已消失）；下列为 tidy 阶段对残留对象的 audit 判定行，session 对象结果见「纯会话回收」表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| leftovers-w1-wt | local-worktree | D:/code/andops/.agents/worktrees/closeout-report-conformance | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 已合并载体残留；status 0 行 | null | null | null |
| leftovers-w1-branch | feature-branch | feature/closeout-report-conformance | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 cb3cd217 | null | null | null |
| leftovers-w2-wt | local-worktree | D:/code/andops/.agents/worktrees/dsh-e87f0e4b-0e97 | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 无归属会话；status 0 行 | null | null | null |
| leftovers-w2-branch | feature-branch | dsh-e87f0e4b-0e97 | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 656bc6c9 | null | null | null |
| leftovers-branch-1 | feature-branch | split-ring-planning-two-parts | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 无工作树；尖端 656bc6c9 | null | null | null |
| target-ref-article | feature-branch | feature/article-quality-overhaul（目标机 ref） | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 1a6c4538 | null | null | null |
| target-ref-ledger | feature-branch | feature/ledger-systemization（目标机 ref） | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 8c03eeb1 | null | null | null |
| target-ref-skillinput | feature-branch | feature/skill-input-hardening（目标机 ref） | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 dfcd8e6c | null | null | null |
| target-ref-splitring | feature-branch | feature/split-ring-planning-two-parts（目标机 ref） | ephemeral | repo | tidy | kept | audit | ->（交 discard 乙档） | 尖端 7b090969 | null | null | null |

## 体积预算（测量 · 软监控）

- 测量器：`skills/_shared/scripts/volume_report.py D:/code/andops`（判据 `agents-defaults.yaml` `volume` 段 + `raw-evidence-contract.md`；软监控不阻断）。

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 13374446 | 1934 | 12582912 | true | 0 |
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 212638 | 1 | 2097152 | false | 190 |
| archive | 4997182 | 1390 | 8388608 | false | 25654 |

- **超线项**：`runs` over=true（13,374,446 / 12,582,912，超 6.3%；1934 件）→ 按软监控口径经台账写通道登记观察项（登记不阻断）；[禁止] 以历史重写冒充瘦身，瘦身只作用于增长面（外置 / 归档 / 清理）与工作区。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| —（无对象） | — | — | — | — |

- 本轮盘点**无 detached（游离态）worktree**：W1 / W2 有 checkout 分支（`feature/closeout-report-conformance` / `dsh-e87f0e4b-0e97`），W3 为 feature 态（`feature/reclaim-and-fingerprint-scope`）——均不属本 skill 固化面（[禁止] 对 feature 态固化）。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | W1 | 未删除（归 `and-feature-discard` 乙档；本 skill [禁止] 执行代码对象删除） |
| branch | `feature/closeout-report-conformance` | 同上 |
| worktree | W2 | 同上 |
| branch | `dsh-e87f0e4b-0e97` | 同上 |
| branch | `split-ring-planning-two-parts` | 同上 |

- 审计四项终态（只读）：① 本地工作树仍注册且目录存在 ② 本地分支仍存在 ③ 目标机工作树——W1 / W2 在目标机**从未供给**（`git worktree list` 无对应，非残留）④ 宿主工作树记录 `N/A（dsh 无注册表，`worktree_source=git`）`。⇒ ①② 未收敛，入「已合并载体残留（无主）」。

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| W3 | `feature/reclaim-and-fingerprint-scope` | 保留（未合并，载体待 `and-feature-qualify`） | `andops-feature-reclaim-and-fingerprint-scope` 保留（有主：分支活且未合并） | 无（零工作负载） |
| W1 / W2 | 已合并分支 | 无（目标机未供给） | 已由 admit 主回收（早前轮次），本轮复核无残留 | 无 |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| 本项目应用镜像 tag（`andops` 命名空间下的应用镜像） | **0** | 0 | 0 | 无清理对象（零工作负载，生产镜像清单为空） |
| `andops/runner-python` | 1（`3.14`） | 机器域平台件 | — | 保留（测试 runner 镜像属机器域供给，非应用制品） |
| `andops/runner-node` | 1（`26`） | 同上 | — | 保留（同上） |
| `andops/runner-go` | 1（`1.27`） | 同上 | — | 保留（同上） |
| `andops-regression/myagent-test` | — | 另一项目 | — | 不属本项目，不处理 |

- 依据：**机器岗 registry 占用画像（线下）本轮未提供** → 以只读枚举（`GET /v2/_catalog` + `/v2/<repo>/tags/list`）代取，记因；与分支台账合并后结论 = 本项目无应用制品可清。
- 本 skill 不自动删；若人工确认需清 runner 镜像缓存，须经**入口 `prune`**（本入口已暴露 `prune` 动词）。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| W3 | 保留（未合并分支载体；`git worktree remove` 属 git 写，本 skill [禁止]） | 无归属会话（`session` 记 `not_applicable`） | `feature/reclaim-and-fingerprint-scope` 待合并（交 `and-feature-admit`） |

### 纯会话回收（master/游离会话, 仅归档会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 | `18778bb5-9411-4fa4-ad4a-f0d02ee66c55` | 2.8 | 已归档（cleanup=unknown） |
| master 会话 | `25494f08-3a79-4ae5-ab3c-a8b289aa5b2d` | 3.1 | 已归档（cleanup=unknown） |
| master 会话 | `38fe3781-db82-4804-82a7-95e0cbe76d12` | 2.8 | 已归档（cleanup=unknown） |
| master 会话 | `82d97f82-2015-4c8c-b142-7a18ddddade1` | 2.3 | 已归档（cleanup=unknown） |
| master 会话 | `b9b9ec0e-6ee7-4a81-a9c5-caf08d7739e4` | 3.3 | 已归档（cleanup=unknown） |
| master 会话 | `d1e56862-e41b-4f8d-84d9-36546073f6ba` | 3.0 | 已归档（cleanup=unknown） |
| master 会话 | `e679730d-0d68-4240-bc2b-3d51cf3c284d` | 2.9 | 已归档（cleanup=unknown） |
| master 会话（子会话） | `04d5451e-bd2f-4927-895f-1a61bed88161` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `36a01313-5851-4085-9fc5-03d115879655` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `4979ad8f-7c56-4e30-95f5-95f2537f3493` | 5.0 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `927cf4c4-242c-4a86-ac81-72c1290bfae3` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `9732692b-a30c-4456-9a5e-afe00a253047` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `cf8b7477-222b-4708-911c-58bb82069786` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `db56398b-aa01-447a-b4ed-9db7d7661d1d` | 5.0 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `fbff5a8e-9beb-42e4-9b5c-ff12c90be643` | 5.1 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `28f3d2d9-bae1-4296-ab59-94aa24cdc626` | 4.9 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `2c4c8f19-0906-41fb-a6b2-abe442761aa4` | 4.4 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `4fc3f393-edb8-48e7-944e-1f44d075afef` | 4.9 | 保留（通道不可用：宿主返 `session/not-found`） |
| master 会话（子会话） | `a906fac2-92d7-4050-a97a-4557c41f7ea8` | 4.9 | 保留（通道不可用：宿主返 `session/not-found`） |

- 合计：闲置超阈值 **19** 条（top-level 7 / 子会话 12）；top-level 7 条经宿主 `archive_session` **全部归档成功**（复核 `archivedSessionIds`：4 → 11，本轮新增 7）；12 条子会话宿主返 `session/not-found`（非 top-level、父会话 `0166fc5e` / `d88f0b78` / `0d7ddc25` 均不在宿主账）→ 记「通道不可用」并保留，[禁止] 以文件删除替代。
- 执行治理的当前会话 `72a9953b`（「Feature admit command」）**无条件保留**；`cleanup` 四态如实记 `unknown（分支始终保留）`，只陈述状态、不作工作树已删证据。

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| `18778bb5`「好——草案直接贴在下面（代」 | 闲置 | 2.8 | 归档（dsh） |
| `25494f08`「非代码改动工作树跳过测试」 | 闲置 | 3.1 | 归档（dsh） |
| `38fe3781`「Feature Admit Command」 | 闲置 | 2.8 | 归档（dsh） |
| `82d97f82`「Feature Admit Command」 | 闲置 | 2.3 | 归档（dsh） |
| `b9b9ec0e`「Admit Feature Command」 | 闲置 | 3.3 | 归档（dsh） |
| `d1e56862`「问题与需求优先级判定」 | 闲置 | 3.0 | 归档（dsh） |
| `e679730d`「分析andops需求开启新迭代」 | 闲置 | 2.9 | 归档（dsh） |

- 其余 30 条活跃会话（闲置 ≤ 2 天）按阈值保留；明细按需见盘点 JSON。

### 保留

| 对象 | 原因 |
|------|------|
| M（master worktree） | 执行入口自保护 |
| W3（`feature/reclaim-and-fingerprint-scope`） | 未合并分支载体（pending_merge，交 `and-feature-admit`）；其 change 已归档，但分支未并入主干 |
| 12 条子会话 | 宿主不可单独归档（通道不可用），随父会话处置 |
| 30 条活跃会话 + 当前会话 | 闲置未超阈值 / 会话 id 级保护 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| —（无） | — | — |

### 异常

| 停止点 | 原因 |
|--------|------|
| 会话归档（12 条子会话） | 宿主 `archive_session` 返 `session/not-found`（`live sessions and session persistence hold no such session`）：子会话非 top-level 不可单独归档，父会话已不在宿主账 → 记「通道不可用」并保留；不阻断治理链 |
| 集群 ns 归属标注 | 本项目 ns 无 `*-ns-owner` 标注（仅 `andops-feature-reclaim-and-fingerprint-scope` 一条），按 ns 前缀兜底判主；下一轮若入口写标注则回采 |
| M 工作区 dirty | 盘点时 M 因**本轮治理报告**未提交而判 `solidify`（归档产物 / 历史滞留口径）——本轮末以显式路径提交本报告后自然收敛，不属残留 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| `tmp/andops`（一次性域残留，24 项） | 目标机一次性域 | 4.8 MB | 入口 | 入口「用后即清」（残留期待下次入口运行回收） | 下轮该路径不再出现 | 首次 |
| `tmp/deploy-master-*.log`（2 份） | 目标机一次性域 | 136 KB | 入口 | 同上 | 下轮不再出现 | 首次 |
| `tmp/contract-ev` / `tmp/admit-ev-*` / `tmp/check-pre.err` | 目标机一次性域 | < 1 MB | 人 | 人处置（确认是否仍需留档） | 人判保留或已处置 | 首次 |
| `worktrees/andops/dev-notes/`（未注册残目录，仅 `governance/`） | 目标机 worktrees 落点内 | 8 KB | 未归类 | 保留待归类（下轮附归类建议；[禁止] 本 skill 删除） | 下轮记「已处置」或「保留（人判）」 | 首次 |
| `toolhive.tar` | 目标机 home 根 | 32.4 MB | 未归类 | 保留待归类（与本项目关系未证实） | 同上 | 首次 |
| `save101.sh` | 目标机 home 根 | 140 B | 人 | 人处置（确认脚本用途后保留 / 删除） | 人判保留 | 首次 |
| `]^`（0 字节怪名文件） | 目标机 home 根 | 0 B | 未归类 | 保留待归类（疑似误重定向产物） | 同上 | 首次 |
| `backups/` | 目标机 home 根 | 235 MB | 人 | 人处置（确认备份策略与保留期） | 人判保留 | 首次 |
| `work/` | 目标机 home 根 | 1.7 GB | 未归类 | 保留待归类（需物主确认是否属本项目） | 同上 | 首次 |
| `.andops/tmp/anchor`（473 MB）/ `myagent` / `mynewapi` | 目标机一次性域（跨项目） | 473 MB + | 未归类 | 保留待归类（他项目 / 未证实归属，本 skill 不跨项目处置） | 同上 | 首次 |

- 依据：目标机只读盘点（`du -sh` / `ls`）+ owner 三分；本 skill [禁止] 自行删除，清理归物主（入口 `prune` / 用后即清 / 人）。
- `.andops/worktrees/myagent`（7.0 GB）/ `mynewapi`（94 MB）属**其他项目**（不同 projectID），不在本轮对象面，未纳入处置。

## 结论

- 环境收敛状态：**无常驻「可回收」的会话对象**（7 条闲置 top-level 已归档；12 条子会话因宿主通道限制保留并记因）。
- **代码对象残留 9 项**（本地 5 行 + 目标机分支残留 4 条）已入契约小节，交 `and-feature-discard` 乙档授权；本 skill 不执行删除。
- **派生对象**：ns 有主（W3）保留，无无主残留；应用制品零占用（零工作负载）。
- **体积**：`runs` 超线（软监控观察项，登记见台账去向）。

## 台账去向

- `F-137`（体积超软线观察项，56 分 / P1 / **暂缓**；去向 `volume-runs-budget-trim`（拟立），复议触发点 = 下轮治理复测仍超线或超线幅度 ≥10% 转待修）——提交 `bd3143f7`。
- `F-138`（子会话无归档通道，55 分 / P1 / **待修**；去向 `tidy-child-session-channel`（拟立））——同提交 `bd3143f7`。
- 两条均**未合并**（体积净增面 vs 通道缺失面，证据与影响面不同）；登记经台账单写者通道（事件 append + render），checker 双绿后独立提交推送。
