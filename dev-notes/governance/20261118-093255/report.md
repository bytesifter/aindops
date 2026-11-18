# worktree 环境治理报告 20261118-093255

- 时间：2026-11-18 09:32:55
- 应用：andops（DSH 装配面；`projectID` 由 dsh 会话首帧 `identity.cwd` 反向命中，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 数据面：dsh 0.2.2-rc.3 · `session_source=dsh` · `worktree_source=git`（宿主无工作树注册表 → E3 记 `N/A（dsh 不支持 工作树注册表）`）· `data_plane`：changes=ok · sessions=ok · attribution=ok（另 target_branches=ok / stashes=ok / worktrees=ok）· `inventory_source=self-run:最近复用候选 dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md 落在 2026-11-16（master tip 7f94ff98），早于 2026-11-17 admit 轮（现 tip 8b22490a），对象集已变，按实况自跑引擎`
- 受众面：人读面 = 要点 / 总览 / 残区 / 图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.5（`skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：项目 `.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days`；宿主 dsh 取 `idle_source=file-mtime`）

## 要点（先看这里）

- 需要你处理：5 项 — ① master 工作区脏（两项他轮 staged 产物 + 一行未提交台账）归 `and-feature-admit` 收口；② 本机空壳目录 `redefine-product-theme`（注册已移除、目录空、被进程占用）交 `and-feature-discard` 乙档；③ 目标机 20 棵已合并历史工作树 + 5 条无工作树分支（3 合并 / 2 未合并）交 `and-feature-discard` 乙 / 丙档；④ 8 个已归档会话目录仍在（甲档，逐对象授权）；⑤ 2 条 stash 残留（其中 1 条不可还原，甲档）。集群侧无本项目 ns 残留；另有他项目 ns 未处理。
- 本轮动作：固化 0 / 清理 0 / 回收 0（含纯会话 0）——本轮只做审计与清单，未执行任何写动作。
- 未完成 / 异常：无。两个 feature 态脏工作树（`dsh-bf4c3105-6c56` / `feature/closeout-refactor`）按红线保留，归 `and-feature-qualify` 固化；29 个会话全部活跃（闲置 0.00–1.86 天 < 2 天阈值），无归档动作。

## 总览（一行一会话）

> 行键 = 会话（见「图例」短把手）。master 会话（N:1）默认折叠为一行 `master 会话 ×N`，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×29 | M | master | - | 活跃（0.00–1.86 天） | 保留（当前会话 b9b9ec0e 会话 id 级保护） |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录（会话已回收或从未有会话）。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 | .agents/worktrees/dsh-bf4c3105-6c56 | dsh-bf4c3105-6c56 | 无会话残留（`correlations.worktree_to_session` 无该目录）；feature 态脏：`?? openspec/changes/fix-contract-test-ns-leak/` 等未跟踪在途工件 → 保留，归 `and-feature-qualify` 固化 |
| worktree | W2 | .agents/worktrees/dsh-c51d59cd-9b35 | feature/closeout-refactor | 无活跃会话（该目录会话 a38e5d8b 已归档）；feature 态脏：3 条 in-progress change 未跟踪 → 保留，归 `and-feature-qualify` |
| 残目录 | R1 | .agents/worktrees/redefine-product-theme | - | 空壳残留：git 注册已移除、目录为空、被其他进程占用无法删除（F-84 在册）；交 `and-feature-discard` 乙档 |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。[禁止] 随人读层重排改名或改列语义。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| feature/add-host-liveness-probe | branch（目标机，无工作树） | - | 待合并；目标机分支 529077cf 落后 master 698 提交，主回收未执行 |
| feature/align-machine-dashboard-catalog | branch（目标机，无工作树） | - | 待合并；目标机分支 2905bdae 落后 master 545 提交，主回收未执行 |

## 派生残留（无主）

> **契约小节**（`and-feature-discard` 第二候选来源）：集群侧对账发现的、归属分支**已合并或消亡**的派生对象（ns / 镜像 tag）。[禁止] 随人读层重排改名或改列语义。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| （空集） | - | 目标机 `kubectl get ns -o json` 只读枚举：无 `andops-*` ns、无 `andops-ns-owner` 归属标注（共 10 个 ns，均为系统 ns 或他项目 ns） | - |

- 观测状态：`observed`（目标机只读枚举成功，2026-11-18 09:33）。他项目 ns `myagent-feature-speed-up-integration` / `myagent-master` / `mynewapi-master` 前缀不属本项目 → 按「未归类保守保留」不纳入本报告处置面，仅标注。
- 镜像 tag：本仓应用镜像清单为空（零工作负载），`prune --dry-run` = `候选=空集 / 状态: not_applicable`；基础 runner 镜像（`andops/runner-go` / `runner-node` / `runner-python`）属机器域预热产物，清理经入口且以人工确认为前提。

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收（`and-feature-admit` 生命终点）之后仍残留的**已合并 git 载体**——远端 `feature` 分支、目标机工作树、未删净的本地工作树 / 分支。逐条 [必须] 带**尖端 SHA**。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| /root/.andops/worktrees/andops/master | target-worktree | c92f545347c3e619c5edd161fe8063f6dcd5d7ec | 目标机历史工作树（共享 master 副本），主回收未执行；内容可由 git 还原（分支已合并） |
| /root/.andops/worktrees/andops/feature/add-capability-unit-selection | target-worktree | 5259e655e4de9afbd26fc140467b1b6027eee864 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/add-concept-docs-norm | target-worktree | 983bad991bf5ddcb528db712cf3ec1b9981d05f4 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/add-g3-reverify-guidance | target-worktree | 2702ed0f7d8d688b086aad4782c8d7efc170c85e | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/add-prose-style-norm | target-worktree | 1998bd02c721fa1758ef22fe64e8c6e0f16b0d89 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/add-runner-go-image | target-worktree | 9fcff4817c699d8c381ff456e8b8fa0aa680ad70 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/audit-qualify-admit-materials | target-worktree | 0e9ccffd05fb95e4268c07124ff5914743563ada | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/define-andops-2x | target-worktree | 8c90e024138fafb99ba425cb5a65d0d9835187a5 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates | target-worktree | a07af17a3e7dae366de741ffb1ea02da1d981978 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/enforce-branch-change-binding | target-worktree | 279b7cf2083dbc5aa7ee2b798f9c403ecfb4d419 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/fix-ev-root-clobber-in-verb-test | target-worktree | 6965ddae7c467a66747861fbb6c285147fef42d9 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity | target-worktree | b510faf8f013ef054925350110128ff87d83f81f | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/fix-residue-and-merge-form | target-worktree | ab3b79e45fc4659e39125b096f34e7927d2452d2 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings | target-worktree | dc254a9bb3fbae10fd864806890665c52cb3e655 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/issue-ledger-redesign | target-worktree | 97e6f5921bae9bd643e61acb2ef929370bf7127e | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/machine-pinning-guard | target-worktree | 44918771e526e921cda07ef30cfd7b433bf19698 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp | target-worktree | d51a36cf741fbcaf1fdb673af4480983e6a99a04 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics | target-worktree | 9d5b60729d201bf3894bb5c268dfb1e075974f41 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/feature/retire-fallback-evidence-face | target-worktree | 6e8043c6db1dc177c05b7ff925b336f91b9c925b | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| /root/.andops/worktrees/andops/issue-ledger-redesign | target-worktree | 2cea432577da4af3c8a17262ae477b1116b600a5 | 目标机历史工作树，主回收未执行；分支已合并，内容可由 git 还原 |
| D:/code/andops/.agents/worktrees/redefine-product-theme | local-worktree | b602c516131d160a5b7fb946dea1b6892fe6a1d3 | 注册已移除、内容 0、目录空壳仍在（被其他进程占用，删除报 Permission denied）；判据① 全满足（无不可还原内容）→ 乙档，但目录删除需绕开占用（F-84） |

## 目标机分支残留（无主）

> **契约小节**（`and-feature-discard` 候选来源）：目标机 bare 仓（`~/.andops/repos/andops.git`）中**无工作树承载**的分支 ref——已合并孤儿与未合并孤儿两类（被工作树占用的分支不进本节，见「残区」）。数据面 = 盘点 JSON 的 `target_branches`（`target_branches_source=observed`）；逐条 [必须] 带**尖端 SHA**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| feature/closeout-chain-hardening | orphan-merged | cf3b077390f70640d5f12171d4d6f334a90193f9 | 无工作树承载；主回收未执行（已合并，乙档） |
| feature/governance-trust | orphan-merged | 3c2ba40f93371a35aa0938d715ae8ffb6c7659e8 | 无工作树承载；主回收未执行（已合并，乙档） |
| feature/redefine-product-theme | orphan-merged | 6b537f3609549e9ce343817adeadfe8d3e0405f0 | 无工作树承载（工作树已由 admit 回收）；分支尖端落后主人 8 提交，乙档 |
| feature/add-host-liveness-probe | orphan-unmerged | 529077cf2b4f3dc4e2b527ab6dcc510546186ec5 | 无工作树承载；未合并（待授权，甲档 / 乙档判定见候选对象节） |
| feature/align-machine-dashboard-catalog | orphan-unmerged | 2905bdae908573297753c8006df1fdf37c24928b | 无工作树承载；未合并（待授权） |

## 已归档会话（可删候选）

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：宿主归档面命中且会话目录仍存在的会话——已归档 ≠ 已删除，目录仍占盘。`archived_sessions_source=dsh`。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 2ccbf186-9796-4c36-a6e4-1aa0c1ccdfff | F-19 与 F-05 修复会话 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-2ccbf186-9796-4c36-a6e4-1aa0c1ccdfff | 30 KB | 1.95 |
| 3fbda75a-7ad1-4b65-8e64-5d69b44d15f0 | 【数据恢复占位会话】 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3fbda75a-7ad1-4b65-8e64-5d69b44d15f0 | 33 KB | 1.95 |
| 4dc33f2a-12f7-41d3-bf48-7026a32ec701 | 【数据恢复占位会话】 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-4dc33f2a-12f7-41d3-bf48-7026a32ec701 | 29 KB | 1.95 |
| 667c8d9b-355c-4b8e-9e38-6ec43a53a6e5 | 【数据恢复占位会话】 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-667c8d9b-355c-4b8e-9e38-6ec43a53a6e5 | 39 KB | 1.94 |
| aff36d82-2484-49ee-8308-fde3149e0f9f | 会话归档与删除功能开发 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-aff36d82-2484-49ee-8308-fde3149e0f9f | 1.2 MB | 1.87 |
| be63b007-f1e7-4f9c-9fa4-f71493c7d59d | 路线图第七行高优问题 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-be63b007-f1e7-4f9c-9fa4-f71493c7d59d | 28 KB | 1.93 |
| dcc15905-2459-4ce9-af55-2993bbb5038d | 【数据恢复占位会话】 | C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-dcc15905-2459-4ce9-af55-2993bbb5038d | 30 KB | 1.95 |
| a38e5d8b-d165-4b9a-b916-0420f8bdea2b | 【数据恢复占位会话】 | C:/Users/nixgn/.dsh/sessions/--D-code-andops-.agents-worktrees-dsh-c51d59cd-9b35--/session-a38e5d8b-d165-4b9a-b916-0420f8bdea2b | 39 KB | 1.94 |

- 「可删候选」不构成授权：删除经 `and-feature-discard` 的 `delete_session`（前置已归档、`dry_run` 预览），[必须] 逐对象授权。

## stash 残留

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：`git stash` 堆栈里长期未对账的保全条目。`stashes_source=git`。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| stash@{0} | 394dd9cc06688fb71fb600ae26cf95448bbc0270 | 1 文件（and-openspec-upstream-audit.md 描述微调 + cli/dist CRLF 噪音） | 是 |
| stash@{1} | f04c071979f2bc47479a7d22735474fef62d1010 | 14 文件（upgrade-buildkit 旧快照 + judgment-report 本地副本） | 否（14 件不在 `rev-list --objects --all` 可达集，附丢失清单） |

- 不可还原条目 [必须] 逐对象授权；本 skill [禁止] `git stash drop`。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：tidy 阶段**只读**本轮 C 实例行，`audit` 结果不改写 `state`。下表为本轮被审计对象所对应的 C 行（分别取自 `dev-notes/feature/2026.11.17-redefine-product-theme/lifecycle.json` 等，状态为 admit 轮终态，tidy [禁止] 回改）。存量对象（20 棵目标机历史工作树 / 5 条目标机无工作树分支 / 8 个已归档会话 / 2 条 stash）不在任何活跃 C 实例内：其迭代 C 文件已随归档冻结，stash 无 A 表 `object_type`（F-70 在册），只入上方契约小节。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| session-current | session | session-b9b9ec0e-6ee7-4a81-a9c5-caf08d7739e4 | ephemeral | host | tidy | active | audit | - | 当前会话，会话 id 级保护；闲置 0.00 天 | null | null | null |
| local-worktree-shell | local-worktree | D:/code/andops/.agents/worktrees/redefine-product-theme | ephemeral | repo | admit | blocked | reclaim | reclaim | 注册 0 / 内容 0 / 目录空壳被占用（Permission denied）；F-84 在册；交 and-feature-discard 乙档 | blocked-human | null | null |
| target-worktree-redefine | target-worktree | /root/.andops/worktrees/andops/feature/redefine-product-theme | ephemeral | machine | admit | reclaimed | reclaim | - | 本轮只读复核：目标机 worktree list 无该路径（admit 轮已移除）；C 行来自 2026.11.17 迭代 | null | null | null |
| k8s-ns-redefine | k8s-ns | andops-feature-redefine-product-theme | ephemeral | machine | admit | reclaimed | reclaim | - | 本轮只读复核：集群无 andops-* ns | null | null | null |

- 目标机 20 棵历史工作树与 3 条已合并孤儿分支：最后一次属主轮（admit）未执行主回收（历史轮次对象），本轮只读枚举入「已合并载体残留 / 目标机分支残留」，交 discard。
- 会话动作：本轮无归档（全部活跃）；`archive-session` 未触发。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| （无） | - | - | - | - |

- 本轮 `git worktree list` 无 detached 游离态；两个脏工作树均为 feature 态（有 checkout 分支），按红线归 `and-feature-qualify` 固化，本 skill 未执行任何提交 / 落分支 / 推送。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | （无） | 本轮无可清理终端态对象：W1 `dsh-bf4c3105-6c56` 与 W2 `feature/closeout-refactor` 虽分支已合并，但工作区脏且携带 in-progress change（`fix-contract-test-ns-leak` / `add-duplicate-implementation-audit` 等）→ 保留 |
| branch | （无） | 同上；本 skill [禁止] 删除分支 |
| 残目录 | R1 `redefine-product-theme` | 空壳删除未收敛（被进程占用，F-84）；归 `and-feature-discard` 乙档，本 skill 未删除 |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| 存量（20 树 / 5 分支） | feature/* 与 issue-ledger-redesign / master | 只读枚举（20 棵已合并树残留） | 空集（无和本项目 ns） | 空集（应用镜像零清单） |

- **主回收在 `and-feature-admit` 合并该分支时执行**；本轮只读枚举：目标机 20 棵已合并历史工作树 + 5 条无工作树分支入「已合并载体残留 / 目标机分支残留」，交 `and-feature-discard`（乙 / 丙档），[禁止] 自行删除。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| andops（应用镜像命名空间） | 0 | 0 | 0 | 保留（零工作负载，`prune --dry-run` = 候选空集 / `not_applicable`） |
| andops/runner-go | 1（`1.27`） | 未计算（registry 占用画像线下未提供） | 0 | 保留（机器域基础 runner 预热产物；清理经入口 `prune` + 人工确认） |
| andops/runner-node | 1（`26`） | 同上 | 0 | 同上 |
| andops/runner-python | 1（`3.14`） | 同上 | 0 | 同上 |
| andops-regression/myagent-test | 2（`v0.33.1-nocache` / `v0.33.1-frontend`） | 同上 | 0 | 保留（他项目回归镜像，非本项目产物） |

- 依据：机器岗 registry 占用画像（线下）本轮**未提供**，上表 tag 数取自目标机 registry 只读 catalog（`/v2/_catalog` + 逐 repo `/tags/list`，2026-11-18 09:35）；占用大小未采。
- 本 skill [禁止] 自动删；人工从本报告确认后经入口 `prune` 执行。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| （无） | - | - | - |

- 本轮无「未合并 + 会话过期」的复合对象：两个 feature 工作树无闲置会话记录（W2 的会话 a38e5d8b 已归档），保留。

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 ×29 | 见「会话明细」 | 0.00–1.86 天 | 全部保留（活跃，低于 2 天阈值；dsh 仅归档不删除） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| 04d5451e-bd2f-4927-895f-1a61bed88161「And Env Tidy Command」 | 活跃 | 1.70 | keep |
| 28f3d2d9-bae1-4296-ab59-94aa24cdc626「你是只读审计执行者」 | 活跃 | 1.54 | keep |
| 2c4c8f19-0906-41fb-a6b2-abe442761aa4「只读设计核对」 | 活跃 | 1.02 | keep |
| 36a01313-5851-4085-9fc5-03d115879655「And Env Tidy Command」 | 活跃 | 1.69 | keep |
| 4979ad8f-7c56-4e30-95f5-95f2537f3493「And Env Tidy Command」 | 活跃 | 1.63 | keep |
| 4fc3f393-edb8-48e7-944e-1f44d075afef「台账单写」 | 活跃 | 1.50 | keep |
| 927cf4c4-242c-4a86-ac81-72c1290bfae3「And Env Tidy Command」 | 活跃 | 1.72 | keep |
| 9732692b-a30c-4456-9a5e-afe00a253047「And Env Tidy Command」 | 活跃 | 1.72 | keep |
| a906fac2-92d7-4050-a97a-4557c41f7ea8「台账单写」 | 活跃 | 1.53 | keep |
| cf8b7477-222b-4708-911c-58bb82069786「And Env Tidy Command」 | 活跃 | 1.72 | keep |
| db56398b-aa01-447a-b4ed-9db7d7661d1d「And Env Tidy Command」 | 活跃 | 1.63 | keep |
| fbff5a8e-9beb-42e4-9b5c-ff12c90be643「And Env Tidy Command」 | 活跃 | 1.71 | keep |
| 0166fc5e-9d80-41cb-a1be-a81559f4d4a5「And Env Tidy Command」 | 活跃 | 1.55 | keep |
| 0d7ddc25-e097-4436-82f4-1df99bcd230c「Feature admission command」 | 活跃 | 1.01 | keep |
| 20d2293a-a482-4779-b360-43593a4c9656「审计 AI-native 主题与实现」 | 活跃 | 1.43 | keep |
| 31507064-f3ec-41c2-85fb-eddbcbcb085c「审计 worktree 与 skill 流程」 | 活跃 | 1.44 | keep |
| 56e9af07-9b27-4b91-8056-55c5b66afbba「构建迁移至 K8s 探讨」 | 活跃 | 1.69 | keep |
| 5aeae647-5c8f-4338-ad07-ec6af8d4f842「Admit feature for session」 | 活跃 | 1.84 | keep |
| 722f2d98-6fe0-4a4e-8894-ee6d8de2b333「查看各 worktree 的在途变更」 | 活跃 | 1.48 | keep |
| 7b1ee817-0aa8-4c10-a98f-ce9ed12ff3d5「openspec explore」 | 活跃 | 1.50 | keep |
| 8c472fc4-8cc2-45f9-81f1-b325ae6413d9「规划下一轮并行迭代开发」 | 活跃 | 1.44 | keep |
| 8ea38c6d-9a33-48a0-a6ea-893dfb8d24a8「AI 原生循环闭环理念与文档审核」 | 活跃 | 0.73 | keep |
| 96d49d41-40c1-45a5-8b8e-17219b90a26c「openspec explore」 | 活跃 | 1.43 | keep |
| 96dcd68e-fb83-4ea9-b46d-cd7d2ed6d20a「未完成功能与优先项梳理」 | 活跃 | 0.95 | keep |
| b9b9ec0e-6ee7-4a81-a9c5-caf08d7739e4「Admit Feature Command」（当前会话） | 活跃 | 0.00 | keep（id 级保护） |
| d88f0b78-7d9e-41c5-9270-e3f0b3a6a626「Admit feature for session」 | 活跃 | 1.49 | keep |
| e6d9dafe-7ad5-4e3b-a8f7-8d5f9f7b7f33「修正 qualify 门禁阻断逻辑」 | 活跃 | 0.82 | keep |
| eac85a76-c4f0-46da-b316-e989f1ab9685「数据恢复占位会话」 | 活跃 | 1.49 | keep |
| fb7e90d5-ce5f-488e-bc3d-8d4b62faad5a「Spec 中不应指定测试机器」 | 活跃 | 1.86 | keep |

### 保留

| 对象 | 原因 |
|------|------|
| W1 `dsh-bf4c3105-6c56` | feature 态脏（未跟踪 `openspec/changes/fix-contract-test-ns-leak/` 等 in-progress 工件）→ 归 `and-feature-qualify` 固化 |
| W2 `feature/closeout-refactor` | feature 态脏（3 条 in-progress change 未跟踪）→ 归 `and-feature-qualify` |
| M master worktree | 工作区脏（两项他轮 staged 产物 `dev-notes/governance/20261116-214000/report.md`、`norms/business/.andops-norms.json` + `dev-notes/issues.md` 的 F-81 未提交台账行），owner=`and-feature-admit` → 归其收口 |
| 29 个会话 | 全部活跃（闲置 < 2 天），无归档动作 |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| （无） | - | - |

### 异常

| 停止点 | 原因 |
|--------|------|
| （无） | 本轮只读审计；盘点 `data_plane` 六面全 `ok`，无退化；无 git 写动作失败 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| `toolhive.tar` | /root（home 根） | 31 MB | 人 | 交人处置（物主确认后删除） | 下一轮该条记「已处置」或「保留（人判）」 | 首次 |
| `save101.sh` | /root（home 根） | 4 KB | 人 | 交人处置 | 同上 | 首次 |
| `work/`（脚本 11 个 + `build.log` 127 KB + `dissolve/` 1.7 GB + `spike/` 24 KB） | /root/work | 1.7 GB | 未归类 | 保守保留 + 待归类（疑为他项目 myagent 副本 + 开发期脚本） | 下一轮仍记「未归类」并附一次归类建议 | 首次 |
| `.andops/tmp/andops/`（历史一次性域：3 个 unit 域 + `master-dirty-backup-20261113` + `governance-orphan-20261113` + `t2-20261114-140507` + `stale-evidence-20261105` 等） | /root/.andops/tmp | 4.8 MB | 入口 | 入口「用后即清」（历史残留；经人工确认后由入口清理） | 下一轮该路径不再出现或记原因 | 首次 |
| `.andops/tmp/contract-ev/`、`myagent/`、`mynewapi/`、`deploy-master-*.log`、`check-pre.err`、`q-*.{sh,json,err}` | /root/.andops/tmp | 合计 < 1 MB | 未归类 | 保守保留 + 标注（他项目 / 历史轮次产物） | 下一轮仍记「未归类」并附归类建议 | 首次 |

- 依据：目标机只读盘点（`ls` / `du`，2026-11-18 09:35）；本 skill [禁止] 自行删除 / 移动，清理归物主（入口 `prune` 或人）。

## 图例

- 短把手：M = D:/code/andops（master worktree）；W1 = D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56；W2 = D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35；R1 = D:/code/andops/.agents/worktrees/redefine-product-theme（空壳）
- 会话：本报告以完整 id（前 12 位短写 + 标题）标识；`master 会话 ×29` 明细见「会话明细」节。
