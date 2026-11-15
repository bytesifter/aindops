# worktree 环境治理报告 20261115-164949

- 时间：2026-11-15 16:49:49（快照时刻；只读复核至 16:56）
- 应用：未解析出 40 位 projectID（`project_id_source=dsh`，会话面经 projcache 命中 45 条；注册表面无）
- 执行入口：`D:/code/andops`（master worktree）
- 数据面：dsh（`session_source=dsh` / `worktree_source=git` / `idle_source=file-mtime`；宿主 CLI 版本 N/A（dsh 无版本取数口径））
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.3
- 会话闲置阈值：2 天（取源：dsh `idle_source=file-mtime`；来源：项目声明 `.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days`）

## 要点（先看这里）

- 需要你处理：3 项 — ① 目标机 22 棵已合并工作树 + 本地 5 棵工作树 / 1 条孤立分支待乙档批量回收（交 `and-feature-discard`）；② 20 条闲置 DSH 会话待你经宿主 UI 归档（本 skill 无会话删除能力）；③ `feature/closeout-refactor` 现场 17 处未提交新工作归 `and-feature-qualify` 固化。
- 本轮动作：固化 0 / 清理 0 / 回收 0（含纯会话 0）——本 skill 只读审计，代码对象删除归 `and-feature-admit`（主回收）与 `and-feature-discard`（兜底）。
- 未完成 / 异常：无异常；master 工作区 1 处 CLI 生成物待 `and-feature-admit` 收口。

## 总览（一行一会话）

> 行键＝会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| `master 会话 ×45`（明细见「会话明细」） | M | master | - | 活跃 25 / 闲置 20 | 活跃保留；闲置 20 条待归档（`N/A（dsh 不支持 会话删除）`，交人经宿主 UI） |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | feature/add-dsh-state-reader | 无会话残留；已并入 master 且干净，change `add-dsh-state-reader` 已归档全勾（26/26） |
| worktree | W2 | W2 | feature/add-session-archive-handoff | 无会话残留；未并入 master（领先 1），change 13/13 完成 |
| worktree | W3 | W3 | feature/machine-pinning-guard | 无会话残留；已并入 master，18 处未跟踪为过期副本（L2.5 定谳，内容与 master 同路径 blob 相等） |
| worktree | W4 | W4 | dsh-bf4c3105-6c56 | 无会话残留；已并入 master，4 处未跟踪为已归档 change 的文档副本 |
| worktree | W5 | W5 | feature/closeout-refactor | 无会话残留；分支尖端已并入，但 17 处未跟踪为**真实新工作**（4 个 change 立项产物 + 1 份采集报告） |
| worktree | W6 | W6 | feature/retire-fallback-evidence-face | 无会话残留；已并入 master 且干净，change 已归档全勾（18/18） |
| worktree | W7 | W7 | feature/unify-lifecycle-object-list | 无会话残留；已并入 master 且干净，change 已归档全勾（34/34） |
| branch | `dsh-c51d59cd-9b35` | - | dsh-c51d59cd-9b35 | 孤立分支（无工作树承载，W5 目录 checkout 的是 `feature/closeout-refactor`）；尖端已并入 master |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| W2 | worktree | add-session-archive-handoff | 待合并（领先 master 1 个提交，change 13/13 完成；分支未推送，正视作在飞迭代 → 交 `and-feature-admit` 门禁） |
| feature/add-session-archive-handoff | branch | add-session-archive-handoff | 待合并（同上；与 W2 为同一对象的两面） |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| 空集（无 `andops` 前缀 ns、无 `*-ns-owner` 归属标注） | - | 经 ssh 目标机只读 `kubectl get ns -o json`：8 个 ns = default / ingress-nginx / kube-node-lease / kube-public / kube-system / local-path-storage / monitoring / mynewapi-master；`mynewapi-master` 属他项目且无本项目归属标注 → 未归类保守保留 | - |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收（`and-feature-admit` 生命终点）之后仍残留的**已合并 git 载体**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**（远端删除不可回滚，SHA 是索引）。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1 `.agents/worktrees/add-dsh-state-reader` | local-worktree | `9b2efebe4669ad34172a1a88d5b107705db23a10` | admit 主回收未执行（会话未归档）；干净、无未跟踪，可由 git 还原 |
| W6 `.agents/worktrees/retire-fallback-evidence-face` | local-worktree | `29302f48058eb13227f2a66d2ee629e64e7063d6` | admit 主回收未执行（会话未归档）；干净、无未跟踪，可由 git 还原 |
| W7 `.agents/worktrees/unify-lifecycle-object-list` | local-worktree | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | admit 主回收未执行（C 表 `local-worktree` = `blocked` / `blocked-human`：会话 97b44bbc 待归档）；干净，可由 git 还原 |
| W3 `.agents/worktrees/dsh-712307ae-1487` | local-worktree | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 18 处未跟踪为过期副本（目录名 `D<U+F03A>codeandopsdev-notesgovernance20261114-092523 2`，19 件逐件对照 master 同路径 blob 相等；`suites.log` 与 master 盘上件字节相同）→ 可由 git 还原 |
| W4 `.agents/worktrees/dsh-bf4c3105-6c56` | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 4 处未跟踪为已归档 change 的文档副本（`fix-contract-test-ns-leak` 3 件 blob 相等，`tasks.md` 仅勾选态与 BOM 差异）→ 可由 git 还原 |
| `dsh-c51d59cd-9b35` | local-branch | `a99951fa16fc5c75ee229b98f4d804037143215c` | 孤立分支未删（无工作树承载；尖端已并入，ahead 0 / behind 27）；无未跟踪，可删 |
| `feature/add-dsh-state-reader` | local-branch | `9b2efebe4669ad34172a1a88d5b107705db23a10` | 仍被 W1 checkout，分支删除前提未满足；已并入 |
| `feature/retire-fallback-evidence-face` | local-branch | `29302f48058eb13227f2a66d2ee629e64e7063d6` | 仍被 W6 checkout；已并入 |
| `feature/unify-lifecycle-object-list` | local-branch | `6d7e69db7a74f4119300254d42b6e36e3d8ae910` | 仍被 W7 checkout（C 表 `local-feature-branch` = `blocked` / `blocked-human`）；已并入 |
| `feature/machine-pinning-guard` | local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 仍被 W3 checkout；已并入 |
| `dsh-bf4c3105-6c56` | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 仍被 W4 checkout；已并入 |
| `feature/closeout-refactor` | local-branch | `cea6a2a08ef72a7691dd6667a4f55fd16bb3e2d8` | 仍被 W5 checkout（该现场有未提交新工作，分支保留至固化完成）；已并入 |
| 目标机 `feature/add-capability-unit-selection` | target-worktree | `5259e655e4de9afbd26fc140467b1b6027eee864` | admit 主回收未执行（目标机工作树 13 处未跟踪待还原性核查）；尖端已并入 |
| 目标机 `feature/add-concept-docs-norm` | target-worktree | `983bad991bf5ddcb528db712cf3ec1b9981d05f4` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `feature/add-g3-reverify-guidance` | target-worktree | `2702ed0f7d8d688b086aad4782c8d7efc170c85e` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `feature/add-prose-style-norm` | target-worktree | `1998bd02c721fa1758ef22fe64e8c6e0f16b0d89` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `feature/add-runner-go-image` | target-worktree | `9fcff4817c699d8c381ff456e8b8fa0aa680ad70` | 同上（8 处未跟踪）；尖端已并入 |
| 目标机 `feature/audit-qualify-admit-materials` | target-worktree | `0e9ccffd05fb95e4268c07124ff5914743563ada` | 同上（3 处未跟踪）；尖端已并入 |
| 目标机 `feature/converge-dev-notes-strata`（detached） | target-worktree | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 游离态纯残留但 31 处未跟踪待还原性核查；HEAD 已入 master，无工作丢失 |
| 目标机 `feature/define-andops-2x` | target-worktree | `8c90e024138fafb99ba425cb5a65d0d9835187a5` | 同上（15 处未跟踪）；尖端已并入 |
| 目标机 `feature/define-audience-faces-converge-templates` | target-worktree | `a07af17a3e7dae366de741ffb1ea02da1d981978` | 同上（19 处未跟踪）；尖端已并入 |
| 目标机 `feature/enforce-branch-change-binding` | target-worktree | `279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `feature/fix-ev-root-clobber-in-verb-test` | target-worktree | `6965ddae7c467a66747861fbb6c285147fef42d9` | 同上（6 处未跟踪）；尖端已并入 |
| 目标机 `feature/fix-integration-evidence-integrity` | target-worktree | `b510faf8f013ef054925350110128ff87d83f81f` | 同上（29 处未跟踪）；尖端已并入 |
| 目标机 `feature/fix-residue-and-merge-form` | target-worktree | `ab3b79e45fc4659e39125b096f34e7927d2452d2` | 同上（19 处未跟踪）；尖端已并入 |
| 目标机 `feature/fix-test-contract-audit-findings` | target-worktree | `dc254a9bb3fbae10fd864806890665c52cb3e655` | 同上（11 处未跟踪）；尖端已并入 |
| 目标机 `feature/issue-ledger-redesign` | target-worktree | `97e6f5921bae9bd643e61acb2ef929370bf7127e` | 同上（8 处未跟踪）；尖端已并入 |
| 目标机 `feature/machine-pinning-guard` | target-worktree | `44918771e526e921cda07ef30cfd7b433bf19698` | 同上（31 处未跟踪）；尖端已并入 |
| 目标机 `feature/rebind-andops-machine-101-temp` | target-worktree | `d51a36cf741fbcaf1fdb673af4480983e6a99a04` | 同上（32 处未跟踪）；尖端已并入 |
| 目标机 `feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | `9d5b60729d201bf3894bb5c268dfb1e075974f41` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `feature/retire-fallback-evidence-face` | target-worktree | `6e8043c6db1dc177c05b7ff925b336f91b9c925b` | 同上（24 处未跟踪）；尖端已并入 |
| 目标机 `issue-ledger-redesign` | target-worktree | `2cea432577da4af3c8a17262ae477b1116b600a5` | 同上（13 处未跟踪）；尖端已并入 |
| 目标机 `master-t2-20261115-001218`（detached） | target-worktree | `0f1d60b43b5a5e1201e308a515007ae412023793` | admit 集成验证一次性工作树未清（HEAD 已入 master，无工作丢失） |
| 目标机 `master-t2-20261115-103758`（detached） | target-worktree | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | 同上（HEAD 已入 master） |

- 目标机保留项：`~/.andops/worktrees/andops/master`（`c227bf9`，部署基准工作树，入口使用，不属残留）；bare 仓 `~/.andops/repos/andops.git` 同属部署基准。
- 远端 `feature` 分支残留：**空集**（`git ls-remote origin` 仅 `refs/heads/master`；昨日审计的 2 条远端旧分支已消失）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../_shared/references/lifecycle-object-contract.md` §四）：tidy / discard 只读本轮 C 实例行；`audit` / `delete` 动作结果回写对应行的 `state`。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| local-worktree | local-worktree | `D:\code\andops\.agents\worktrees\unify-lifecycle-object-list` | ephemeral | repo | tidy | blocked | reclaim | reclaim | `dev-notes/feature/2026.11.15-unify-lifecycle-object-list/lifecycle.json`（原态 admit 记 `blocked-human`：会话已归档或不存在） | blocked-human | null | null |
| local-feature-branch | feature-branch | `feature/unify-lifecycle-object-list`（本地半） | ephemeral | repo | tidy | blocked | reclaim | reclaim | 同上 C 实例（原态 `blocked-human`：仍被本地工作树 checkout） | blocked-human | null | null |
| session-97b44bbc | session | `97b44bbc-7580-44e9-beb9-76be5f74808a` | ephemeral | host | tidy | pending-archive | handoff | archive-session | 同上 C 实例；本报告「会话明细」（活跃 0.04 天） | null | null | null |

- 其余审计对象无 C 实例（`lifecycle.json` 仅本轮该迭代一份）：tidy 不虚构实例行，按 `N/A（qualify 未产出 C 实例）` 记。
- 本轮 `audit` 动作结果：上述两行 `blocked` 依据成立（W7 现场干净且已并入、会话未归档）→ 残留入「已合并载体残留（无主）」；session 行 `pending-archive` 与本报告待归档清单一致。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| 无（本地 8 棵工作树均有 checkout 分支，无 detached） | - | - | - | - |

- 目标机 `feature/converge-dev-notes-strata` 为 detached 现场，但其 HEAD `a9b2952b` 已入 master、无工作可丢 → 不执行固化，按「游离态纯残留」记入「已合并载体残留（无主）」交 乙档。
- feature 态固化归 `and-feature-qualify`：W5 现场 17 处未提交新工作本 skill [禁止] 动（见「保留」）。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | W1 / W3 / W4 / W6 / W7（本地 5 棵） | 未执行（本 skill 只读审计，代码对象删除归 admit / discard；清单交 乙档） |
| branch | 本地 6 条 + 目标机派生 0 条 | 未执行（同上） |
| session | 45 条 | 未删除（`N/A（dsh 不支持 会话删除）`；20 条闲置入待归档清单） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| W1–W7 / 目标机 22 棵 | 见「已合并载体残留（无主）」 | 未移除（只读枚举；交 乙档） | 空集（已观测：无 `andops` 前缀、无归属标注） | 空集（零工作负载项目无应用镜像候选） |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `andops/runner-go` | 1（`1.27`） | 未测得（registry 无尺寸接口） | 全部测试载体依赖（shared-runner） | 保留（基础 runner 镜像，清理由入口预热重建） |
| `andops/runner-node` | 1（`26`） | 未测得 | 同上 | 保留 |
| `andops/runner-python` | 1（`3.14`） | 未测得 | 同上 | 保留 |
| `andops`（应用镜像命名空间） | 0（`NAME_UNKNOWN`） | 0 | - | 无需清理（`deploy/project.yaml` 声明零工作负载、镜像清单为空） |

- 依据：目标机 registry 只读画像（`/v2/_catalog` + `/v2/<repo>/tags/list`，经 ssh 目标机回环直连）+ 本 skill 分支台账。
- **入口未暴露 `prune`**（`deploy.sh --help` 动词仅 build / up / check / test / smoke / recycle）→ 记原因，不执行；应用制品清理需入口扩展后再经人工确认执行。
- registry 内 `library/*`、`myagent/*`、`mynewapi/*` 属机器域基建与**他项目**，不在本项目范围，未计入。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| 无（W2 未合并但标题锚定会话活跃，判定修正为保留 → 见「保留」） | - | - | - |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 ×20 | 见「会话明细」（闲置列） | 2.01–4.00 天 | `N/A（dsh 不支持 会话删除）` → 产出待归档清单，交人经宿主 UI 归档；`archivedSessionIds` 复核：45 条均未归档（`archived` 全 false） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置（天） | 处置 |
|------|------|------|------|
| 7ece9a84-f391-4f7a-a91f-304904c78ea6 | 闲置 | 4.00 | 待归档 |
| 3cd7448c-e079-4033-b308-aafa725c6dc0 | 闲置 | 3.77 | 待归档 |
| 8290f9b3-be6f-47bf-a9d0-ed638874befe | 闲置 | 3.74 | 待归档 |
| 681d076a-a465-4c5f-975f-3a071970c030 | 闲置 | 3.31 | 待归档 |
| 3c806676-2b4e-4f9b-84c7-2650a1171424 | 闲置 | 3.31 | 待归档 |
| e46bed62-f856-4729-8342-a5209d927b6b | 闲置 | 3.05 | 待归档 |
| 3853e5c0-89f5-43bd-99f4-cf42cf91f759 | 闲置 | 2.99 | 待归档 |
| 7b5cf673-6dae-4787-ad7f-57ec1840dbc7 | 闲置 | 2.85 | 待归档 |
| 4750a892-2777-4e0f-be94-5531522c1577 | 闲置 | 2.74 | 待归档 |
| 050fd9e7-6511-4741-a5cd-48f4ee018488 | 闲置 | 2.30 | 待归档 |
| 7c6d851b-8fac-416f-ad67-eec4170b1068 | 闲置 | 2.24 | 待归档 |
| 96d4c3f1-ea78-4bc9-9474-6556f94fe5ef | 闲置 | 2.20 | 待归档 |
| 6c67ba93-cca5-41e4-9054-534d92dbe82d | 闲置 | 2.09 | 待归档 |
| 448237ef-ff04-48b3-ae0d-8b4486c77600 | 闲置 | 2.08 | 待归档 |
| acb2224f-3f0f-4d64-802a-bc3147280a80 | 闲置 | 2.08 | 待归档 |
| e6fc5fa2-59b2-4221-b286-1569e9e39abe | 闲置 | 2.08 | 待归档 |
| 0140ad42-6318-4a96-9336-07303770298b | 闲置 | 2.07 | 待归档 |
| bb033253-10c5-46d8-b83a-45c9c6c2f54a | 闲置 | 2.03 | 待归档 |
| 4531f963-119a-48e2-b6d8-2907b34069d1 | 闲置 | 2.01 | 待归档 |
| c57b6617-471d-47d5-abd3-20b53c39922a | 闲置 | 2.01 | 待归档 |
| 0315a9ec-533b-4f7e-a951-dd2959702579 | 活跃 | 1.96 | keep |
| 01a11e12-8061-4734-88ab-72575b49478c | 活跃 | 1.76 | keep |
| b59908da-369a-4660-a8c5-8f70e9a60265 | 活跃 | 1.75 | keep |
| 34f12d95-6482-4eb1-bb32-1c9c89eb0370 | 活跃 | 1.73 | keep |
| a0a96ec5-5f8f-4fc6-a8b5-cb315bd9106d | 活跃 | 1.28 | keep |
| c8250ef7-0571-48e2-8c7e-73c8a40ad301 | 活跃 | 1.26 | keep |
| 5a3779e1-6147-41f7-9a5b-8c657590e691 | 活跃 | 1.26 | keep |
| 97890db5-dff2-4029-8ed5-918a6dea7bd3 | 活跃 | 1.26 | keep |
| 361314cf-1870-4fad-a6ad-ac4b695fd3f7 | 活跃 | 1.26 | keep |
| b9b2645b-577d-4eb6-ba8a-442cea335904 | 活跃 | 1.20 | keep |
| 712307ae-5edb-41f6-88e7-6873b946d414 | 活跃 | 0.94 | keep |
| bf4c3105-78a5-4e9f-8af1-9e38288bf6fd | 活跃 | 0.94 | keep |
| 37d50d06-9588-43e8-92e5-e964fb47caf6 | 活跃 | 0.94 | keep |
| f77d3623-2684-4e6a-ae86-e94998c3fb6c | 活跃 | 0.94 | keep |
| c51d59cd-37de-4c4d-b315-66cc40838a8f | 活跃 | 0.33 | keep |
| 8355b5ec-3d39-4cd8-be88-ce3f1d2c02a2 | 活跃 | 0.31 | keep |
| f6b78954-5f36-4200-9075-71e755f5e71c | 活跃 | 0.26 | keep |
| 40286319-86be-4db4-b8cf-0b940d3072d7 | 活跃 | 0.25 | keep |
| 1810800c-ce3c-463d-b9f3-ccb97f23f78c | 活跃 | 0.25 | keep |
| 8b1bbf1e-ecc3-4960-ba7f-e057ef4d81f7 | 活跃 | 0.18 | keep |
| 64ddc259-1712-483e-907b-68ae9d4cbda4 | 活跃 | 0.12 | keep |
| 860a803d-dec0-40af-900b-b620bd08474f | 活跃 | 0.05 | keep |
| 97b44bbc-7580-44e9-beb9-76be5f74808a | 活跃 | 0.04 | keep（C 实例 `pending-archive` 待 admit 阶段复核） |
| 30c62d02-a35f-4fe5-b452-f6a98ca26cf3 | 活跃 | 0.01 | keep |
| b839f95e-4cab-4547-871d-ed7ba2734260 | 活跃 | 0.00 | keep（**当前会话**，会话 id 级无条件保护） |

### 保留

| 对象 | 原因 |
|------|------|
| M `D:/code/andops` | 执行入口自保护；工作区 1 处未跟踪 `norms/business/.andops-norms.json`（CLI 生成物）→ `owner=and-feature-admit` 收口，本 skill 不做 M 链提交 |
| W5 `feature/closeout-refactor` | **feature 态脏**（17 处未跟踪 = 4 个 change 立项产物 + 1 份采集报告，`openspec/changes/` 尚未入库）→ 归 `and-feature-qualify` 固化；本 skill [禁止] 对 feature 态固化 / 提交 |
| W2 `feature/add-session-archive-handoff` | 未合并 + change 13/13 完成 + 标题锚定会话 97b44bbc **活跃**（0.04 天）→ 引擎按「无会话」判 `recycle`，按存疑纪律修正为 `keep` + `pending_merge`（dsh projcache 把全部会话折叠到 master 目录，`无会话` 为数据面局限，非事实） |
| 目标机 `master` worktree（`c227bf9`）/ bare 仓 `~/.andops/repos/andops.git` | 部署基准，不属残留 |
| 目标机 ns `mynewapi-master` | 他项目对象且无本项目归属标注 → 未归类保守保留（[禁止] 臆断删除） |
| b839f95e（当前会话） | 当前会话无条件保护 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| 无 | - | - |

### 异常

| 停止点 | 原因 |
|--------|------|
| 无 | 本轮全部只读判定成功；未触发停止纪律 |

### 声明落点之外的游离物（只读清单 · 落点违规）

| 对象 | 位置 | 规模 | owner | 备注 |
|------|------|------|-------|------|
| `toolhive.tar` | 目标机 `~/`（home 根） | 31 MB | 未归类 | 一次性安装包残留，应清理后即删 |
| `save101.sh` | 目标机 `~/`（home 根） | 140 B | 人 | 临时脚本 |
| `~/work/` | 目标机 `~/work/` | 约 20 件演练脚本 + `build.log` 128 KB + `dissolve/` | 人 | 一次性演练产物，落点违规 |

- 以上仅入**只读清单**，按 owner（入口 / 人 / 未归类）报告；本 skill [禁止] 删除、移动或以其他方式处置（清理归物主）。落点约定见 `./norms/AGENTS-deploy.md` §五。

## 口径与记因

- **数据面**：`project_id_source=dsh`（projcache 命中 45 条会话）；`session_source=dsh` / `worktree_source=git`（dsh 宿主无 worktree 注册表）→ E3 双向表差集与孤儿记录对账记 `N/A（无注册表）`，[禁止] 以空表构造差集。
- **处置判定**：`worktree_classify.py --idle-days 2`（阈值取项目声明 `.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days=2`）。引擎对 W3/W4/W5 三处脏现场给 `solidify`；按治理标准 §三 红线，三处均为 **feature 态**（有 checkout 分支）→ 全部改为「保留 + 交对应 skill」，引擎通用判定不作处置依据（AI 判定覆盖并留痕）。
- **W2 判定修正**：引擎 `recycle`（理由「无会话」）与实际不符（会话 97b44bbc 活跃 0.04 天）→ 修正为 `keep` + `pending_merge`。
- **归档核销（L2）**：`add-dsh-state-reader` 26/26、`retire-fallback-evidence-face` 18/18、`unify-lifecycle-object-list` 34/34 均 `reconciled`（master 归档全勾，worktree 侧未完成信号作废）；`add-session-archive-handoff` `not-reconciled`（归档无同名目录，worktree 侧信号成立）→ 该 change 属在飞迭代。
- **change 面**：master 侧 `openspec/changes/` 仅剩 `archive/`（无 in-progress change）→ 分支处置不受 in-progress 门控。
- **镜像判定（L2）**：W3 `not-mirror`（18 处，均「master 无此 blob」，L2.5 定谳过期副本）；W4 `not-mirror`（4 处，已归档 change 文档副本）；W5 与 W1/W6/W7 未触发（W5 为真实新工作、其余干净）。
- **目标机可达性**：按机器声明面 `.dsh/machines/active` → `101` → `machines/101.env` 的 `HOST=192.168.56.101` 探测，ssh 与 `kubectl get ns` 均成功；昨日审计 #15 记的 `192.168.31.101` timeout 为过时地址，本轮已观测（非「未观测」）。
- **集群侧派生残留**：经 ssh 目标机**只读** `kubectl get ns -o json` 自集群反向对账——无本项目 ns、无 `*-ns-owner` 归属标注 → 派生残留空集；`[禁止]` 直连集群变更，本轮无任何集群写动作。
- **目标机工作树判主**：22 个尖端逐个 `git cat-file -e` + `merge-base --is-ancestor` 对本地 master 判定，**全部 `MERGED`**（无对象缺失、无未合并）→ 全部为已合并载体残留（存量），不进入「候选对象（未合并）」。
- **master 时效**：本地 master tip `6f41feb0`，`origin/master` 已到 `f338fda5`（远端领先）→ 有并发准入在飞，本轮结论为 16:49 快照；未执行 master 同步 / 收口（归 `and-feature-admit`）。消费前 [必须] 复核 tip 与分支尖端是否已移动。
- **只读边界**：本轮对被盘对象零写操作（未 commit / merge / 删除 worktree 或分支 / 切换他人工作树 / 目标机写 / 集群变更）；唯一写入为本报告落盘与提交。

## 图例

- 短把手：M = `D:/code/andops`；W1 = `.agents/worktrees/add-dsh-state-reader`；W2 = `.agents/worktrees/add-session-archive-handoff`；W3 = `.agents/worktrees/dsh-712307ae-1487`；W4 = `.agents/worktrees/dsh-bf4c3105-6c56`；W5 = `.agents/worktrees/dsh-c51d59cd-9b35`；W6 = `.agents/worktrees/retire-fallback-evidence-face`；W7 = `.agents/worktrees/unify-lifecycle-object-list`
- 会话：DSH 会话以 UUID 标识（`<id>` ←→ title），明细见「会话明细」
