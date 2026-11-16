# worktree 环境治理报告 20261116-134119

- 时间：2026-11-16 13:41:19（快照时刻）
- 应用：未解析出 40 位 projectID（`project_id_source=dsh`；DSH 装配面按 `.dsh/andops.yaml` 命中）
- 执行入口：`D:/code/andops`（master worktree）
- 数据面：dsh（`session_source=dsh` / `worktree_source=git` / `idle_source=file-mtime`）+ 目标机 101 只读（`ssh` / `kubectl get ns` / 入口 `check --json`）
- 受众面：人读面 = 要点 / 总览 / 残区 / 图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.3（`./skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：项目声明 `.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days=2`；DSH 换算取 `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：4 项 — ① 3 棵本地已合并载体（W1/W2/W3 + 3 条本地分支）与 22 棵目标机已合并工作树待乙档批量回收（交 `and-feature-discard`）；② W4 `feature/closeout-refactor` 现场 17 处未提交新工作（4 个 change 立项产物 + 1 份采集报告）归 `and-feature-qualify` 固化（F-47：`align-norm-tiers` apply 前需 update-change）；③ 目标机 home 根 3 处落点违规（`work/` 1.7 GB 等）与声明一次性域未清（4.8 MB）归物主清理；④ master 工作区 1 处生成物待 `and-feature-admit` 收口（F-49 已登记）。
- 本轮动作：固化 0 / 清理 2（空壳残目录，连带空父容器 1 个）/ 回收 0（含纯会话 0）。
- 未完成 / 异常：无异常；无 detached 现场可固化，无闲置会话需归档。

## 总览（一行一会话）

> 行键＝会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| `master 会话 ×4`（明细见「会话明细」） | M | master | - | 活跃 4 / 闲置 0 | 全部保留（当前会话 id 级保护；其余闲置均 < 2 天阈值） |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | W1 | `feature/machine-pinning-guard` | 无会话残留；已并入 master；18 件未跟踪（另 1 件 `suites.log` 被 `*.log` 忽略）经 L2.5 定谳为过期副本 → 交乙档 |
| worktree | W2 | W2 | `dsh-7d6abda0-796d` | 无会话残留；已并入 master 且干净 → 交乙档 |
| worktree | W3 | W3 | `dsh-bf4c3105-6c56` | 无会话残留；已并入 master；4 件未跟踪为已归档 change 副本 → 交乙档 |
| worktree | W4 | W4 | `feature/closeout-refactor` | 无会话残留；分支尖端已并入，17 处未跟踪为**真实新工作**（4 个 change + 1 份采集报告）→ 归 `and-feature-qualify` |
| 残目录 | `.agents/worktrees/unify-lifecycle-object-list` | - | - | 空壳（0 文件、无 git 注册）→ 本轮清理 |
| 残目录 | `.agents/worktrees/feature/wire-priority-contract-consumers` | - | - | 空壳（0 文件、无 git 注册）→ 本轮清理 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| 无（空集） | - | - | 本地 4 条非 master 分支、目标机 22 个工作树尖端均已并入 master；无待合并、无待废弃对象 |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。与「应用制品 / 缓存占用」节分工：本节由 **ns 归属标注 × 分支台账**驱动（判归属），后者由 **registry 占用画像**驱动（析容量）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| 空集（无 `andops` 前缀 ns、无 `*-ns-owner` 归属标注） | - | 经 ssh 目标机**只读** `kubectl get ns -o json`：8 个 ns = `default` / `ingress-nginx` / `kube-node-lease` / `kube-public` / `kube-system` / `local-path-storage` / `monitoring` / `mynewapi-master`；`mynewapi-master` 属他项目且无本项目归属标注 → 未归类保守保留 | - |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收（`and-feature-admit` 生命终点）之后仍残留的**已合并 git 载体**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。[禁止] 随人读层重排改名或改列语义。逐条 [必须] 带**尖端 SHA**（远端删除不可回滚，SHA 是索引）。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1 `.agents/worktrees/dsh-712307ae-1487` | local-worktree | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 主回收未执行；18 件未跟踪经 L2.5 定谳为过期副本（与 master `dev-notes/governance/20261114-092523/evidence/` 同名 blob 18/18 同值），另 1 件 `suites.log` 被 `*.log` 忽略且不在 master 证据闭集（F-50）→ 可由 git 还原 |
| `feature/machine-pinning-guard` | local-branch | `f0a24373fdb32b96b190d583db98f097ae4682b0` | 仍被 W1 checkout（删除前提未满足）；已并入 master；上游追踪指向已消失的远端分支，删除前需 `--unset-upstream` |
| W2 `.agents/worktrees/dsh-7d6abda0-796d` | local-worktree | `7f94ff98133ee447ca2d1841ac76b64460149d63` | 主回收未执行；干净、无未跟踪 → 可由 git 还原 |
| `dsh-7d6abda0-796d` | local-branch | `7f94ff98133ee447ca2d1841ac76b64460149d63` | 仍被 W2 checkout；已并入 master |
| W3 `.agents/worktrees/dsh-bf4c3105-6c56` | local-worktree | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 主回收未执行；4 件未跟踪中 3 件与 master 归档 blob 同值（`.openspec.yaml` / `design.md` / `proposal.md`），`tasks.md` 仅勾选态差异 → 可由 git 还原 |
| `dsh-bf4c3105-6c56` | local-branch | `34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5` | 仍被 W3 checkout；已并入 master |
| 目标机 `feature/add-capability-unit-selection` | target-worktree | `5259e655e4de9afbd26fc140467b1b6027eee864` | 主回收未执行；13 件未跟踪（测试报告证据，未逐件定谳 → 保守判「不可由 git 还原」，回收前需逐条复验）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/add-concept-docs-norm` | target-worktree | `983bad991bf5ddcb528db712cf3ec1b9981d05f4` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/add-g3-reverify-guidance` | target-worktree | `2702ed0f7d8d688b086aad4782c8d7efc170c85e` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/add-prose-style-norm` | target-worktree | `1998bd02c721fa1758ef22fe64e8c6e0f16b0d89` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/add-runner-go-image` | target-worktree | `9fcff4817c699d8c381ff456e8b8fa0aa680ad70` | 同上（8 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/audit-qualify-admit-materials` | target-worktree | `0e9ccffd05fb95e4268c07124ff5914743563ada` | 同上（3 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/converge-dev-notes-strata`（detached） | target-worktree | `a9b2952b78efa5b627f8f757320dc80b41b21052` | 游离态纯残留；31 件未跟踪（未逐件定谳）；HEAD 已入 master，无工作丢失 |
| 目标机 `feature/define-andops-2x` | target-worktree | `8c90e024138fafb99ba425cb5a65d0d9835187a5` | 同上（15 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/define-audience-faces-converge-templates` | target-worktree | `a07af17a3e7dae366de741ffb1ea02da1d981978` | 同上（19 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/enforce-branch-change-binding` | target-worktree | `279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/fix-ev-root-clobber-in-verb-test` | target-worktree | `6965ddae7c467a66747861fbb6c285147fef42d9` | 同上（6 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/fix-integration-evidence-integrity` | target-worktree | `b510faf8f013ef054925350110128ff87d83f81f` | 同上（29 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/fix-residue-and-merge-form` | target-worktree | `ab3b79e45fc4659e39125b096f34e7927d2452d2` | 同上（19 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/fix-test-contract-audit-findings` | target-worktree | `dc254a9bb3fbae10fd864806890665c52cb3e655` | 同上（11 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/issue-ledger-redesign` | target-worktree | `97e6f5921bae9bd643e61acb2ef929370bf7127e` | 同上（8 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/machine-pinning-guard` | target-worktree | `44918771e526e921cda07ef30cfd7b433bf19698` | 同上（31 件）；尖端已并入；与本地同名分支尖端不同（本地 `f0a24373` 更新） |
| 目标机 `feature/rebind-andops-machine-101-temp` | target-worktree | `d51a36cf741fbcaf1fdb673af4480983e6a99a04` | 同上（32 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | `9d5b60729d201bf3894bb5c268dfb1e075974f41` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `feature/retire-fallback-evidence-face` | target-worktree | `6e8043c6db1dc177c05b7ff925b336f91b9c925b` | 同上（24 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `issue-ledger-redesign` | target-worktree | `2cea432577da4af3c8a17262ae477b1116b600a5` | 同上（13 件）；尖端已并入；bare 仓分支待连带删除 |
| 目标机 `master-t2-20261115-001218`（detached） | target-worktree | `0f1d60b43b5a5e1201e308a515007ae412023793` | admit 集成验证一次性工作树未清；22 件未跟踪（`dev-notes/governance/20261115-001218/evidence/`）；HEAD 已入 master |
| 目标机 `master-t2-20261115-103758`（detached） | target-worktree | `6305e1937c8a548f9f812ba396e6f04d1bd654c6` | admit 集成验证一次性工作树未清；22 件未跟踪（`dev-notes/governance/20261115-103758/evidence/`）；HEAD 已入 master |

- 目标机保留项：`~/.andops/worktrees/andops/master`（`c92f5453`，部署基准工作树，入口使用）、bare 仓 `~/.andops/repos/andops.git`（部署基准）——不属残留。
- 远端 `feature` 分支残留：**空集**（`git ls-remote --heads origin` 仅 `refs/heads/master`）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `./skills/_shared/references/lifecycle-object-contract.md` §四）：tidy / discard 只读本轮 C 实例行；`audit` / `delete` 动作结果回写对应行的 `state`。`object_type` / `last_action` / `next_action` [必须] 引用契约 A / B 表。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| unify/local-worktree | local-worktree | `D:\code\andops\.agents\worktrees\unify-lifecycle-object-list` | ephemeral | repo | tidy | reclaimed | audit | - | 原 C 实例 `dev-notes/feature/2026.11.15-unify-lifecycle-object-list/lifecycle.json`（原态 `blocked` / `blocked-human`）；本轮核验：`git worktree list` 无该项、目录 0 文件 → 空壳已删 | null | null | null |
| unify/local-feature-branch | feature-branch | `feature/unify-lifecycle-object-list`（本地半） | ephemeral | repo | tidy | reclaimed | audit | - | 原 C 实例同上；本轮 `git branch --list feature/unify-lifecycle-object-list` 为空 | null | null | null |
| unify/session | session | `97b44bbc-7580-44e9-beb9-76be5f74808a` | ephemeral | host | tidy | deleted | audit | - | 原 C 实例同上（原态 `pending-archive`）；本轮核验：会话目录不存在、`archivedSessionIds` 不含该 id（已由前轮 discard 经授权删除） | null | null | null |

- 其余审计对象无 C 实例：`2026.11.16-wire-session-ops` 的 25 行均已达终态（`local-worktree`/`local-feature-branch` = `deleted`、`session` = `archived`、`target-worktree`/`k8s-ns` = `reclaimed`、`image-tag` = `not_applicable`），故不新增行；tidy 不虚构实例行。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| 无（本地 4 棵工作树均有 checkout 分支，无 detached） | - | - | - | - |

- 目标机 `feature/converge-dev-notes-strata` 为 detached 现场，但其 HEAD `a9b2952b` 已入 master、无工作可丢 → 不执行固化，按「游离态纯残留」记入「已合并载体残留（无主）」交乙档。
- feature 态固化归 `and-feature-qualify`：W4 现场 17 处未提交新工作本 skill [禁止] 动（见「保留」）。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| 残目录 | `.agents/worktrees/unify-lifecycle-object-list` | 已删除（空壳：0 文件、无 git 注册；删后核验 `Test-Path=False`） |
| 残目录 | `.agents/worktrees/feature/wire-priority-contract-consumers` | 已删除（同上，删后 `Test-Path=False`） |
| 残目录 | `.agents/worktrees/feature`（父容器，删空后连带） | 已删除（删后 `Test-Path=False`） |
| worktree / branch | W1 / W2 / W3 + `feature/machine-pinning-guard` / `dsh-7d6abda0-796d` / `dsh-bf4c3105-6c56` | 未执行（本 skill 只读审计；代码对象删除归 `and-feature-admit` 主回收 / `and-feature-discard` 兜底，清单已入「已合并载体残留（无主）」） |
| worktree | 目标机 22 棵 | 未执行（只读枚举；交 `and-feature-discard` 乙档） |
| session | 4 条 | 未归档（全部活跃，未超 2 天阈值；`N/A` 无需动作） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| W1–W4 / 目标机 22 棵 | 见「已合并载体残留（无主）」 | 未移除（只读枚举；交乙档） | 空集（已观测：无 `andops` 前缀、无归属标注） | 空集（零工作负载项目无应用镜像候选） |

- **目标机工作树**归 skill（`git worktree remove`）；**ns + 镜像 tag** 归入口 `recycle --env <活跃环境> --branch <分支>`（幂等）。**主回收在 `and-feature-admit` 合并该分支时执行**；本 skill **只读枚举 + 出清单**，残留交 `and-feature-discard`（乙 / 丙档），[禁止] 自行删除。
- 环境层就绪：`.dsh/machines/active=101` → `machines/101.env` 的 `HOST=192.168.56.101`；目标机 `deploy/deploy.sh check --json` → `{"overall":"pass"}`（态②已就绪）。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `andops/runner-go` | 1（`1.27`） | 未测得（registry 无尺寸接口） | 全部测试载体（`shared-runner`） | 保留（平台 runner 镜像，归机器域，不随项目回收） |
| `andops/runner-node` | 1（`26`） | 未测得 | 同上 | 保留 |
| `andops/runner-python` | 1（`3.14`） | 未测得 | 同上 | 保留 |
| `andops`（应用镜像命名空间） | 0（`NAME_UNKNOWN`） | 0 | - | 无需清理（`deploy/project.yaml` 声明零工作负载、镜像清单为空） |

- 依据：目标机 registry 只读画像（`/v2/_catalog` + `/v2/<repo>/tags/list`，经 ssh 目标机回环只读直连）+ 本 skill 分支台账。
- **入口未暴露 `prune`**（`deploy.sh --help` 动词仅 build / up / check / test / smoke / recycle）→ 记原因，不执行；应用制品清理需入口扩展后再经人工确认执行。
- registry 内 `library/*`、`myagent/*`、`mynewapi/*`、`calico/*`、k8s 组件等属机器域基建与**他项目**，不在本项目范围，未计入。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| 无（4 条会话闲置均在阈值内；4 棵工作树无活跃会话） | - | - | - |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| 无（master 会话 4 条全部活跃，最长闲置 0.08 天 < 2 天阈值） | - | - | 保留 |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置（天） | 处置 |
|------|------|------|------|
| `0166fc5e-9d80-41cb-a1be-a81559f4d4a5`「And Env Tidy Command」 | 活跃 | 0.00 | keep（**当前会话**，会话 id 级无条件保护） |
| `5aeae647-5c8f-4338-ad07-ec6af8d4f842`「Admit feature for session」 | 活跃 | 0.01 | keep |
| `fb7e90d5-ce5f-488e-bc3d-8d4b62faad5a`「Spec中不应指定测试机器」 | 活跃 | 0.02 | keep |
| `eac85a76-c4f0-46da-b316-e989f1ab9685`「数据恢复占位会话」 | 活跃 | 0.08 | keep |

- `archive_session` 通道：本轮无闲置会话，未调用；宿主 `archive_session` 工具可用性未触发（无对象）。
- 归档态复核：`~/.dsh/storages/workspace.json` 的 `archivedSessionIds` 12 条，与上述 4 条无交集。

### 保留

| 对象 | 原因 |
|------|------|
| M `D:/code/andops` | 执行入口自保护；1 处未跟踪 `norms/business/.andops-norms.json`（CLI 生成物，F-49 已登记）→ `owner=and-feature-admit` 收口，本 skill 不做 M 链提交 |
| W4 `feature/closeout-refactor` | **feature 态脏**（17 处未跟踪 = 4 个 change 立项产物 + 1 份采集报告，`openspec/changes/` 尚未入库；change 核销 4/4 `not-reconciled`）→ 归 `and-feature-qualify` 固化；F-47 要求 `align-norm-tiers` apply 前先 update-change |
| 目标机 `master` worktree（`c92f5453`）/ bare 仓 `~/.andops/repos/andops.git` | 部署基准，不属残留 |
| 目标机 ns `mynewapi-master` | 他项目对象且无本项目归属标注 → 未归类保守保留（[禁止] 臆断删除） |
| 4 条 DSH 会话 | 闲置均在阈值内 → 保留（当前会话 id 级保护） |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| 无 | - | - |

### 异常

| 停止点 | 原因 |
|--------|------|
| 无 | 本轮全部只读判定成功；空壳清理经「空判定 + 非注册」双检后执行；未触发停止纪律 |

### 声明落点之外的游离物（只读清单 · 落点违规）

| 对象 | 位置 | 规模 | owner | 备注 |
|------|------|------|-------|------|
| `work/`（演练脚本约 17 件 + `build.log` + `spike/` + `dissolve/`） | 目标机 `~/work/` | 1.7 GB | 人 | 一次性演练产物，落点违规（应在 `~/.andops/tmp/andops/` 且用后即清） |
| `toolhive.tar` | 目标机 `~/`（home 根） | 31 MB | 未归类 | 一次性安装包残留 |
| `save101.sh` | 目标机 `~/`（home 根） | 4.0 KB | 人 | 临时脚本 |
| `~/.andops/evidence/`（2 个时间戳目录） | 目标机 `~/.andops/`（声明布局外） | 1.7 MB | 入口 | 部署证据落在 `repos/` / `worktrees/` / `tmp/` 之外的未声明位置 |
| `~/.andops/tmp/andops/`（≥20 项：日志 / 临时脚本 / 一次性目录） | 目标机 **声明一次性域** | 4.8 MB | 入口 / 人 | 落点合规但未「用后即清」 |
| `~/.andops/worktrees/andops/dev-notes/governance/` | 目标机 worktrees 根 | 空 | skill / 入口 | 空壳残目录（分支路径派生的父目录残留） |

- 以上仅入**只读清单**，按 owner（入口 / 人 / 未归类）报告；本 skill [禁止] 删除、移动或以其他方式处置（清理归物主）。落点约定见 `./norms/AGENTS-deploy.md` §五。

## 口径与记因

- **盘点来源**：消费 `dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md`（11:28 快照，tip `7f94ff98`），并按「时效记因」以本轮 L0 重跑复核（13:33，tip `d2ed726f`）；期间 master 推进 5 个提交（`6ac3b12e` 合并 + 4 个文档/证据提交），git 面结论经 `worktree_inventory.py` / `worktree_classify.py` / `worktree_mirror_check.py` / `worktree_archive_reconcile.py` 复跑一致。
- **数据面**：`project_id_source=dsh`（无 40 位 projectID）；`session_source=dsh` / `worktree_source=git`（宿主无 worktree 注册表）→ E3 双向表差集与孤儿记录对账记 `N/A（无注册表）`，[禁止] 以空表构造差集；`idle_source=file-mtime`。
- **处置判定**：`worktree_classify.py --idle-days 2` 对 W1/W3/W4 给 `solidify`、W2 给 `cleanup`、M 给 `solidify(owner=and-feature-admit)`；按安全红线，feature 态固化归 `and-feature-qualify`、代码对象删除归 `and-feature-admit` / `and-feature-discard` → 引擎判定不作处置依据（AI 判定覆盖并留痕），实际处置见「残区」与「保留」。
- **归档核销（L2）**：W1 三 change 全 `reconciled`（26/26、6/6、4/4）；W3 四 change 全 `reconciled`（26/26、22/22、10/10、10/10）；W4 四 change 全 `not-reconciled`（master 无同名归档，worktree 侧信号成立 → 在飞迭代）。
- **镜像判定（L2）**：W1 / W3 / W4 均 `not-mirror`；W1 的 L2.5 定谳按 git blob 规则现算 —— 18/19 件与 master `dev-notes/governance/20261114-092523/evidence/` 同名 blob 同值，1 件 `runs/…/suites.log`（`8e081569…`）不在闭集（`*.log` 被忽略，对应 F-50）；W3 的 4 件中 3 件与 master 归档 blob 同值，`tasks.md` 仅勾选态 / BOM 差异。
- **change 面**：master 侧 `openspec list --json` → `changes=[]`（仅 `archive/` 268 个归档），无 in-progress change；引擎 `changes_source` 记 `cli-failed`（python `subprocess` 在 Windows 解析不到 `openspec.ps1` shim），PowerShell 直跑复核为空表事实，[禁止] 以空表当「全量未登记」。
- **目标机可达性**：机器声明面 `.dsh/machines/active` = `101` → `machines/101.env` 的 `HOST=192.168.56.101`；`ssh`（`BatchMode`）、`kubectl get ns -o json`、入口 `check --json` 均成功 → 环境层「已观测」，非「未观测」。
- **目标机工作树判主**：22 个尖端逐个 `git cat-file -e` + `merge-base --is-ancestor <尖端> master`，**全部已并入**（无对象缺失、无未合并）→ 全部为已合并载体残留（存量），不进入「候选对象（未合并）」。
- **空壳清理边界**：仅删「0 文件 + `git worktree list` 无该项」的目录；删后复核 `Test-Path=False`，`git worktree list` 前后同为 5 项。全程未发起任何 git 写动作（无 `branch -d` / `worktree remove` / `--force`）。
- **会话归属复核（区别于 F-52）**：4 棵非 master 工作树目录名内嵌的会话 id（`712307ae` / `7d6abda0` / `bf4c3105` / `c51d59cd`）在 `~/.dsh/sessions/--D-code-andops--/` 与 `archivedSessionIds` 中均无对应记录 → 其会话记录已不存在，本报告的「无会话残留」为事实，而非 F-52 的 projcache 折叠失真。
- **台账（查重结论）**：本轮发现的目标机未声明落点对象（`~/.andops/evidence/`、worktrees 根空壳 `dev-notes/governance/`）与 **F-54**（落点违规）同影响面 → 按查重规则合并入该行、不新增编号，已补证据指针（`check_issue_ledger.py` rc=0）。已在台账、未重复登记的相关项：F-38（目标机工作树含未跟踪证据致 `worktree remove` 被拒）、F-46/F-43（T2 e2e 环境泄漏）、F-47（W4 `align-norm-tiers` 需先 update-change）、F-49（`.andops-norms.json` 生成物）、F-50（`runs/` 留档未回传）、F-51（C 表 `blocked` 行终态流转无 owner）、F-52（projcache 会话折叠）、F-53（入口未暴露 `prune`）。
- **只读边界**：唯一写入 = 3 个空壳目录删除 + 本报告落盘提交 + F-54 证据指针补记；对被盘对象零 commit / merge / 切换 / 目标机写 / 集群变更。

## 图例

- 短把手：M = `D:/code/andops`；W1 = `.agents/worktrees/dsh-712307ae-1487`；W2 = `.agents/worktrees/dsh-7d6abda0-796d`；W3 = `.agents/worktrees/dsh-bf4c3105-6c56`；W4 = `.agents/worktrees/dsh-c51d59cd-9b35`
- 会话：DSH 会话以 UUID 标识（`<id>` ←→ title），明细见「会话明细」
