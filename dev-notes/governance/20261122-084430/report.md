# worktree 环境治理报告 20261122-084430

- 时间：2026-11-22 08:44:30
- 应用：andops（盘点 `projectID` 解析为空——dsh 宿主源链反向命中未返回值；锚定以 `--master-dir D:/code/andops` 事实核验，记因留痕）
- 执行入口：M（master worktree，checkout 在 master；Step 0 通过：`git branch --show-current`=master，PWD 与 `git rev-parse --show-toplevel` 一致）
- entry_fingerprint：worktree = `D:\code\andops`；branch = master（HEAD `a953d784`，入口时刻）；host = LAPTOP-54A5IK37；session = `408f3865-9c45-4366-acac-1a32853ca1ff`（本会话，无条件保留）
- 数据面：dsh · `session_source=dsh` · `worktree_source=git`（E3 / 注册表对账记 `N/A（无注册表）`）· `changes_source=cli` · `idle_source=file-mtime`；三态原值：`changes=ok(cli) · sessions=ok(dsh) · attribution=ok(ok)`；另 `target_branches=ok(observed) · stashes=ok(git) · worktrees=ok(git)`
- `inventory_source=self-run:<dev-notes/analysis/ 无 worktree-audit 报告（glob 未命中），自跑 worktree_inventory.py>`
- `inventory_scope`：全量（未收窄）
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）等契约小节；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：references/governance-standards.md 2.6
- 会话闲置阈值：2 天（取源：`.dsh/andops.yaml` `skills.and-env-tidy.idle_days: 2`，已声明）

## 要点（先看这里）

- 需要你处理：0 项新增人工动作——可删候选 11 条经一次授权（2026-11-22 08:57）+ `dry_run` 预览后已删 10 条；剩余 2 类 `blocked-host` 为既有缺陷复现（F-138 子会话归档通道 ×12、`ab45186e` 删除通道 session-live ×1），均留痕下轮复查
- 本轮动作：固化 0 / 清理 0 / 回收 15（dsh：3 条归档成功 + 12 条子会话通道不可用）；已归档可删候选删除 10 / 11
- 未完成 / 异常：无停止级异常；环境代码对象面全收敛（本地仅 master 一棵树、0 feature 分支、0 在途 change、0 孤儿、0 stash）；目标机分支残留 1 条（orphan-merged，F-141 场景）交 discard 乙档

## 总览（一行一会话）

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×50（明细见「会话明细」） | M | master | - | 活跃 35 / 闲置 15 | 保留 35 / 回收（dsh 归档）15；当前会话无条件保留 |

- 本地工作树仅剩 master 一棵（`git_worktrees=1`、`feature_branches=0`），无迭代 worktree；游离态固化对象 = 0。
- 盘点 `projectID` 为空（dsh 宿主缺陷候选，同族 F-95 归属解析面）——不影响 Step 0 / classify 判定，记因不掩盖。

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| - | - | - | - | 无（本地无无会话 worktree / 分支 / 残留目录） |

## 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| - | - | - | -（空集：openspec changes=0、feature_branches=0，无未合并对象） |

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| - | - | -（空集：`kubectl get ns` 全 8 个 ns 均无 andops 前缀 / 归属标注，andops 派生 ns 为零；`mynewapi-master` 属他项目，前缀不匹配 → 未归类保守保留，不在本项目处置面） | - |

## 已合并载体残留（无主）

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| - | - | - | -（本地空集：唯一 worktree=master 自保护；目标机工作树仅 bare + master，空集） |

## 目标机分支残留（无主）

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| feature/reclaim-and-fingerprint-scope | orphan-merged | `c939777ed2a200a311c2e9b5993e1ac1abb9e587` | 主回收未执行：昨夜 admit 删目标机工作树后 bare 分支 ref 遗留，`branch -d` 因目标机基线落后（master `8bd1d6f1` 为合并前尖端）误拒——F-141 在册场景；该尖端已并入本地 master（`merge-base --is-ancestor` 成立），乙档候选交 `and-feature-discard`，待 F-141 裁决后处置 |

- 数据面 `target_branches_source=observed`（ssh 只读 `show-ref --heads` 实测 2 条：master + 上行残留）；**候选 ≠ 授权**，本 skill [禁止] 删除。

## 已归档会话（可删候选）

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 18778bb5-9411-4fa4-ad4a-f0d02ee66c55 | 好——草案直接贴在下面（代 | D:/code/andops | 0 KB（存储目录已在盘上不存在） | >2 |
| 25494f08-3a79-4ae5-ab3c-a8b289aa5b2d | 非代码改动工作树跳过测试 | D:/code/andops | 0 KB（同上） | >2 |
| 38fe3781-db82-4804-82a7-95e0cbe76d12 | Feature Admit Command | D:/code/andops | 0 KB（同上） | >2 |
| 82d97f82-2015-4c8c-b142-7a18ddddade1 | Feature Admit Command | D:/code/andops | 0 KB（同上） | >2 |
| ab45186e-9ced-47d8-b75e-c47e95a2da4d | Work item dispatch command | D:/code/andops | 0 KB（同上） | >2 |
| b9b9ec0e-6ee7-4a81-a9c5-caf08d7739e4 | - | D:/code/andops | 0 KB（同上） | >2 |
| d1e56862-e41b-4f8d-84d9-36546073f6ba | - | D:/code/andops | 0 KB（同上） | >2 |
| e679730d-0d68-4240-bc2b-3d51cf3c284d | - | D:/code/andops | 0 KB（同上） | >2 |
| 4055b7b1-c54f-4d90-8872-bc33487468c7（本轮新归档） | 确认后续并行迭代 | D:/code/andops | 0 KB（dry_run 实测存储目录存在、微量） | >2 |
| 75a6c375-a5b9-4b85-a064-2c8103b3ee00（本轮新归档） | /and-workitem-ledger ## 一、「待立 | D:/code/andops | 0 KB（同上） | >2 |
| e3d1e1e7-252d-4a13-9833-27cdc3217292（本轮新归档） | 新增 skill 合并后未生效原因 | D:/code/andops | 0 KB（同上） | >2 |

- **已归档会话（可删候选）**：**契约小节**——11 条均为 master 纯会话（无代码载体，代码工作已入 git 前提天然满足）。**授权与执行**：一次人工授权（2026-11-22 08:57，批清单 11 条）→ `dry_run` 预览 11 条（10 条就绪 / 1 条被拒）→ 实删 **10 条**（session-directory / projection-cache / workspace-accounting / archive-registration 四面全清）；`ab45186e` 实删被宿主拒绝（`session-live`：仍加载在宿主内存）→ 保留，已复查 1 轮，下轮复查。`archived_sessions_source=observed`。
- 上轮补记：`session-663e6b84`（昨夜 admit 归档拒绝的 cache 幽灵记录）本轮 dsh 源会话清单中**不存在**（50 条无此 id）——幽灵仅存在于宿主 cache 清单面，dsh 登记域无此对象；维持 F-95 去向，无需复查轮次累计。

## stash 残留

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| - | - | - | -（空集：`stashes=0`，`stashes_source=git`） |

## 生命周期对象清单

> C 表（tidy 阶段只读既有 C 实例 + 本轮会话对象行）：迭代 `2026.11.20-reclaim-and-fingerprint-scope` 的 C 表为昨夜 admit 收口的冻结快照（20 行，全部终态），tidy 不回改。本轮会话对象行如下（动作后终态）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tidy-session-arch-1 | session | session-4055b7b1-c54f-4d90-8872-bc33487468c7（top-level） | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档（wait_cleanup_ms=15000）；F-95 幽灵尾件随删除清偿 | null | null | null |
| tidy-session-arch-2 | session | session-75a6c375-a5b9-4b85-a064-2c8103b3ee00（top-level） | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档 → 经授权已删除（四面全清） | null | null | null |
| tidy-session-arch-3 | session | session-e3d1e1e7-252d-4a13-9833-27cdc3217292（top-level） | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档 → 经授权已删除（四面全清） | null | null | null |
| tidy-session-deleted | session ×10 | 18778bb5 / 25494f08 / 38fe3781 / 82d97f82 / b9b9ec0e / d1e56862 / e679730d（既有归档面 7）+ 4055b7b1 / 75a6c375 / e3d1e1e7（本轮归档 3） | ephemeral | host | tidy | deleted | delete-session | - | 一次人工授权（2026-11-22 08:57）+ dry_run 预览 + `delete_session` 实删；master 纯会话零丢失面 | null | null | null |
| tidy-session-blocked-sub | session ×12 | 04d5451e / 28f3d2d9 / 2c4c8f19 / 36a01313 / 4979ad8f / 4fc3f393 / 927cf4c4 / 9732692b / a906fac2 / cf8b7477 / db56398b / fbff5a8e（父 0166fc5e ×9 / d88f0b78 ×3） | ephemeral | host | tidy | blocked | archive-session | archive-session | archive_session 拒绝（session/not-found：子会话父已不在宿主账，通道不可用）——F-138 在册实测复现（12/12 与其登记清单一同构）；已复查 1 轮（首次 20261121-191500） | blocked-host | null | null |
| tidy-session-blocked-live | session | session-ab45186e-9ced-47d8-b75e-c47e95a2da4d | ephemeral | host | tidy | blocked | delete-session | delete-session | delete_session dry_run 拒绝（session-live：仍加载在宿主内存）→ 保留；已复查 1 轮 | blocked-host | null | null |
| tidy-session-current | session | session-408f3865-9c45-4366-acac-1a32853ca1ff（本会话） | ephemeral | host | tidy | kept | audit | - | 执行治理的当前会话无条件保留（会话 id 级保护） | null | null | null |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs（dev-notes/**/test-reports/**/runs） | 13,667,658 | 1,963 | 12,582,912 | **true** | 0 |
| raw_manifest | 16,149 | 1 | 1,048,576 | false | 44 |
| events | 224,259 | 1 | 2,097,152 | false | 199 |
| archive | 5,035,850 | 1,402 | 8,388,608 | false | 26,111 |

- `any_over=true`：runs 超线（13.7 MB > 12.6 MB 预算，1963 件）——经台账写通道登记观察项 F-142（登记不阻断，软监控）；[禁止] 历史重写瘦身（红线），处置走增长面（外置 / 归档 / 清理）。

## 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| 4055b7b1-…（F-95 幽灵尾件） | 闲置 | >2 | recycle → 已归档 → 经授权已删除 |
| 75a6c375-… | 闲置 | >2 | recycle → 已归档 → 经授权已删除 |
| e3d1e1e7-… | 闲置 | >2 | recycle → 已归档 → 经授权已删除 |
| 04d5451e / 28f3d2d9 / 2c4c8f19 / 36a01313 / 4979ad8f / 4fc3f393 / 927cf4c4 / 9732692b / a906fac2 / cf8b7477 / db56398b / fbff5a8e（子会话 ×12） | 闲置 | >2 | recycle → 归档通道不可用（session/not-found，F-138 在册复现）→ 保留，已复查 1 轮 |
| ab45186e-… | 闲置 | >2 | recycle → 已归档（昨夜 admit）→ 删除被拒（session-live）→ 保留，已复查 1 轮 |
| 其余 34 条 + 当前会话 408f3865 | 活跃 | ≤2 | keep（保留；当前会话另有无条件保护） |

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| - | - | - | - | -（无游离态 worktree：本地仅 master 一棵树） |

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| session | 18778bb5 / 25494f08 / 38fe3781 / 82d97f82 / b9b9ec0e / d1e56862 / e679730d / 4055b7b1 / 75a6c375 / e3d1e1e7（10 条） | 已删除（一次授权 + dry_run 预览 + `delete_session`；四面全清） |
| session | ab45186e | 保留（宿主拒绝 session-live；已复查 1 轮） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|------|-------------|----|---------|
| - | - | -（空集：目标机仅 bare + master 工作树） | -（空集：无 andops 派生 ns） | -（prune --dry-run 候选=空集，零镜像清单） |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| - | - | - | - | 无机器岗 registry 画像输入（本轮未提供线下画像）→ 本节记「未观测（无画像输入）」；入口 `prune --dry-run` 实测候选=空集（`not_applicable`，零镜像清单） |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话（top-level） | 4055b7b1 / 75a6c375 / e3d1e1e7 | >2 | 已归档（dsh，wait_cleanup_ms=15000）→ 经授权已删除 |
| master 会话（已归档面存量） | 18778bb5 / 25494f08 / 38fe3781 / 82d97f82 / b9b9ec0e / d1e56862 / e679730d | >2 | 已删除（一次授权 + dry_run + delete_session） |
| master 会话（已归档面存量） | ab45186e | >2 | 保留（宿主拒绝 session-live；已复查 1 轮） |
| master 会话（子会话 ×12） | 04d5451e 等（父 0166fc5e ×9 / d88f0b78 ×3） | >2 | 通道不可用（archive_session 拒绝 session/not-found，F-138 在册复现）；已复查 1 轮（首次 20261121-191500） |

### 保留

| 对象 | 原因 |
|------|------|
| M（master worktree） | 执行入口自保护 |
| 活跃会话 34 条 + 当前会话 408f3865 | 闲置 ≤ 阈值 2 天；当前会话另有无条件保护 |
| 子会话 ×12 + ab45186e | blocked-host（F-138 / session-live），下轮复查 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| - | - | -（无） |

### 异常

| 停止点 | 原因 |
|--------|------|
| - | -（无停止级异常） |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| e2e-full-225330.log | 目标机 `/root/.andops/tmp/` | 439 B | 人 | 人处置（昨夜 admit 轮 e2e 取证遗留，内容已入收口报告 20261121-223138） | 下轮该节记「已处置」 | 首次 |
| admit-ev-20261118-115210 / anchor / contract-ev / myagent / mynewapi / check-pre.err / deploy-master-*.log ×2 | 目标机 `/root/.andops/tmp/` | 176 KB 合计 | 未归类 | 保留待归类（F-100 在册：一次性域历史残留无清理路径，归 `extend-once-domain-reclaim` 裁决） | 下轮仍记「未归类」并附一次归类建议 | 在册复现 |
| `]*` / backups / save101.sh / toolhive.tar / work | 目标机 `/root/` home 根 | 未测得（非 andops 落点） | 未归类 | 保守保留 + 标注（非本项目产物或机器域对象，不动手） | 下轮复核归类 | 首次 |

- 依据：目标机只读盘点（`ls`）+ owner 三分；**本 skill [禁止] 自行删除**，清理归物主（入口 `prune` 或人）。

## 图例

- 短把手：M = `D:\code\andops`（master worktree 完整路径）。
- 会话：ses_… ←→ title（本轮明细行用 id 前缀 8 位指代全 id，全量见「已归档会话（可删候选）」与 C 表行）。

**最后更新**：2026-11-22
**版本**：1.1（结果节补落：回收 15 条实测结果、删除 10/11 授权执行、C 表回填、游离物节；总览判定未改写，要点按实测数字刷新）
