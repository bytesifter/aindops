# worktree 环境治理报告 20261125-144000

- 时间：2026-11-25 14:40:00（总览基线）/ 14:44（结果补落）
- 应用：andops（dsh 源链解析 projectID 为空，按 master-dir 命名空间 `andops` 锚定）
- 执行入口：D:/code/andops（master worktree）
- 数据面：dsh / session_source=dsh / worktree_source=git / idle_source=file-mtime；changes=ok · sessions=ok · attribution=ok · target_branches=ok · stashes=ok(local=git; target=observed) · worktrees=ok
- 盘点取源（inventory_source）：self-run:最近一份 worktree-audit 报告为 2026-11-16-worktree-audit-closeout-inflight（9 天前，不覆盖 admit 后环境），本轮自跑全量盘点（`inventory_scope=full`）
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已归档会话 + 目标机游离工作树 + stash；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：governance-standards.md v2.7
- 会话闲置阈值：2 天（取源：dsh `idle_source=file-mtime`）
- entry_fingerprint：branch=`master`；worktree=`D:/code/andops`；host=本机；session=`session-c7f97875-ba27-4509-87f7-51c8ab573499`
- 快照说明：盘点基线 14:40（HEAD `fb0396d6`）；14:43 并发提交 `cecbd539` 修复 F-115 误入 D 册索引；本轮环境动作在 14:40 快照上执行，报告提交在 `cecbd539` 树上。

## 要点（先看这里）

- 需要你处理：18 个本轮新归档会话（下轮删除授权）；15 条子会话 `blocked-host`（F-138）；目标机 2 个非注册目录 + 3 条 stash 待 discard；目标机 home 游离物待物主确认；`runs` 体积超线 27.7%（F-137 / F-142 待修）。
- 本轮动作（结果）：判定 50 个闲置会话——18 个 top-level 已归档、32 个子会话 `session/not-found`（复点后 15 条 blocked-host、10 条转活跃保留、7 条随父会话记录联动移除）；删除既有归档会话 22 个（dry_run 22/22 通过）；固化 0 / 清理 0 / 环境回收 0（ns / 镜像空集）。
- 未完成 / 异常：15 条子会话阻塞（宿主无 top-level 归档通道）；目标机 2 个非注册目录与 3 条 stash 未删（交 discard）；master 工作区并发进程未跟踪临时件保留。

- 动手前基线：68 会话 / 50 闲置 / 22 已归档；结果：43 未归档 + 18 新归档；22 删除。

## 总览（一行一会话）

> 行键＝会话；master 会话（N:1）折叠。明细见「会话明细（裁决摘要）」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×43（未归档） | M | master | 0 | 活跃 28 / 子会话阻塞 15 | 28 保留 / 15 blocked-host |
| master 会话 ×18（已归档） | M | master | 0 | 已归档 | 下轮可删候选 |
| M（当前会话） | M | master | 0 | 活跃 | 保留（当前会话落点，自保护） |

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| — | — | — | — | 无无会话本地对象（本地仅 master） |

- 孤儿记录对账：N/A（`worktree_source=git`，宿主无注册表；不以空表构造差集）。

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| — | — | — | 空集（无未合并对象；本地 feature 分支 0、change 0） |

## 派生残留（无主）

> **契约小节**（集群侧对账；归属分支已合并或消亡的 ns / 镜像 tag）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| — | — | 本项目 ns 空集（集群仅 default / ingress-nginx / kube-* / monitoring / mynewapi-master；`andops-*` 0 个） | -> |

## 已合并载体残留（无主）

> **契约小节**（乙档候选来源）：主回收后仍残留的已合并 git 载体。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| — | — | — | 空集（远端 / 目标机 / 本地 feature 分支与工作树均已在 admit 回收） |

## 目标机分支残留（无主）

> **契约小节**：目标机 bare 仓中无工作树承载的分支 ref。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| — | — | — | 空集（仅 `master` 被基准工作树占用） |

## 已归档会话（可删候选）

> **契约小节**：已归档 ≠ 已删除；本节列**本轮新归档 18 个**（基线 22 个已于本轮删除，见动作结果）。删除须下轮批清单 + 一次人工授权。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 147c3719-8e2b-4b76-94b0-8481a961af01 | Admit feature command | D:/code/andops | 1.27 MB | 2.98 |
| 1f014737-fa9a-4a24-91a3-82c450efba74 | 记录内核与业务定制需求 | D:/code/andops | 0.24 MB | 2.08 |
| 234c2d25-5361-4698-8f2e-5896f527b899 | Feature admit command | D:/code/andops | 0.74 MB | 2.68 |
| 37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | 排查workitem-dispatch技能问题 | D:/code/andops | 2.64 MB | 4.18 |
| 408f3865-9c45-4366-acac-1a32853ca1ff | Feature Admit Slash Command | D:/code/andops | 1.30 MB | 3.22 |
| 41091d36-ff5b-452e-bbbb-468ca646b2da | Tidy Environment Variables Command | D:/code/andops | 0.82 MB | 2.12 |
| 43195a7f-4456-494a-963a-936eb43c0002 | 探讨项目是否已经过时 | D:/code/andops | 0.56 MB | 2.64 |
| 5ec61de3-438e-497a-a33d-42250e7a3bc4 | 机器24小时耗电量估算 | D:/code/andops | 0.12 MB | 2.63 |
| 72a9953b-3236-4751-8374-bab539af90e1 | Feature admit command | D:/code/andops | 2.14 MB | 3.8 |
| 82b8dac3-12ea-461b-81a1-82b296843475 | andops会话回收与worktree清理 | D:/code/andops | 0.99 MB | 4.11 |
| 89cf1da4-6251-4985-ba5a-130e06a41779 | Feature Qualification | D:/code/andops | 0.04 MB | 3.68 |
| a2eb9703-d046-4c0e-a274-6b88e8181bbf | Worktree集成确认与优先级规划 | D:/code/andops | 0.43 MB | 2.09 |
| b17e8428-7361-4efe-ae37-fcc8fa3b299c | 会话未被回收的原因 | D:/code/andops | 0.84 MB | 2.94 |
| b3e80fe1-8fc4-4578-8029-fbeefbff559d | 项目内核与定制需求登记 | D:/code/andops | 0.04 MB | 2.09 |
| bc6b3e7e-7ce3-4447-a676-9c5224ccaa06 | 探索Agent与训推生态 | D:/code/andops | 0.13 MB | 2.87 |
| d4adb952-cf0c-4302-a83c-5f34b46ec285 | 查询该IP使用的网卡类型 | D:/code/andops | 0.56 MB | 2.63 |
| e4b35d86-b1ad-47ab-aac1-a7e8d2542929 | 高优先级需求与问题分组推进分析 | D:/code/andops | 0.93 MB | 3.8 |
| e87f0e4b-e651-4458-bf3a-cb7d6246d01b | 探讨5环粒度与缺失skill问题 | D:/code/andops | 1.37 MB | 4.22 |

## 目标机游离工作树（detached / 非工作树目录）

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| /root/.andops/worktrees/andops/dev-notes | 非注册目录 | - | - | 未判定（非注册目录） |
| /root/.andops/worktrees/andops/feature | 非注册目录 | - | - | 未判定（非注册目录） |

## stash 残留

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| 101 | stash@{0} | 9fe6d463ddbe14593d974d327207df67d34accd5 | 22 文件（On master: admit-T2 供给前目标机未跟踪证据（多数与 abb1b0e 同内容，e2e 一组为分歧件）） | 否（改动件不在排除 refs/stash 的可达集内） |
| 101 | stash@{1} | 58fb34eb4e36e09fecf61a57f6b0ffa54b5e38b1 | 19 文件（On master: admit-20261109-pre-ff-snapshot） | 是 |
| 101 | stash@{2} | cce9e868679669d8ee86ee44e1ada1f3dd132335 | 19 文件（On master: admit-20261108-pre-ff-snapshot） | 是 |

- 可还原判据：排除 `refs/stash` 的可达集内；`stash@{0}` 不可还原，附因入丢失清单；三条均交 `and-feature-discard` 甲档逐对象授权，本 skill 不执行 `stash drop`。

## 生命周期对象清单

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tidy-wt-master | local-worktree | D:/code/andops | ephemeral | repo | tidy | active | audit | - | 当前会话落点；untracked 临时件非本会话产物 | null | null | null |
| tidy-target-dir-dev-notes | target-worktree | 101:/root/.andops/worktrees/andops/dev-notes | ephemeral | machine | tidy | pending-reclaim | audit | reclaim | 非注册目录 8K（含 governance 历史件） | null | null | null |
| tidy-target-dir-feature | target-worktree | 101:/root/.andops/worktrees/andops/feature | ephemeral | machine | tidy | pending-reclaim | audit | reclaim | 非注册目录 4K（空目录） | null | null | null |
| tidy-session-deleted-1..22 | session | 22 个基线归档会话（见动作结果） | ephemeral | host | tidy | deleted | delete-session | - | dry_run 22/22 → delete_session 已完成；目录与投影 cache 均 removed | null | null | null |
| tidy-session-archived-1 | session | session-147c3719-8e2b-4b76-94b0-8481a961af01 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-2 | session | session-1f014737-fa9a-4a24-91a3-82c450efba74 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-3 | session | session-234c2d25-5361-4698-8f2e-5896f527b899 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-4 | session | session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-5 | session | session-408f3865-9c45-4366-acac-1a32853ca1ff | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-6 | session | session-41091d36-ff5b-452e-bbbb-468ca646b2da | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-7 | session | session-43195a7f-4456-494a-963a-936eb43c0002 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-8 | session | session-5ec61de3-438e-497a-a33d-42250e7a3bc4 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-9 | session | session-72a9953b-3236-4751-8374-bab539af90e1 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-10 | session | session-82b8dac3-12ea-461b-81a1-82b296843475 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-11 | session | session-89cf1da4-6251-4985-ba5a-130e06a41779 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-12 | session | session-a2eb9703-d046-4c0e-a274-6b88e8181bbf | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-13 | session | session-b17e8428-7361-4efe-ae37-fcc8fa3b299c | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-14 | session | session-b3e80fe1-8fc4-4578-8029-fbeefbff559d | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-15 | session | session-bc6b3e7e-7ce3-4447-a676-9c5224ccaa06 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-16 | session | session-d4adb952-cf0c-4302-a83c-5f34b46ec285 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-17 | session | session-e4b35d86-b1ad-47ab-aac1-a7e8d2542929 | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-archived-18 | session | session-e87f0e4b-e651-4458-bf3a-cb7d6246d01b | ephemeral | host | tidy | archived | archive-session | delete-session | archive_session 已归档；cleanup=unknown；下轮可删候选 | null | null | null |
| tidy-session-blocked-1 | session | session-04d5451e-bd2f-4927-895f-1a61bed88161 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-2 | session | session-28f3d2d9-bae1-4296-ab59-94aa24cdc626 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-3 | session | session-2c4c8f19-0906-41fb-a6b2-abe442761aa4 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-4 | session | session-32623bf1-cb09-414c-80c2-34afbc6b6b12 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-5 | session | session-36a01313-5851-4085-9fc5-03d115879655 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-6 | session | session-4979ad8f-7c56-4e30-95f5-95f2537f3493 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-7 | session | session-4fc3f393-edb8-48e7-944e-1f44d075afef | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-8 | session | session-663e6b84-fbfd-4c29-a0e2-f926dc64f091 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-9 | session | session-927cf4c4-242c-4a86-ac81-72c1290bfae3 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-10 | session | session-96723cf8-cda5-4d01-989e-85d277e780fa | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-11 | session | session-9732692b-a30c-4456-9a5e-afe00a253047 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-12 | session | session-a906fac2-92d7-4050-a97a-4557c41f7ea8 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-13 | session | session-cf8b7477-222b-4708-911c-58bb82069786 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-14 | session | session-db56398b-aa01-447a-b4ed-9db7d7661d1d | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |
| tidy-session-blocked-15 | session | session-fbff5a8e-9beb-42e4-9b5c-ff12c90be643 | ephemeral | host | tidy | blocked | archive-session | archive-session | 宿主 session/not-found（子会话非 top-level，F-138） | blocked-host | null | null |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 16069997 | 2199 | 12582912 | true | 0 |
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 343622 | 1 | 2097152 | false | 323 |
| archive | 5496268 | 1528 | 8388608 | false | 27583 |

- `runs` over=true：本轮实测 16,069,997 B / 2,199 件，超预算 12,582,912 B（27.7%），连续第 4 轮超线；已由台账 F-137 / F-142（待修）登记观察项，本轮不重复登记，软监控不阻断。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| — | — | — | — | 本轮无 detached / 无会话游离态 |

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| — | — | 本轮无本地已合并载体可清理（admit 已收口） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| — | — | — | 无 andops ns | 空集（prune not_applicable） |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| andops | 0 | 0 | 0 | 空清单（零工作负载，`prune --dry-run` not_applicable） |

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| — | — | — | 无 feature 沙箱；50 个闲置 master 会话见「纯会话回收」 |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话（top-level） | 18 个（`147c3719` / `1f014737` / `234c2d25` / `37316b31` / `408f3865` / `41091d36` / `43195a7f` / `5ec61de3` / `72a9953b` / `82b8dac3` / `89cf1da4` / `a2eb9703` / `b17e8428` / `b3e80fe1` / `bc6b3e7e` / `d4adb952` / `e4b35d86` / `e87f0e4b`） | ≥2 天 | 已归档（cleanup=unknown） |
| master 会话（子会话） | 32 个 | ≥2 天 | 宿主拒绝 `session/not-found`（子会话非 top-level，F-138）；复点后 15 条 blocked-host、10 条转活跃保留、7 条随父记录联动移除 |
| 既有归档会话 | 22 个（id 见下表） | 已归档 | 已删除（delete_session；dry_run 22/22） |

- **已删除会话清单（22）**：
| 000b22dc-e2a4-443c-99a8-62d842105f68 | article 校验引擎修复 |
| 17b828cf-49b2-4e30-a5b9-83a52c7f35a1 | 会话生命周期裁决批 |
| 1b9f9969-8f41-4570-9bbe-2248b86621e0 | skill 契约形态对齐批 |
| 3e0381ba-5117-4011-9723-f94c376738e9 | skill输入能力与token消耗 |
| 44ffb62e-a6d7-48b7-99b2-806f3b759a3c | 将 deploy 改造为服务的讨论 |
| 47ace96e-78cb-47d7-a407-a8c34c6d23c1 | Feature admit command |
| 518cc668-64c4-4c8f-a44a-dabf362bbf9c | 批 1 |
| 7268df9b-e9b1-4590-b400-bf0b149a4e44 | Feature admit slash command |
| 7a476e85-05e4-4df5-9f33-1874f2752c7b | 迭代循环流程展示 |
| 8dd9abae-543e-40f0-83be-8969524d28ed | Observe machine command |
| 92822309-7567-4065-80b5-6b685f524514 | 评测 |
| 93bd2cfd-21b1-4304-a9d2-275d9429dcca | 文章规范迭代需求记录 |
| 961e1fc0-1d81-4d21-afd6-d63ac8b71d16 | OpenSpec 的 S3 存储方案探讨 |
| a32ae626-7c27-4978-8ec1-229f1166ae00 | 技能执行分支位置区分 |
| b283fc79-ca75-4e6a-97e3-875c04cdfe03 | 应用编译迁移K8s需求登记 |
| d6ae6484-f9fe-4a58-8430-a854ba18ac96 | 【temp】Workitem dispatch command |
| d8c0a595-8e17-4188-837e-a70c97d03da2 | A 指纹排除面收敛 |
| de90bfd8-8224-4f15-8448-8e19576b1e97 | 批 3 |
| df0c24da-1c61-4cf9-9089-56d7864c46e9 | 台账链可靠 + 规范面回写批 |
| f7f42110-da59-4028-9669-16c70f261fc7 | Prometheus监控疑似异常 |
| fd2358d0-a389-42a5-8052-e05bafafdf22 | 批 2 |
| 8b0f7f44-2ab8-4cf4-ba2f-72cf5462d688 | DSH 会话归档与工作树解耦 |

### 会话明细（裁决摘要）

| 会话 | 标题 | 状态 | 闲置 | 处置 |
|------|------|------|------|------|
| 0ce80ae8-269b-40a6-9e45-f5cc154191df | 你在 AndOps 仓库的批次工作树 | 活跃 | keep |
| 0e8b0437-de93-4a13-8ec2-02ff0101ccc8 | 你是 and-feature-assess 的语义判 | 活跃 | keep |
| 0f1c1df1-eeeb-4337-9412-06222126d1d1 | 你是只读一致性核对代理。工 | 活跃 | keep |
| 11141ad5-f7d5-4a7c-a2cb-a9a2cd195502 | 你是只读一致性核对代理。工 | 活跃 | keep |
| 151a2f46-1ea7-4174-b910-60a1b823de42 | 你是 and-feature-assess 的语义判 | 活跃 | keep |
| 1e948d3b-2697-47be-a786-d7a61a36fe5f | 你是 AndOps 仓库的内容面审计 | 活跃 | keep |
| 324d369c-fb4f-4c15-91e1-c235ae14f48d | 你是只读一致性核对代理。工 | 活跃 | keep |
| 3f3a7c61-aec2-4d62-bd30-42486ea8041f | 你在 AndOps 仓库的批次工作树 | 活跃 | keep |
| 47916695-b957-4f82-aab8-3637a4315898 | 你是只读规范审计执行者，禁 | 活跃 | keep |
| 50498f82-933c-4a28-91cf-994f6ef70776 | 你在 AndOps 仓库的批次工作树 | 活跃 | keep |
| 674bdb3a-3e0b-4fbb-ac2e-63d6c98ee133 | 你是只读设计文档审计执行者 | 活跃 | keep |
| 6d358302-d5d3-47e2-b914-9b783790c206 | 你在 AndOps 仓库的批次工作树 | 活跃 | keep |
| 6dd58906-d1a7-419e-b28a-327c880e53b9 | 你是 AndOps 仓库的台账写者子 | 活跃 | keep |
| 6f9c3f37-eec1-401f-a0af-a62738394d2f | 你是只读一致性核对代理。工 | 活跃 | keep |
| 74955d65-d553-4289-b9aa-ba3c95096e12 | 你在 AndOps 仓库的批次工作树 | 活跃 | keep |
| c29b1cef-e4df-4153-9ff3-a516f1d58ad1 | 你是 AndOps 仓库的台账写者子 | 活跃 | keep |
| ee22108e-454d-4890-bd30-0e6487e8cf19 | 你是 and-feature-assess 的语义判 | 活跃 | keep |
| fd22d317-eb8b-4f9c-a930-586bb6bc7bf0 | 你是规范体系审计代理（and-nor | 活跃 | keep |
| 1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63 | /openspec-explore 先给结论：**作 | 活跃 | keep |
| 234b3cb2-858e-4530-b0ab-c8aa4166de93 | 规划中缺少度量类工作 | 活跃 | keep |
| 4fe04082-bb69-46b6-bd92-4d3926986aba | Feature Admit Command | 活跃 | keep |
| 9dc9c853-9d12-44f7-974f-223b2abbff13 | 在worktree继续未完成任务 | 活跃 | keep |
| a09355b8-859a-463c-8ce4-0007b05a91c9 | OpenSpec 未落地需求排查 | 活跃 | keep |
| bc50ba12-6e8a-42b5-aef3-a7babc0c3da9 | agents.md索引方式是否过时 | 活跃 | keep |
| c7f97875-ba27-4509-87f7-51c8ab573499 | Feature admit command | 活跃 | keep |
| c9952e25-2695-46ce-b27f-9d9e03c511ca | 记录三件套目录结构问题 | 活跃 | keep |
| d700a4be-3f80-4fac-9d68-83cc13aced76 | 排查测试报红原因与解决 | 活跃 | keep |
| f0da43df-3106-481b-a5c6-9e1b7e1516bf | Work item dispatch command | 活跃 | keep |
| （15 条子会话） | — | blocked-host | ≥2 天 | archive-session 通道不可用（F-138） |

### 保留

| 对象 | 原因 |
|------|------|
| M（master worktree） | 当前会话落点 + 并发进程未跟踪临时件，非 tidy 产物 |
| 28 个活跃 master 会话 | 闲置 < 2 天，阈值内 |
| 15 条子会话 | `blocked-host`：宿主 `archive_session` 无子会话通道（F-138） |
| 3 条目标机 stash | 交 discard 甲档逐对象授权，tidy 不执行 |
| 2 个目标机非注册目录 | 交 discard 乙档 / 人判，tidy 不删除 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| — | — | 无 |

### 异常

| 停止点 | 原因 |
|--------|------|
| 会话（子会话） | 32 条子会话 `archive_session` 返回 `session/not-found`（非 top-level）；复点后 15 条 blocked-host、10 条转活跃保留、7 条随父记录联动移除；F-138 同族 |
| 盘点 | 最近一份 worktree-audit 报告为 2026-11-16（9 天前），不覆盖当前环境，改自跑全量盘点 |
| 工作区 | 并发进程未跟踪临时件（`.dsh/tmp-plan*.json` / `.dsh/tmp_*.py` / `.dsh/tmp-sim/`），本会话不清理 |
| 台账（已消解） | 快照后并发提交 `cecbd539` 修复 F-115 误入 D 册索引；本轮复跑 `check_issue_ledger` / `check_demand_backlog` / `precommit` 全绿；非本轮环境动作 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| toolhive.tar | /root | 32,384,000 B | 未归类 | 保留待归类 | 不为同值空值 | 首次 |
| backups/ | /root/backups | 目录 | 人 | 人处置（物主确认） | 下轮记已处置 / 保留（人判） | 首次 |
| save101.sh + `]*` + .debug | /root | 小文件 / 目录 | 人 | 人处置 | 下轮记已处置 / 保留（人判） | 首次 |
| .andops/tmp/anchor | /root/.andops/tmp/anchor | 473M | 入口 / 未归类 | 保留待归类（缓存） | 下轮记已处置 / 保留（人判） | 首次 |
| .andops/backup/evidence-20261118-222358 | /root/.andops/backup | 596M | 人 / 入口 | 人处置（物主确认） | 下轮记已处置 / 保留（人判） | 首次 |

## 图例

- 短把手：M = D:/code/andops（master worktree 完整路径）。
- 会话：session-<uuid> ←→ 标题（完整标题见盘点 JSON）。

**最后更新**：2026-11-25
**版本**：1.0
