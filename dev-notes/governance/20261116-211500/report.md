# worktree 环境治理报告 20261116-211500

- 时间：2026-11-16 21:15:00
- 应用：andops（DSH 装配面；`project_id_source=dsh`，未解析出 40 位 projectID）
- 执行入口：M（= D:/code/andops，master worktree）
- 数据面：dsh（宿主版本 N/A）+ `session_source=dsh` + `worktree_source=git` + `idle_source=file-mtime`；`changes_source=cli-failed:command not found ['openspec','list','--json']`（退化，已用外部 `openspec list --json` 校对：当前 0 个 change）；E3 宿主注册表对账 `N/A（dsh 无注册表）`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）+ 已合并载体残留（无主）+ 目标机分支残留（无主）+ 已归档会话（可删候选）+ stash 残留；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：2.5（`skills/and-env-tidy/references/governance-standards.md`）
- 会话闲置阈值：2 天（取源：项目 `.dsh/andops.yaml` 的 `skills.and-env-tidy.idle_days=2`；dsh 换算按 `idle_source=file-mtime`）
- 盘点取源：`inventory_source=self-run:按目录名排序的最近一份盘点 `dev-notes/analysis/20261116-worktree-audit-closeout-inflight/report.md` 头部 `master tip=7f94ff98`（11:28）早于本轮 admit（20:22）与今日 3 次合并，快照已失效（判据：头部 tip ≠ 当前 tip 4955fbb2），复用会给出过期在途/残留清单`

## 要点（先看这里）

- 需要你处理：3 项 — ① 目标机 19 棵已合并分支工作树 + 1 棵 detached 纯残留树 + 2 棵历史 T2 树 + 106 条无工作树分支 ref（存量，需 `and-feature-discard` 乙档批量 / 通道 3 逐对象授权）② 本地 W3 / W4 两棵脏 feature 工作树带**未入库 change 定义**（归 `and-feature-qualify` 固化，不能删）③ `stash@{1}` 14 件改动不可还原（丢弃即丢内容，需逐对象授权）
- 本轮动作：固化 0 / 清理 0 / 回收 0（含纯会话 0）——本 skill 只读；本轮 admit（20261116-202204）已完成本分支主回收，无遗留主回收对象落在 tidy 手上
- 未完成 / 异常：盘点 `changes_source` 退化（openspec 为 Windows `.cmd` shim，engine subprocess 不可执行）；F-52 会话折叠使「无会话」判定失真；生命周期 A 表缺 `stash` 类型；19 棵已合并分支工作树带不可还原未跟踪件致乙档「无损」前提不成立

## 总览（一行一会话）

> 行键＝会话。dsh 源链（`projcache` 投影）把本项目会话目录全部折叠到 `D:/code/andops`（F-52），故 17 个会话按 master 会话折叠为一行，明细见「会话明细」。

| 会话 | worktree | branch | changes | 状态 | 处置 |
|------|----------|--------|---------|------|------|
| master 会话 ×17（含当前会话 `d88f0b78`） | M | master | -> | 活跃（最大闲置 0.4 天） | 保留（全部在阈值内） |

## 残区（无会话对象）

> 不属于任何会话的 worktree / branch / 残留目录。**注意**：本仓 dsh 源链把会话目录折叠到 master（F-52），「无会话」判定被扭曲——下列 4 棵工作树是否真有会话须以宿主会话实态为补充判据，本轮按 git 状态只读记录、不处置。

| 对象类型 | 对象 | worktree | branch | 说明 |
|----------|------|----------|--------|------|
| worktree | W1 closeout-chain-hardening | W1 | `feature/closeout-chain-hardening` | 无会话残留（会话 `0166fc5e` 已由 admit 归档）；已合并、工作区干净（含 `temp/` 忽略件） |
| worktree | W2 dsh-712307ae-1487 | W2 | `feature/machine-pinning-guard` | 无会话残留；已合并但不干净（18 件未跟踪，含损坏路径目录） |
| worktree | W3 dsh-bf4c3105-6c56 | W3 | `dsh-bf4c3105-6c56` | 无会话残留；已合并但不干净（4 件未跟踪 = 未入库 change 定义） |
| worktree | W4 dsh-c51d59cd-9b35 | W4 | `feature/closeout-refactor` | 无会话残留；已合并但不干净（13 件未跟踪 = 分析报告 + 5 个 change 目录） |
| 残目录 | `temp_norms_master.txt` / `norms/business/.andops-norms.json` | M | -> | master 工作区滞留未跟踪件（执行入口自保护，不处置；已由 admit 报告记「异常」） |

## 候选对象（未合并）

> **契约小节**（`and-feature-discard` 候选来源）：所有**未合并 master** 的对象。

| 对象 | 类型 | change | 未合并原因 |
|------|------|--------|-----------|
| （无本地未合并对象） | -> | -> | 本地 3 条 feature 分支均 `merge-base --is-ancestor` 成立（见「已合并载体残留（无主）」）；目标机无工作树未合并分支 2 条见「目标机分支残留（无主）」 |

## 派生残留（无主）

> **契约小节**：集群侧对账产物（ns / 镜像 tag）。

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|------|----------|----------|--------------|
| （空集：`kubectl get ns` 共 10 个，其中 `andops*` 0 个） | -> | 归属标注 / 前缀均无命中；本轮 admit 已回收 `andops-feature-closeout-chain-hardening` 与 `andops-master`，复核消失 | -> |

## 已合并载体残留（无主）

> **契约小节**（`and-feature-discard` **乙档**候选来源）：主回收之后仍残留的**已合并 git 载体**。逐条带**尖端 SHA**。

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|------|------|----------|------------------------------------------|
| W1（`.agents\worktrees\closeout-chain-hardening`） | local-worktree | 2a0ef57a4d554d323395614eef82c441cb17ac25 | 0 件未跟踪；会话已归档（`archive_session` cleanup=retained）；内容不可完全还原（gitignored `temp/` 71 件开发期脚本/输出）→ admit 已记 `blocked-human`（报告 20261116-202204） |
| `feature/closeout-chain-hardening` | local-branch | 2a0ef57a4d554d323395614eef82c441cb17ac25 | 仍被 W1 checkout（删前须先移除工作树） |
| W2（`.agents\worktrees\dsh-712307ae-1487`） | local-worktree | f0a24373fdb32b96b190d583db98f097ae4682b0 | 18 件未跟踪；18 件未跟踪，含**损坏路径目录**（`D：codeandops…20261114-092523 2/…`，路径分隔符丢失所致），内容无从还原 → 通道 3 需逐对象授权 |
| `feature/machine-pinning-guard` | local-branch | f0a24373fdb32b96b190d583db98f097ae4682b0 | 仍被 W2 checkout（删前须先移除工作树） |
| W3（`.agents\worktrees\dsh-bf4c3105-6c56`） | local-worktree | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 4 件未跟踪；4 件未跟踪 = change `fix-contract-test-ns-leak` 全套（proposal/design/tasks/.openspec.yaml）**未入库** → 有落地价值，归 `and-feature-qualify` 固化，**不作乙档候选** |
| `dsh-bf4c3105-6c56` | local-branch | 34f9061c6aca9c4df7217ba3fa53c6b598ddc9f5 | 仍被 W3 checkout（删前须先移除工作树） |
| W4（`.agents\worktrees\dsh-c51d59cd-9b35`） | local-worktree | 1e4e532817786f165f119bf3645c6c19a9e0d1e0 | 13 件未跟踪；13 件未跟踪 = 1 份分析报告 + 5 个 change 目录（`add-duplicate-implementation-audit` / `align-assembly-face` / `align-norm-tiers` …）**未入库** → 归 `and-feature-qualify` 固化 |
| `feature/closeout-refactor` | local-branch | 1e4e532817786f165f119bf3645c6c19a9e0d1e0 | 仍被 W4 checkout（删前须先移除工作树） |
| `/root/.andops/worktrees/andops/feature/add-capability-unit-selection` | target-worktree | 5259e655e4 | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/add-concept-docs-norm` | target-worktree | 983bad991b | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/add-g3-reverify-guidance` | target-worktree | 2702ed0f7d | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/add-prose-style-norm` | target-worktree | 1998bd02c7 | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/add-runner-go-image` | target-worktree | 9fcff4817c | 8 件未跟踪 / 20 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/audit-qualify-admit-materials` | target-worktree | 0e9ccffd05 | 3 件未跟踪 / 5 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/converge-dev-notes-strata` | target-worktree(detached) | a9b2952b78 | 31 件未跟踪，逐件核对 **31/31 `same-path-equal`（与 master 同 blob）** → 内容可还原，交 discard 乙档（通道 2 白名单清理） |
| `/root/.andops/worktrees/andops/feature/define-andops-2x` | target-worktree | 8c90e02413 | 15 件未跟踪 / 27 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates` | target-worktree | a07af17a3e | 19 件未跟踪 / 30 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/enforce-branch-change-binding` | target-worktree | 279b7cf208 | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/fix-ev-root-clobber-in-verb-test` | target-worktree | 6965ddae7c | 6 件未跟踪 / 9 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity` | target-worktree | b510faf8f0 | 29 件未跟踪 / 43 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/fix-residue-and-merge-form` | target-worktree | ab3b79e45f | 19 件未跟踪 / 30 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings` | target-worktree | dc254a9bb3 | 11 件未跟踪 / 22 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/issue-ledger-redesign` | target-worktree | 97e6f5921b | 8 件未跟踪 / 19 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/machine-pinning-guard` | target-worktree | 44918771e5 | 31 件未跟踪 / 47 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp` | target-worktree | d51a36cf74 | 32 件未跟踪 / 43 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics` | target-worktree | 9d5b60729d | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/feature/retire-fallback-evidence-face` | target-worktree | 6e8043c6db | 24 件未跟踪 / 35 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/issue-ledger-redesign` | target-worktree | 2cea432577 | 13 件未跟踪 / 23 项忽略；分支已合并；未跟踪件多数 ABSENT（master 无同路径 blob）→ 通道 3 逐对象授权 |
| `/root/.andops/worktrees/andops/master-t2-20261115-001218` | target-worktree(detached) | 0f1d60b43b | 22 件未跟踪（T2 期证据副本，含不可还原件）→ 存量，交 discard 乙档 / 通道 3 |
| `/root/.andops/worktrees/andops/master-t2-20261115-103758` | target-worktree(detached) | 6305e1937c | 22 件未跟踪（T2 期证据副本，含不可还原件）→ 存量，交 discard 乙档 / 通道 3 |

- 判据结论口径：`safety-redlines.md` §三 判据①（逐件 `same-path-equal` / `blob-reachable`，忽略件并入）。本地 W1 有 71 件不可还原 `temp/`；W2 有 18 件（含损坏路径目录）无证据；目标机 20 棵未跟踪件多数 `ABSENT`（master 无同路径 blob）→ **乙档「已合并载体（无损）」前提对上述对象不成立**，须按通道 3 逐对象授权（丢失清单逐条落报告）。
- W3 / W4 的未跟踪件是**未入库的 change 定义**（有落地价值）：[禁止] 作乙档候选删除，[必须] 先由 `and-feature-qualify` 固化（落分支 + 提交 + 合并 + 推送）。
- 目标机 master 工作树（`c92f5453`，落后 master）为部署基准，[禁止] 清理；本轮未处置。

## 目标机分支残留（无主）

> **契约小节**：目标机 bare 仓（`~/.andops/repos/andops.git`）中**无工作树承载**的分支 ref。数据面 = 盘点 JSON 的 `target_branches`（`target_branches_source=observed`，126 条 = 20 条被工作树占用 + 104 条已合并孤儿 + 2 条未合并孤儿）。逐条带**尖端 SHA**。

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `closeout-chain-gaps` | orphan-merged | 45cd137f1fd1e0133e4e2da23897912eb0dfb43b | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-ai-native-practice-analysis` | orphan-merged | 03824adc47499a8884b88271175ab07c0238907e | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-ainative-shape-v3` | orphan-merged | 2cf280f51bc717591e4a19b01608d096739f37da | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-andops-install-registry-and-update-all` | orphan-merged | feaf9fd50d6c86c7784049dc618fa9229e8bd1de | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-andops-roadmap-and-architecture-overview` | orphan-merged | 755c9a87a85f7ba2b254b23c56a5735505f056f7 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-architecture-docs` | orphan-merged | 14d913aef59a40376b88d83ee97f41693cb8d736 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-branch-management-norm` | orphan-merged | a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-demand-backlog` | orphan-merged | 1295be1f0cd881c2c6b200db7b1af263dd09f79b | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-deploy-domain` | orphan-merged | 52a893a25a3d979f196c9db7b104892022c38212 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-deploy-execution-read-face` | orphan-merged | ccac29210f4d234c9a2ed66d10896f19d32d749a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-deploy-wait-semantics` | orphan-merged | feb84c42b1c29213699b92915dc4959686fdc78a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-derivation-migration-duty` | orphan-merged | 508d798a74b7c6e7c0b61eab634ccfad030ed579 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-derived-residue-reconciliation` | orphan-merged | d1d6136fd72911b55af5f26532fe163112c100be | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-dev-notes-openspec-norms` | orphan-merged | 453d2e0f3f3cacca3fbc63f6ab29af8fcedbc760 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-doc-layers-and-test-report` | orphan-merged | a54ec0b7b65fe88e42b600b6a2b87a7796d9d709 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-dsh-state-reader` | orphan-merged | 9b2efebe4669ad34172a1a88d5b107705db23a10 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-dsh-target` | orphan-merged | 7ef4eb30bde03218fabb7fb89bfc66303a2d7d80 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-exec-env-declaration` | orphan-merged | b7a3ec9257283b5bb576a40115fec40df05880f3 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-guard-test-norms` | orphan-merged | d613303c9ee4876ad7d5eae26117ef99c641ee43 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-host-clean-skill` | orphan-merged | 02dca6c6d5f4a4a068b53912acabb0acab4cb528 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-localenv-app-reclaim` | orphan-merged | 3840592dde962e1428ccd42b5ed8e9f26f4c18b0 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-machine-analysis-and-reclaim-hygiene` | orphan-merged | eb252dd5225963c2173f833c7c42d8cb18ed48c9 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-machine-egress-declaration` | orphan-merged | 0a772acfe7a7b322fffbfd62442f1562c33e212b | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-machine-env-skill` | orphan-merged | c45c8b0ff8aba49bd3ae5838f7ae350efba04083 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-reclaim-reference-and-evidence` | orphan-merged | 3257dafcfdd149ba11df0065bdb4f8b911747911 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-test-parallelism-and-stage-metering` | orphan-merged | cfec9756d36075c0a49de13ee42b55fe5a1dda52 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-testing-lead-article-series` | orphan-merged | be716ef7ceeeede4f172a251b457423ac1a4882f | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-worktree-merge-capability` | orphan-merged | 5676775192c7052ebcd0c8d5ef87a0ca316e03d8 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/admit-report-first` | orphan-merged | 2ca5e02578497e22d39c2d4506ff8b36dcfe9476 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/align-language-norm-mechanisms` | orphan-merged | 21d65cea2a6182acf1128e794e2ced8a1adfc49d | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/align-machine-domain-value-flow` | orphan-merged | 4878e29c1f3bc6dec6ed48b018c432d4701d7d3e | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/align-machine-image-reclaim-guard` | orphan-merged | 31dc16ad7552f4f1f54d6371c0715628093ce97a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/align-readiness-with-entry-local-model` | orphan-merged | f88706330cbcdc2add5dddd611485e92707dd71a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/align-skill-naming` | orphan-merged | 3564875ed245ca94415ce0c6375f92c3095441e0 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/anchor-tier-to-change-delta` | orphan-merged | 4524fa210553a188e04281cf2a3b38506ac4ce27 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/and-stale-cleanup` | orphan-merged | fac96ac8050fc94a50f414c508473ed2165198d2 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/and-update-prune` | orphan-merged | e294327a412b15c564dae13fb875e3b36a4f0eb7 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/auto-worktree-migration-on-opsx` | orphan-merged | 40bb36044e5ea0aeea64de0b8ece5b6d6132ecf0 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/cleanup-skill-asset-residue` | orphan-merged | c6d0ad11775df4a97718e4c9b559210000af2e01 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/cleanup-skills-zombie-copies` | orphan-merged | 17f75318eeecfeb9ca7ec12e20b357e65595a220 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/cleanup-userlevel-skill-residue` | orphan-merged | 9f15e41a0bca8e51ee06155b056b5968753aae9e | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/closeout-chain-hardening` | orphan-merged | cf3b077390f70640d5f12171d4d6f334a90193f9 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/closeout-pending-changes` | orphan-merged | 511d245f677896380f65ca9231c6c19d87546fe3 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/consolidate-governance-standard` | orphan-merged | 4ac203d17f220b1bd361060891efb9e7270b60cc | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/converge-audit-skill-structure` | orphan-merged | 89159c7b65e7f057213377bd2d61337a5ff82f7c | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/converge-closeout-terminals` | orphan-merged | 7b2eb35d78832840482230e761ac0bfd434108d4 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/converge-norm-topic-authority` | orphan-merged | ef0bd9224686680d06c8720d76df8507bf10baa1 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/converge-ops-deploy-contract` | orphan-merged | a0fd3182ec923bcd9b90fdfad8c0f9ab3b7076e6 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/converge-skill-contracts` | orphan-merged | 11c52764eb89dd8e9b8afe4aaa32980aa8a5b2e8 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/declare-registry-ui-surface` | orphan-merged | 028256373285630b40a3c1de82db2ce6d4134351 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/declare-test-activation-and-carrier` | orphan-merged | 9942de28ec53e88154354c52a72d3703bb886ebe | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/decouple-openspec-charter-andops` | orphan-merged | e0142c7d93870f815bc7ba1a74bb9dd652990fe8 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/define-deploy-domain-coordinates` | orphan-merged | 8ae0e9faa66b6362253e575191d0f56956cf2b82 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/define-deploy-standard` | orphan-merged | ea493f29c1ecf4dcd689c713a6e39c665c48fe5f | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/define-machine-addressing-and-transient-workspace` | orphan-merged | df9b94e9141bd28952f0db7352db392c9484dbfd | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/define-skill-classification` | orphan-merged | c3a4d58562e29e78ddc62bc514a89110063db8f7 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/define-test-completeness-contract` | orphan-merged | b65557dec47e307ce307b33a01d92e49ca922c4b | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/deploy-contract-convergence` | orphan-merged | 9939b775ce0349260d5b66f634e19ff853cb7c39 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/deploy-target-local-git-supply` | orphan-merged | 4d048211267f51e72d5bbc7c08fcd7f113e1f1a7 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/derive-base-domain-from-host` | orphan-merged | b9fd0ff65c80ea47eec0ee906101f6c9cc307152 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/embed-change-code-consistency-in-qualify` | orphan-merged | 33bb420a7fc3657cab4cda92d3d10c3632dadc66 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/extend-machine-observability-and-cpu-cap` | orphan-merged | a5aeaa3e5e42df7f9f9f3b93aad10db017af0127 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/extract-verification-pipeline-contract` | orphan-merged | 749c0a03fc07a93c816e26d63d9dcfc0b042b6a2 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/fill-concept-doc-norm-gaps` | orphan-merged | 3d202dac9dded030431d5ac22877e116add0e3b0 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/fill-design-doc-gaps` | orphan-merged | f47311b046c7ec25344fea67207fa674a0551994 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/fix-qualify-completeness-gate-determinacy` | orphan-merged | a86b2659bf32d9bf1366b08fda17497abd6dbafa | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/fix-worktree-orphan-residue` | orphan-merged | 39007c2eace8ce5e95e3faae689d398d962d0eef | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/governance-classify-contract` | orphan-merged | 759cd4d8c89973a4febcf99980467d8a9f2fa3ae | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/harden-skill-contract-boundaries` | orphan-merged | 4730066de25eb8ac0352874281e8423adbbefc4d | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/harden-skill-rename-residue` | orphan-merged | 9be02001384bdf9ab9549401fe49341987340468 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/make-machine-observe-bounded` | orphan-merged | 787a4358357a2e96674d913da57e04930926658d | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/master-worktree-ops-gate` | orphan-merged | 97f7544e1efc4de5fe33367df70e0bc4d271cbab | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/new-worktree` | orphan-merged | 7dc6c07433c00f758e0b177d29a535fabae15d19 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/norms-iteration` | orphan-merged | 88aaf0a82501dc9192abd4c3a6a19427be5221fc | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/principle-driven-skills` | orphan-merged | d62bf500d8d3138876cb2a8558bdb0a248fd9a46 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/recast-and-doctor-into-and-readiness` | orphan-merged | 3bea941a2327f59c31cd55d7c61fd77d084ea522 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/recoding-skills` | orphan-merged | 317fddbded10ff90c3cb2df0eb4f6531f14f665a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/record-known-issues` | orphan-merged | 388da0ec5180ad30171babebd73677bc1767873e | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/refactor-andops-cli-openspec-mode` | orphan-merged | a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/reframe-reports-human-readable` | orphan-merged | c054b7f0ab8f88fac1e31c08ec17a2c3634d2dd9 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/reframe-test-object-and-scope` | orphan-merged | f55f5cb85f17c2945bcffca155990986431784b5 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/relocate-app-artifacts-out-of-machine` | orphan-merged | 4caa17582c257fc03ac65c02de323e5675c03326 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/remove-orphan-reclaim-tool` | orphan-merged | 5340f991fb6ac780df75e06fdfbbb02297d2dbb5 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/remove-specs` | orphan-merged | 01f94db21dc2e38061ac13abf29e3a6b798cab73 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/rename-audit-family-two-segment` | orphan-merged | b74a3b8edcf23af97825fde71a4401e9a90cf81e | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/restore-agents-md-index` | orphan-merged | 006ae124d1b5502e828b795f7078b43fe7722c86 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/restore-norm-consistency-gate` | orphan-merged | 782d09988b501bcca28b26cb437532ce78f08e88 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/restructure-closeout-skills` | orphan-merged | f818d210b81e929ba00ba9aa2a886ee2fe84693b | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/retire-gate-tier-residue` | orphan-merged | 37e5463ee7e61f86baca881496a74d69794694b9 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/rework-installs-registry` | orphan-merged | bf01b40246286a64e67794282e88839d8e320085 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/scope-cli-deploy-to-main-worktree` | orphan-merged | e89348f6c16d0f6f3c0acf3d8fca70a70c049322 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/skill` | orphan-merged | 3c89aa7caccf85e36f9d3e4d756d8ed803f26329 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/sweep-norm-topic-authority-residue` | orphan-merged | 03cb5a92b50f82544b6ff93d6bcc0c69db9a9381 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/switch-base-domain-to-host-ip-nip-io` | orphan-merged | f99542fe1b3e33fd0737b2fe1af725d61323329a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/unify-lifecycle-object-list` | orphan-merged | 6007abc61b451aadf124d8a8b281863fc0020450 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/unify-test-evidence-contract` | orphan-merged | 71a1b2b51b1b82fbe25fc0a40670ad900687e830 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/upgrade-buildkit-and-realign-gc-policy` | orphan-merged | c5c6851cd3a4bc5ec1771e2747f7542e48d363d9 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/upgrade-skill` | orphan-merged | ae6e02bc422fdeefe02971cff0740fe01839379a | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/wire-plan-stance-assembly` | orphan-merged | c6e6d52f64c87fdc67d11cf5af30296dc16f9a33 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/wire-priority-contract-consumers` | orphan-merged | cacd8cdf4a68cbbcaf51a1571b377b7506fc8e41 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/wire-session-ops` | orphan-merged | 7ca50f5a96d7c901dea10362f663d441f63d95d4 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/wire-test-plan-gate` | orphan-merged | c65adf8b08754e0573952c8548586cca68777f93 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/worktree-manager` | orphan-merged | 8ce56e16c695321f224cc9f323a6aea7727a5401 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `update-vision-add-article` | orphan-merged | 8f542a3e0928c42e1db8b3a5755e283c5a7828b7 | 无工作树承载；主回收未覆盖（本轮 admit 只处理本分支） |
| `feature/add-host-liveness-probe` | orphan-unmerged | 529077cf2b4f3dc4e2b527ab6dcc510546186ec5 | 落后 master 657 提交；内容经人核对已被 master 取代或未落地 → 甲档逐对象授权 |
| `feature/align-machine-dashboard-catalog` | orphan-unmerged | 2905bdae908573297753c8006df1fdf37c24928b | 落后 master 504 提交；内容经人核对已被 master 取代或未落地 → 甲档逐对象授权 |

- **候选 ≠ 授权**：删除按 `and-feature-discard` 的 `references/discard-standards.md` 授权与复验执行；本 skill 只读枚举，[禁止] 删除目标机分支。

## 已归档会话（可删候选）

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：`archived_sessionIds` 命中且目录仍存在。`archived_sessions_source=observed`。

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| 2ccbf186-9796-4c36-a6e4-1aa0c1ccdfff | F-19 与 F-05 修复会话 | `~/.dsh/sessions/--D-code-andops--/session-2ccbf186…` | 29.6 KB | 0.03 |
| 3fbda75a-7ad1-4b65-8e64-5d69b44d15f0 | 【数据恢复占位会话】 | 同上 | 32.5 KB | 0.02 |
| 4dc33f2a-12f7-41d3-bf48-7026a32ec701 | 【数据恢复占位会话】 | 同上 | 29.2 KB | 0.02 |
| 667c8d9b-355c-4b8e-9e38-6ec43a53a6e5 | 【数据恢复占位会话】 | 同上 | 38.7 KB | 0.09 |
| aff36d82-2484-49ee-8308-fde3149e0f9f | 会话归档与删除功能开发 | 同上（工作树目录已不在磁盘） | 1,219.2 KB | 0.05 |
| be63b007-f1e7-4f9c-9fa4-f71493c7d59d | 路线图第七行高优问题 | 同上 | 28.4 KB | 0.02 |
| dcc15905-2459-4ce9-af55-2993bbb5038d | 【数据恢复占位会话】 | 同上 | 30.1 KB | 0.02 |

- 「可删候选」[禁止] 读作授权：删除经 `and-feature-discard` 的 `delete_session`（前置已归档、`dry_run` 预览、逐对象授权 + 丢失清单）。本轮新增 1 条（`0166fc5e`）已由 admit 归档，其目录仍占盘（见 C 表）。

## stash 残留

> **契约小节**（`and-feature-discard` 甲档候选来源 · **需逐对象授权**）：`stashes_source=observed`。可还原 = 全部改动件在可达对象集内（判据 `safety-redlines.md` §三）。

| ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|
| stash@{0} | 394dd9cc06688fb71fb600ae26cf95448bbc0270 | 1 文件（`.opencode/commands/and-openspec-upstream-audit.md` description 微调；master 基线保全） | 是（`restorable=true` / 0 件不可达） |
| stash@{1} | f04c071979f2bc47479a7d22735474fef62d1010 | 14 文件（`upgrade-buildkit` 迭代旧快照 + `machine-standards`/`baseline.env` 等；2026-10-24 保全） | **否（附因）**：14/14 件不可达（`restorable=false`）→ 丢弃即丢内容，[必须] 展示丢失清单后逐对象授权 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../../_shared/references/lifecycle-object-contract.md` §四）：tidy 阶段**只读**本轮 C 实例行，`audit` 结果不改写 `state`。下表为本轮被审计对象所对应的 C 行（取自 `dev-notes/feature/2026.11.16-closeout-chain-hardening/lifecycle.json`，状态为 admit 轮终态，tidy [禁止] 回改）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feature-branch | feature-branch | feature/closeout-chain-hardening | ephemeral | repo | admit | blocked | reclaim | - | 本地分支仍被本地工作树 checkout（git worktree list 显示），不可删；见 local-worktree 行 | blocked-human | null | null |
| local-worktree | local-worktree | D:/code/andops/.agents/worktrees/closeout-chain-hardening | ephemeral | repo | admit | blocked | reclaim | - | 保留：gitignored temp/ 71 件（开发期补丁脚本 + 输出）无 blob-reachable / same-path-equal 证据，按 safety-redlines §三 判据① 不可自删；丢失清单见收口报告「异常」；交 and-feature-discard 乙档 | blocked-human | null | null |
| target-worktree | target-worktree | /root/.andops/worktrees/andops/feature/closeout-chain-hardening | ephemeral | machine | admit | reclaimed | reclaim | - | ssh 直驱 git worktree remove rc=0（无 --force）：注册已移除 + DIR_GONE；忽略件 324 件全为工具生成缓存（node_modules 248 / __pycache__ 72 / .pytest_cache 4），报告列明判定依据 | null | null | null |
| k8s-ns | k8s-ns | andops-feature-closeout-chain-hardening | ephemeral | machine | admit | reclaimed | reclaim | - | admit 轮经入口 recycle --env test --branch feature/closeout-chain-hardening：已回收=1 已不存在=0 不应删=0 删除失败=0，复核 ns 消失；kubectl 无 andops ns | null | null | null |
| remote-ref | remote-ref | origin/feature/closeout-chain-hardening | ephemeral | repo | admit | reclaimed | reclaim | - | git push origin --delete → [deleted]；ls-remote 空；尖端 SHA 2a0ef57a4d554d323395614eef82c441cb17ac25 | null | null | null |
| session | session | session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | admit | archived | archive-session | - | archive_session 直驱（wait_cleanup_ms=30000）；archivedSessionIds 命中；cleanup=retained（分支始终保留，不作为工作树已删证据） | null | null | human |
| job-static-late | job | andops-static-shell-syntax-1794831002 | ephemeral | machine | admit | reclaimed | reclaim | - | 随 ns 删除连带 GC（recycle 复核后 job/pod 均无） | null | null | null |
| k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | up 幂等建 ns → e2e 演练 recycle ×2 自闭环；复核 kubectl 无 andops ns | null | null | null |

- 契约缺口（本轮实测）：`stash` 无 A 表 `object_type`，故 stash 残留无法落 C 行（只入上方契约小节）；已登记 F-70（规范域 P2）。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|------|------|-----------|------------------|------|
| （无） | -> | -> | -> | -> |

- 判定：本项目无「有未提交工作 / 未入主干提交」的游离态。唯一 detached 现场 `~/.andops/worktrees/andops/feature/converge-dev-notes-strata`（HEAD `a9b2952b` 已是 master 祖先）31 件未跟踪件经逐件核对 **31/31 = `same-path-equal`（与 master 同路径 blob 逐字节相同）** → 无待固化工作，属已合并载体残留（见上节）。
- 另有 3 棵**有 checkout 分支**的脏工作树（W2 / W3 / W4）：feature 态固化 [禁止] 由本 skill 执行，保留并报告（W3 / W4 归 `and-feature-qualify` 固化）。

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|----------|------|------|
| worktree | -> | 未执行（本 skill [禁止] 删除代码对象；终端态残留已入契约小节交 `and-feature-discard`） |
| branch | -> | 未执行（同上） |
| session | -> | 未执行（本轮无超阈值会话；归档动作见下节） |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|------|-----------|-------------|----|---------|
| `feature/closeout-chain-hardening`（本轮 admit 主回收） | `feature/closeout-chain-hardening` | 已移除（admit 轮 `git worktree remove` rc=0） | 已回收（`recycle` 已回收=1，复核消失） | 跳过（零工作负载，候选空集 `not_applicable`） |
| 其余 20 棵（存量） | 各 feature 分支 | 跳过（存量，交 discard 乙档） | 已不存在（`kubectl` 无 `andops*` ns） | 跳过（同上） |

- **主回收在 admit**：本轮 `andops-feature-closeout-chain-hardening` / `andops-master` 已由 admit 回收并复核消失；本 skill 只读复核，无自有回收动作。入口 `recycle` / `prune` 未由本 skill 驱动（[禁止]）。

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|-----------------|-------|------|-------------|------|
| `andops/runner-node`、`andops/runner-go`、`andops/runner-python` | 各 1+ tag（共享 runner 基础镜像栈） | 未测得（registry 画像为线下提供，本轮仅有 `_catalog` 只读清单） | 全部测试轮引用 | **保留**（集群共享供给；误删会破坏后续全部测试，F-36 历史事故） |
| `andops`（应用镜像命名空间） | 0 | 0 | 无 | **无清理候选**（零工作负载项目，`build` 零镜像；入口 `prune --dry-run` 判「候选空集 not_applicable」） |
| `andops-regression/*`、`myagent/*`、`mynewapi/*` 等 | 多 | 未测得 | 非本项目（机器域其他租户） | 保留（[禁止] 跨项目处置） |

- 依据：机器侧 registry 占用画像本轮**未取得**（线下提供通道未送达）→ 本表以 `_catalog` 只读清单 + 分支台账合成，占用列记「未测得」（[禁止] 臆造大小）。
- [必须] 本 skill 不自动删；人工从本报告确认后，经入口 `prune` 执行（本轮无候选，故无需确认动作）。

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|------|------|------|-----------|
| （无） | -> | -> | -> |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|------|------|------|------|
| master 会话 / 游离会话 | （无超阈值会话） | 最大 0.4 天 < 2 天 | 保留（活跃） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|------|------|------|------|
| `04d5451e-bd2f-4927-895f-1a61bed88161` | subagent（父 0166fc5e） | 0.2 天 | 保留（活跃） |
| `28f3d2d9-bae1-4296-ab59-94aa24cdc626` | subagent（父 d88f0b78） | 0.04 天 | 保留（活跃） |
| `36a01313-5851-4085-9fc5-03d115879655` | subagent（父 0166fc5e） | 0.19 天 | 保留（活跃） |
| `4979ad8f-7c56-4e30-95f5-95f2537f3493` | subagent（父 0166fc5e） | 0.13 天 | 保留（活跃） |
| `927cf4c4-242c-4a86-ac81-72c1290bfae3` | subagent（父 0166fc5e） | 0.22 天 | 保留（活跃） |
| `9732692b-a30c-4456-9a5e-afe00a253047` | subagent（父 0166fc5e） | 0.22 天 | 保留（活跃） |
| `a906fac2-92d7-4050-a97a-4557c41f7ea8` | subagent（父 d88f0b78） | 0.03 天 | 保留（活跃） |
| `cf8b7477-222b-4708-911c-58bb82069786` | subagent（父 0166fc5e） | 0.22 天 | 保留（活跃） |
| `db56398b-aa01-447a-b4ed-9db7d7661d1d` | subagent（父 0166fc5e） | 0.13 天 | 保留（活跃） |
| `fbff5a8e-9beb-42e4-9b5c-ff12c90be643` | subagent（父 0166fc5e） | 0.21 天 | 保留（活跃） |
| `0166fc5e-9d80-41cb-a1be-a81559f4d4a5` | 顶层 | 0.05 天 | 保留（活跃） |
| `56e9af07-9b27-4b91-8056-55c5b66afbba` | 顶层 | 0.19 天 | 保留（活跃） |
| `5aeae647-5c8f-4338-ad07-ec6af8d4f842` | 顶层 | 0.34 天 | 保留（活跃） |
| `722f2d98-6fe0-4a4e-8894-ee6d8de2b333` | 顶层 | 0.01 天 | 保留（活跃） |
| `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626`（当前会话） | 顶层 | 0.01 天 | 保留（活跃） |
| `eac85a76-c4f0-46da-b316-e989f1ab9685` | 顶层 | 0.41 天 | 保留（活跃） |
| `fb7e90d5-ce5f-488e-bc3d-8d4b62faad5a` | 顶层 | 0.35 天 | 保留（活跃） |

### 保留

| 对象 | 原因 |
|------|------|
| M（master 工作树） | 执行入口自保护；工作区 2 件未跟踪为滞留（归本地环境治理） |
| W1 | 已合并但内容不可完全还原（`temp/` 71 件）→ admit 已记 `blocked-human`，交 discard 乙档 |
| W2 | **feature 态脏（归 and-feature-qualify）**；且含损坏路径目录，需逐对象授权 |
| W3 | **feature 态脏 + 未入库 change 定义（归 and-feature-qualify 固化）** |
| W4 | **feature 态脏 + 未入库 change 定义（归 and-feature-qualify 固化）** |
| 目标机 master 工作树 | 部署基准（[禁止] 清理） |
| 目标机 20 棵分支工作树 | 存量已合并载体，待 discard 乙档/通道 3（本 skill [禁止] 删除） |

### 卡死

| 对象 | 原因 | 建议 |
|------|------|------|
| （无） | -> | -> |

### 异常

| 停止点 | 原因 |
|--------|------|
| 盘点（非停止，记账） | `changes_source=cli-failed:command not found ['openspec','list','--json']`：`openspec` 在 Windows 上只有 `.cmd` shim，`worktree_inventory.py` 的 subprocess（无 shell）解析不到 → `changes=[]`，change 状态门控 fail-open。已用外部 `openspec list --json` = 0 change 校对，登记台账 |
| 盘点（非停止，记账） | `session_source=dsh` 的 `projcache` 投影把 17 个会话目录全部折叠到 `D:/code/andops`（既有 F-52）→「无会话」判定失真，残区 4 棵按 git 状态只读记录、不据此删 |
| 契约（非停止，记账） | `stash` 无生命周期 A 表 `object_type` → C 表落不了 stash 行（本轮已登记台账） |
| 回收（非停止，记账） | 目标机 19 棵已合并分支工作树未跟踪件多数 `ABSENT` → 乙档「无损」前提不成立，须通道 3 逐对象授权；非本 skill 可处置 |
| 治理（台账，非停止） | 本轮登记 4 项：F-69（P0，Windows `.cmd` shim 致 `changes_source` 退化 → change 门控 fail-open）、F-70（生命周期 A 表缺 `stash` 类型）、F-71（损坏路径段落盘）、F-72（暂缓：W3/W4 未入库 change 定义悬空，复议触发点 = 下轮本 skill 将其列清理候选或 `and-feature-qualify` 启动固化）；第 3 项（19 棵工作树带不可还原未跟踪件）查重后**并入既有 F-38**（复核仍为开放态，补「存量 20 棵 / 乙档前提不成立」证据），未新立行 |
| 治理（台账并发写，非停止） | 执行期间台账出现并发写者（`F-66` / `F-67` / `F-68` 非本会话所写）→ 造成 `F-68` 行与本会话 `F-69` 行粘连，已修复粘连、未改他人内容；且 `F-68` 声称「`dev-notes/governance/20261116-211500` 为空目录」在 21:31 后已不成立（本报告已落盘），建议其登记者复核/关闭。`check_issue_ledger.py` / `check_demand_backlog.py` 复跑均 rc=0 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|------|------|------|-------|------|----------|----------|
| `toolhive.tar` | 目标机 home 根 | 32.4 MB | 人 | 物主确认后删除 | 下轮不再出现在本节 | 保留（F-54 已登记） |
| `save101.sh` | 目标机 home 根 | 140 B | 人 | 物主确认后删除 | 同上 | 保留（F-54） |
| `~/work/`（约 20 件一次性演练脚本） | 目标机 home 根 | 未测得 | 人 | 物主确认后删除 | 同上 | 保留（F-54） |
| `~/.andops/evidence/`（2 个历史 T2 证据档案） | 目标机 `.andops` 根 | 未测得 | 未归类 | 保守保留 + 归类建议（建议并入 `~/.andops/tmp/` 一次性域或回传后删除） | 下轮记「未归类」+ 归类建议前进 | 保留（F-54 补记） |
| `~/.andops/tmp/`（`deploy-master-*.log` 2 件 + `check-pre.err` + `contract-ev/`） | 目标机一次性域 | 未测得 | 入口 | 入口「一次性域用后即清」自清 | 该路径不再出现在下轮本节 | 保留（历史轮遗留，非本轮） |
| `~/.andops/worktrees/andops/dev-notes/governance/` | 目标机工作树根 | 空壳子树 | 未归类 | 保守保留 + 归类建议（疑为落点拼接错误产物） | 下轮记「未归类」+ 建议 | 首次 |
| `~/.andops/worktrees/andops/feature/`（目录壳，无工作树注册） | 目标机工作树根 | 0 件 | 未归类 | 保守保留 + 归类建议（工作树父目录，非对象） | 同上 | 首次 |

- 依据：目标机只读盘点（`ls` / `find`）+ owner 三分；本 skill [禁止] 自行删除，清理归物主（入口 `prune` 或人）。
- 验收：下一轮报告该条状态 [必须] 前进（`已处置` 或 `保留（人判）`）。

## 图例

- 短把手：M = D:/code/andops（master worktree）；W1 = D:/code/andops/.agents/worktrees/closeout-chain-hardening；W2 = D:/code/andops/.agents/worktrees/dsh-712307ae-1487；W3 = D:/code/andops/.agents/worktrees/dsh-bf4c3105-6c56；W4 = D:/code/andops/.agents/worktrees/dsh-c51d59cd-9b35。
- 会话：当前会话 `d88f0b78-7d9e-41c5-9270-e3f0b3a6a626`（lead）；本轮由 admit 归档的 `0166fc5e-9d80-41cb-a1be-a81559f4d4a5`。
- 目标机：`root@192.168.56.101`（`.dsh/machines/active=101`）；项目 bare 仓 `~/.andops/repos/andops.git`。
