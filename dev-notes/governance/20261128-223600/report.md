# worktree 环境治理报告 20261128-223600

- 时间：2026-11-28 22:36:00
- 应用：andops（dsh 源链解析；盘点 projectID 未回填）
- 执行入口：M（`D:/code/andops`，master worktree）
- 数据面：dsh；`session_source=dsh`；`worktree_source=git`；`data_plane={"changes":ok,"sessions":ok,"attribution":ok,"target_branches":ok,"worktrees":ok,"stashes":unobserved}`
- 受众面：人读面 = 要点/总览/残区/图例；交接面 = 候选对象（未合并）+ 派生残留（无主）；机器读面 = 无
- 操作档（profile）：apply
- 环境看管规范版本：v2.8
- 会话闲置阈值：2 天（取源：`.dsh/andops.yaml` `skills.and-env-tidy.idle_days`；dsh `idle_source=file-mtime`）
- 盘点取源：`inventory_source=self-run:最近盘点 20261116 已 12 天，且本轮 admit 已改变分支 / 工作树 / 会话面，复用会失真`

## 要点（先看这里）

- 需要你处理：4 项 — 目标机 bare 仓 100 条无工作树已合并分支、6 个已合并载体目标机工作树、24 条已归档会话待删除授权、`andops-feature-add-ghcr-mirror-acceleration` ns 1 个；另有 `runs/` 体积超线（19.2MB > 12MB）与 101 未观测。
- 本轮动作：固化 0 / 清理 0 / 回收 15（含纯会话 15，仅归档，不删）
- 未完成 / 异常：115 共享 master 工作树有本地改动，`--ff-only` 未推进（T2 用 origin/master 独立树）；target stash 未观测；101 不可达。

## 项目总览

| 会话 | worktree | branch | changes | 状态 | 处置 |
|---|---|---|---|---|---|
| master 会话 ×59（明细见「会话明细」） | M | - | - | 活跃/闲置混合 | 保留；15 条闲置 top-level 归档 |

## 游离态固化

本轮无游离态（detached、无会话）对象可固化；本地 worktree 仅 master（部署基准，keep），feature 态 0。

## 残区（无会话对象）

| 对象类型 | 对象 | worktree | branch | 说明 |
|---|---|---|---|---|
| 残目录 | `.agents/worktrees/align-norm-four-layers` | - | - | 未注册空目录（0 文件），已合并分支旧残留 |
| 残目录 | `.agents/worktrees/closeout-gate-consistency` | - | - | 未注册空目录（0 文件），已合并分支旧残留 |

## 清理审计（只读）

已合并代码对象的主回收已在 admit 轮完成；本地工作树 / 分支 / 远端 ref 无残留；目标机与 101 残留转入下方契约小节，本 skill 不执行删除。

## 候选对象（未合并）

| 对象 | 类型 | change | 未合并原因 |
|---|---|---|---|
| — | — | — | 本轮无未合并对象（本地 feature 分支 0、target orphan-unmerged 0） |

## 派生残留对账（只读）

集群侧只读枚举 115：`andops-master`（master，keep）与 `andops-feature-add-ghcr-mirror-acceleration`（归属分支已合并，残留）；101 不可达记未观测。

## 派生残留（无主）

| 对象 | 归属分支 | 判定依据 | 丢失清单摘要 |
|---|---|---|---|
| `andops-feature-add-ghcr-mirror-acceleration` | `feature/add-ghcr-mirror-acceleration` | 已合并（目标机分支 ref 仍为 orphan-merged） | 零工作负载 ns（无应用 PVC / release） |

## 已合并载体残留（无主）

| 对象 | 类型 | 尖端 SHA | 未收敛项（附「可由 git 还原」判据结论） |
|---|---|---|---|
| `/root/.andops/worktrees/andops/feature/add-async-test-verbs` | target-worktree | `6b293482de6b3af8fa8547cf69e477cc5dd8963d` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |
| `/root/.andops/worktrees/andops/feature/add-worktree-audit-skill` | target-worktree | `08c05f6980608a1e09cf739e38f9c1b463efaf91` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |
| `/root/.andops/worktrees/andops/feature/allow-verification-mutations` | target-worktree | `c5fcf00384653f4cf9e32193adf0a94509b41a5a` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |
| `/root/.andops/worktrees/andops/feature/fix-deploy-wait-predicate` | target-worktree | `9e95e46942e1df9732a30cd12b77382e6a1fe9d5` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-115` | target-worktree | `62eff6e5fdbf4ffe92a589ccdcfdadaaeef4d686` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |
| `/root/.andops/worktrees/andops/feature/recast-worktree-audit-report-for-human-reading` | target-worktree | `b2128a99bffb14702ab9df0c749a8d8c93bf35da` | 分支已并入 master；目标机工作树未回收（交 discard 乙档） |

## 目标机分支残留（无主）

| 对象（分支名） | 类型 | 尖端 SHA | 未收敛项 |
|---|---|---|---|
| `feature/add-ai-native-practice-analysis` | orphan-merged | `03824adc47499a8884b88271175ab07c0238907e` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-ainative-shape-v3` | orphan-merged | `2cf280f51bc717591e4a19b01608d096739f37da` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-andops-install-registry-and-update-all` | orphan-merged | `feaf9fd50d6c86c7784049dc618fa9229e8bd1de` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-andops-roadmap-and-architecture-overview` | orphan-merged | `755c9a87a85f7ba2b254b23c56a5735505f056f7` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-architecture-docs` | orphan-merged | `14d913aef59a40376b88d83ee97f41693cb8d736` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-branch-management-norm` | orphan-merged | `a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-capability-unit-selection` | orphan-merged | `2ef5a850991641ab565ab02dada6e9e3e97d675e` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-concept-docs-norm` | orphan-merged | `068e6f297cf04332e9dd8a183957eb3825136c66` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-deploy-domain` | orphan-merged | `52a893a25a3d979f196c9db7b104892022c38212` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-deploy-execution-read-face` | orphan-merged | `ccac29210f4d234c9a2ed66d10896f19d32d749a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-deploy-wait-semantics` | orphan-merged | `b1f91d357a9f5707556ec76d7cdac77552066a81` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-derivation-migration-duty` | orphan-merged | `508d798a74b7c6e7c0b61eab634ccfad030ed579` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-derived-residue-reconciliation` | orphan-merged | `d1d6136fd72911b55af5f26532fe163112c100be` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-dev-notes-openspec-norms` | orphan-merged | `453d2e0f3f3cacca3fbc63f6ab29af8fcedbc760` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-doc-layers-and-test-report` | orphan-merged | `a54ec0b7b65fe88e42b600b6a2b87a7796d9d709` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-exec-env-declaration` | orphan-merged | `b7a3ec9257283b5bb576a40115fec40df05880f3` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-ghcr-mirror-acceleration` | orphan-merged | `7e0c361eeab8b318eb5ffaf275c5f84542a10c87` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-guard-test-norms` | orphan-merged | `d613303c9ee4876ad7d5eae26117ef99c641ee43` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-host-clean-skill` | orphan-merged | `02dca6c6d5f4a4a068b53912acabb0acab4cb528` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-localenv-app-reclaim` | orphan-merged | `3840592dde962e1428ccd42b5ed8e9f26f4c18b0` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-machine-analysis-and-reclaim-hygiene` | orphan-merged | `eb252dd5225963c2173f833c7c42d8cb18ed48c9` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-machine-egress-declaration` | orphan-merged | `0a772acfe7a7b322fffbfd62442f1562c33e212b` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-machine-env-skill` | orphan-merged | `c45c8b0ff8aba49bd3ae5838f7ae350efba04083` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-prose-style-norm` | orphan-merged | `1f91f782141b34ab222b17120f7264bbd4068f40` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-reclaim-reference-and-evidence` | orphan-merged | `1f7798bfd20cb32c631d28b4d96f5ba798594ecf` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-runner-go-image` | orphan-merged | `2da3342ff0076f3ba65a21a4f8572bd436ef1883` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-testing-lead-article-series` | orphan-merged | `be716ef7ceeeede4f172a251b457423ac1a4882f` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/add-worktree-merge-capability` | orphan-merged | `5676775192c7052ebcd0c8d5ef87a0ca316e03d8` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/admit-report-first` | orphan-merged | `2ca5e02578497e22d39c2d4506ff8b36dcfe9476` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/align-language-norm-mechanisms` | orphan-merged | `e552f1892f1aad02ba204bbdf9030d3d62c394ae` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/align-machine-domain-value-flow` | orphan-merged | `4878e29c1f3bc6dec6ed48b018c432d4701d7d3e` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/align-machine-image-reclaim-guard` | orphan-merged | `31dc16ad7552f4f1f54d6371c0715628093ce97a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/align-readiness-with-entry-local-model` | orphan-merged | `f88706330cbcdc2add5dddd611485e92707dd71a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/align-skill-naming` | orphan-merged | `3564875ed245ca94415ce0c6375f92c3095441e0` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/anchor-tier-to-change-delta` | orphan-merged | `4524fa210553a188e04281cf2a3b38506ac4ce27` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/and-stale-cleanup` | orphan-merged | `fac96ac8050fc94a50f414c508473ed2165198d2` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/and-update-prune` | orphan-merged | `e294327a412b15c564dae13fb875e3b36a4f0eb7` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/audit-qualify-admit-materials` | orphan-merged | `5b5ddd109f7deeaf6db4bdbe6943c34973fe546d` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/auto-worktree-migration-on-opsx` | orphan-merged | `40bb36044e5ea0aeea64de0b8ece5b6d6132ecf0` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/cleanup-skill-asset-residue` | orphan-merged | `c6d0ad11775df4a97718e4c9b559210000af2e01` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/cleanup-skills-zombie-copies` | orphan-merged | `17f75318eeecfeb9ca7ec12e20b357e65595a220` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/cleanup-userlevel-skill-residue` | orphan-merged | `9f15e41a0bca8e51ee06155b056b5968753aae9e` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/closeout-pending-changes` | orphan-merged | `511d245f677896380f65ca9231c6c19d87546fe3` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/consolidate-governance-standard` | orphan-merged | `4ac203d17f220b1bd361060891efb9e7270b60cc` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/converge-audit-skill-structure` | orphan-merged | `89159c7b65e7f057213377bd2d61337a5ff82f7c` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/converge-closeout-terminals` | orphan-merged | `7b2eb35d78832840482230e761ac0bfd434108d4` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/converge-norm-topic-authority` | orphan-merged | `ef0bd9224686680d06c8720d76df8507bf10baa1` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/converge-ops-deploy-contract` | orphan-merged | `a0fd3182ec923bcd9b90fdfad8c0f9ab3b7076e6` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/converge-skill-contracts` | orphan-merged | `11c52764eb89dd8e9b8afe4aaa32980aa8a5b2e8` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/declare-registry-ui-surface` | orphan-merged | `028256373285630b40a3c1de82db2ce6d4134351` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/declare-test-activation-and-carrier` | orphan-merged | `9942de28ec53e88154354c52a72d3703bb886ebe` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/decouple-openspec-charter-andops` | orphan-merged | `e0142c7d93870f815bc7ba1a74bb9dd652990fe8` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/define-deploy-domain-coordinates` | orphan-merged | `8ae0e9faa66b6362253e575191d0f56956cf2b82` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/define-deploy-standard` | orphan-merged | `ea493f29c1ecf4dcd689c713a6e39c665c48fe5f` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/define-machine-addressing-and-transient-workspace` | orphan-merged | `df9b94e9141bd28952f0db7352db392c9484dbfd` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/define-test-completeness-contract` | orphan-merged | `b65557dec47e307ce307b33a01d92e49ca922c4b` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/deploy-contract-convergence` | orphan-merged | `9939b775ce0349260d5b66f634e19ff853cb7c39` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/deploy-target-local-git-supply` | orphan-merged | `4d048211267f51e72d5bbc7c08fcd7f113e1f1a7` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/derive-base-domain-from-host` | orphan-merged | `b9fd0ff65c80ea47eec0ee906101f6c9cc307152` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/embed-change-code-consistency-in-qualify` | orphan-merged | `33bb420a7fc3657cab4cda92d3d10c3632dadc66` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/extend-machine-observability-and-cpu-cap` | orphan-merged | `a5aeaa3e5e42df7f9f9f3b93aad10db017af0127` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/extract-verification-pipeline-contract` | orphan-merged | `749c0a03fc07a93c816e26d63d9dcfc0b042b6a2` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/fill-design-doc-gaps` | orphan-merged | `f47311b046c7ec25344fea67207fa674a0551994` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/fix-anchor-line-pairing` | orphan-merged | `5ac89ab7182079c029835d347ef6874595e0b3d3` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/fix-qualify-completeness-gate-determinacy` | orphan-merged | `a86b2659bf32d9bf1366b08fda17497abd6dbafa` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/fix-test-contract-audit-findings` | orphan-merged | `c45fa463305fb595852016bafcac08d583fa9c46` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/fix-worktree-orphan-residue` | orphan-merged | `39007c2eace8ce5e95e3faae689d398d962d0eef` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/governance-classify-contract` | orphan-merged | `759cd4d8c89973a4febcf99980467d8a9f2fa3ae` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/harden-skill-contract-boundaries` | orphan-merged | `4730066de25eb8ac0352874281e8423adbbefc4d` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/harden-skill-rename-residue` | orphan-merged | `9be02001384bdf9ab9549401fe49341987340468` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/make-machine-observe-bounded` | orphan-merged | `787a4358357a2e96674d913da57e04930926658d` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/master-worktree-ops-gate` | orphan-merged | `97f7544e1efc4de5fe33367df70e0bc4d271cbab` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/new-worktree` | orphan-merged | `7dc6c07433c00f758e0b177d29a535fabae15d19` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/norms-iteration` | orphan-merged | `88aaf0a82501dc9192abd4c3a6a19427be5221fc` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/principle-driven-skills` | orphan-merged | `d62bf500d8d3138876cb2a8558bdb0a248fd9a46` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/recast-and-doctor-into-and-readiness` | orphan-merged | `3bea941a2327f59c31cd55d7c61fd77d084ea522` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/recoding-skills` | orphan-merged | `317fddbded10ff90c3cb2df0eb4f6531f14f665a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/refactor-andops-cli-openspec-mode` | orphan-merged | `a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/reframe-reports-human-readable` | orphan-merged | `c054b7f0ab8f88fac1e31c08ec17a2c3634d2dd9` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/reframe-test-object-and-scope` | orphan-merged | `f55f5cb85f17c2945bcffca155990986431784b5` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/relocate-app-artifacts-out-of-machine` | orphan-merged | `4caa17582c257fc03ac65c02de323e5675c03326` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/remove-orphan-reclaim-tool` | orphan-merged | `5340f991fb6ac780df75e06fdfbbb02297d2dbb5` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/remove-specs` | orphan-merged | `01f94db21dc2e38061ac13abf29e3a6b798cab73` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/rename-audit-family-two-segment` | orphan-merged | `b74a3b8edcf23af97825fde71a4401e9a90cf81e` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/restore-agents-md-index` | orphan-merged | `006ae124d1b5502e828b795f7078b43fe7722c86` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/restore-norm-consistency-gate` | orphan-merged | `782d09988b501bcca28b26cb437532ce78f08e88` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/restructure-closeout-skills` | orphan-merged | `f818d210b81e929ba00ba9aa2a886ee2fe84693b` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/retire-gate-tier-residue` | orphan-merged | `37e5463ee7e61f86baca881496a74d69794694b9` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/rework-installs-registry` | orphan-merged | `bf01b40246286a64e67794282e88839d8e320085` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/scope-cli-deploy-to-main-worktree` | orphan-merged | `e89348f6c16d0f6f3c0acf3d8fca70a70c049322` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/skill` | orphan-merged | `3c89aa7caccf85e36f9d3e4d756d8ed803f26329` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/sweep-norm-topic-authority-residue` | orphan-merged | `03cb5a92b50f82544b6ff93d6bcc0c69db9a9381` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/switch-base-domain-to-host-ip-nip-io` | orphan-merged | `f99542fe1b3e33fd0737b2fe1af725d61323329a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/unify-test-evidence-contract` | orphan-merged | `71a1b2b51b1b82fbe25fc0a40670ad900687e830` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/upgrade-buildkit-and-realign-gc-policy` | orphan-merged | `c5c6851cd3a4bc5ec1771e2747f7542e48d363d9` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/upgrade-skill` | orphan-merged | `ae6e02bc422fdeefe02971cff0740fe01839379a` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/wire-plan-stance-assembly` | orphan-merged | `d84c1c689c972ad7c1b6fd673f1645b2a4fe26f9` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/wire-test-plan-gate` | orphan-merged | `59ab02529a33ef21b7a04bc166e3907234436507` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `feature/worktree-manager` | orphan-merged | `8ce56e16c695321f224cc9f323a6aea7727a5401` | 主回收未执行（目标机 bare ref；无工作树承载） |
| `update-vision-add-article` | orphan-merged | `8f542a3e0928c42e1db8b3a5755e283c5a7828b7` | 主回收未执行（目标机 bare ref；无工作树承载） |

## 会话回收

本轮按 `idle_days=2` 归档 15 条闲置 top-level 会话（仅归档，不删；`archivedSessionIds` 复核命中）；已归档会话 24 + 新增 15 共 39 条列入下方可删候选。

## 已归档会话（可删候选）

| 会话 | 标题 | 目录 | 大小 | 闲置天数 |
|---|---|---|---|---|
| `0af75557-21e5-4e56-ab79-1cd7a2297173` | 规范表层张力收口 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-0af75557-21e5-4e56-ab79-1cd7a2297173` | 2.6 MB | 3.0 |
| `147c3719-8e2b-4b76-94b0-8481a961af01` | Admit feature command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-147c3719-8e2b-4b76-94b0-8481a961af01` | 1.3 MB | 6.3 |
| `1f014737-fa9a-4a24-91a3-82c450efba74` | 记录内核与业务定制需求 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-1f014737-fa9a-4a24-91a3-82c450efba74` | 0.2 MB | 5.4 |
| `234c2d25-5361-4698-8f2e-5896f527b899` | Feature admit command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-234c2d25-5361-4698-8f2e-5896f527b899` | 0.7 MB | 6.0 |
| `26650b34-76cc-4341-b692-d0562ec3719d` | 声明面对齐 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-26650b34-76cc-4341-b692-d0562ec3719d` | 2.2 MB | 0.0 |
| `37316b31-e1c0-4e66-bf5b-37dc3f9430e5` | 排查workitem-dispatch技能问题 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-37316b31-e1c0-4e66-bf5b-37dc3f9430e5` | 2.6 MB | 7.5 |
| `3af38fb9-ef22-4f44-a0f6-c41f496caf76` | 会话域收尾 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3af38fb9-ef22-4f44-a0f6-c41f496caf76` | 2.4 MB | 0.1 |
| `3fe7b3a3-fd87-4e6a-9c1c-99b7f3834def` | 飞书 AGENTS 文档是否属于核心 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-3fe7b3a3-fd87-4e6a-9c1c-99b7f3834def` | 2.1 MB | 2.4 |
| `408f3865-9c45-4366-acac-1a32853ca1ff` | Feature Admit Slash Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-408f3865-9c45-4366-acac-1a32853ca1ff` | 1.3 MB | 6.5 |
| `41091d36-ff5b-452e-bbbb-468ca646b2da` | Tidy Environment Variables Command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-41091d36-ff5b-452e-bbbb-468ca646b2da` | 0.8 MB | 5.5 |
| `43195a7f-4456-494a-963a-936eb43c0002` | 探讨项目是否已经过时 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-43195a7f-4456-494a-963a-936eb43c0002` | 0.6 MB | 6.0 |
| `5ec61de3-438e-497a-a33d-42250e7a3bc4` | 机器24小时耗电量估算 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-5ec61de3-438e-497a-a33d-42250e7a3bc4` | 0.1 MB | 6.0 |
| `72a9953b-3236-4751-8374-bab539af90e1` | Feature admit command | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-72a9953b-3236-4751-8374-bab539af90e1` | 2.1 MB | 7.1 |
| `82b8dac3-12ea-461b-81a1-82b296843475` | andops会话回收与worktree清理 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-82b8dac3-12ea-461b-81a1-82b296843475` | 1.0 MB | 7.4 |
| `89cf1da4-6251-4985-ba5a-130e06a41779` | Feature Qualification | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-89cf1da4-6251-4985-ba5a-130e06a41779` | 0.0 MB | 7.0 |
| `a2eb9703-d046-4c0e-a274-6b88e8181bbf` | Worktree集成确认与优先级规划 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-a2eb9703-d046-4c0e-a274-6b88e8181bbf` | 0.4 MB | 5.4 |
| `b17e8428-7361-4efe-ae37-fcc8fa3b299c` | 会话未被回收的原因 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b17e8428-7361-4efe-ae37-fcc8fa3b299c` | 0.8 MB | 6.3 |
| `b3e80fe1-8fc4-4578-8029-fbeefbff559d` | 项目内核与定制需求登记 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-b3e80fe1-8fc4-4578-8029-fbeefbff559d` | 0.0 MB | 5.4 |
| `bc6b3e7e-7ce3-4447-a676-9c5224ccaa06` | 探索Agent与训推生态 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-bc6b3e7e-7ce3-4447-a676-9c5224ccaa06` | 0.1 MB | 6.2 |
| `c3206866-2355-4fa6-94c4-cdfc82f3b34d` | 切换到10.126.126.1环境 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-c3206866-2355-4fa6-94c4-cdfc82f3b34d` | 0.0 MB | 0.5 |
| `d4adb952-cf0c-4302-a83c-5f34b46ec285` | 查询该IP使用的网卡类型 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-d4adb952-cf0c-4302-a83c-5f34b46ec285` | 0.6 MB | 6.0 |
| `e4b35d86-b1ad-47ab-aac1-a7e8d2542929` | 高优先级需求与问题分组推进分析 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-e4b35d86-b1ad-47ab-aac1-a7e8d2542929` | 0.9 MB | 7.1 |
| `e87f0e4b-e651-4458-bf3a-cb7d6246d01b` | 探讨5环粒度与缺失skill问题 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-e87f0e4b-e651-4458-bf3a-cb7d6246d01b` | 1.4 MB | 7.5 |
| `f0da43df-3106-481b-a5c6-9e1b7e1516bf` | 准出 / 准入门禁与三件套 | `C:/Users/nixgn/.dsh/sessions/--D-code-andops--/session-f0da43df-3106-481b-a5c6-9e1b7e1516bf` | 3.3 MB | 1.5 |
| `session-4fe04082-bb69-46b6-bd92-4d3926986aba` | Feature Admit Command | `D:/code/andops` | — | 4.5 |
| `session-bc50ba12-6e8a-42b5-aef3-a7babc0c3da9` | agents.md索引方式是否过时 | `D:/code/andops` | — | 4.4 |
| `session-234b3cb2-858e-4530-b0ab-c8aa4166de93` | 规划中缺少度量类工作 | `D:/code/andops` | — | 4.3 |
| `session-d700a4be-3f80-4fac-9d68-83cc13aced76` | 排查测试报红原因与解决 | `D:/code/andops` | — | 4.2 |
| `session-1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63` | /openspec-explore 先给结论：**作 | `D:/code/andops` | — | 4.2 |
| `session-a09355b8-859a-463c-8ce4-0007b05a91c9` | OpenSpec 未落地需求排查 | `D:/code/andops` | — | 4.1 |
| `session-9dc9c853-9d12-44f7-974f-223b2abbff13` | 在worktree继续未完成任务 | `D:/code/andops` | — | 3.9 |
| `session-c9952e25-2695-46ce-b27f-9d9e03c511ca` | 记录三件套目录结构问题 | `D:/code/andops` | — | 3.3 |
| `session-c7f97875-ba27-4509-87f7-51c8ab573499` | Feature admit command | `D:/code/andops` | — | 3.3 |
| `session-237a3f1a-a5da-46b7-b581-c5ce01ca75eb` | 检查三会话任务是否重叠 | `D:/code/andops` | — | 3.3 |
| `session-7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c` | Feature admission session | `D:/code/andops` | — | 3.0 |
| `session-0d4006fc-0dae-4564-964e-91e9fb91a76e` | Session Feature Admit Command | `D:/code/andops` | — | 2.3 |
| `session-707efa9f-96aa-49b7-be3a-9bcc32b21593` | /openspec-explore 下面这个问题登 | `D:/code/andops` | — | 2.1 |
| `session-63ce8262-26dd-48e9-bde0-d889718c89c6` | 登记文章规范问题工单 | `D:/code/andops` | — | 2.1 |
| `session-3e27200b-d86d-473c-9e70-8ff03fe84286` | 证据 / 回收链 | `D:/code/andops` | — | 2.0 |
- 本轮新增归档 15 条（`archivedSessionIds` 复核命中）；上表 24 条为既有归档候选，新增 15 条同表追加。
## 目标机游离工作树（detached / 非工作树目录）

| 路径 | 形态 | HEAD | dirty | 判定 |
|---|---|---|---|---|
| `/root/.andops/worktrees/andops/master-t2-20261128-110500` | detached | `c821db679f1e` | - | 已合并载体 / 未注册目录；交 discard 乙档 |
| `/root/.andops/worktrees/andops/feature/feature` | 非注册目录 | `-` | - | 已合并载体 / 未注册目录；交 discard 乙档 |

## stash 残留

| 机器 | ref | 提交 | 改动文件面 | 可还原 |
|---|---|---|---|---|
| local | `stash@{0}` | `8c73f647ab73460a90557636b06df89cf006055b` | 1 文件（`.dsh/skills/_shared/tests/test_worktree_merge_check.py`） | 是（改动件在可达对象集内） |
| target | - | - | - | 未观测（`git-failed:stash-log`） |

## 生命周期对象清单

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ses-4fe04082-bb69-46b6-bd92-4d3926986aba | session | `4fe04082-bb69-46b6-bd92-4d3926986aba` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.5d | null | null | null |
| ses-bc50ba12-6e8a-42b5-aef3-a7babc0c3da9 | session | `bc50ba12-6e8a-42b5-aef3-a7babc0c3da9` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.4d | null | null | null |
| ses-234b3cb2-858e-4530-b0ab-c8aa4166de93 | session | `234b3cb2-858e-4530-b0ab-c8aa4166de93` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.3d | null | null | null |
| ses-d700a4be-3f80-4fac-9d68-83cc13aced76 | session | `d700a4be-3f80-4fac-9d68-83cc13aced76` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.2d | null | null | null |
| ses-1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63 | session | `1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.2d | null | null | null |
| ses-a09355b8-859a-463c-8ce4-0007b05a91c9 | session | `a09355b8-859a-463c-8ce4-0007b05a91c9` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=4.1d | null | null | null |
| ses-9dc9c853-9d12-44f7-974f-223b2abbff13 | session | `9dc9c853-9d12-44f7-974f-223b2abbff13` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=3.9d | null | null | null |
| ses-c9952e25-2695-46ce-b27f-9d9e03c511ca | session | `c9952e25-2695-46ce-b27f-9d9e03c511ca` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=3.3d | null | null | null |
| ses-c7f97875-ba27-4509-87f7-51c8ab573499 | session | `c7f97875-ba27-4509-87f7-51c8ab573499` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=3.3d | null | null | null |
| ses-237a3f1a-a5da-46b7-b581-c5ce01ca75eb | session | `237a3f1a-a5da-46b7-b581-c5ce01ca75eb` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=3.3d | null | null | null |
| ses-7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c | session | `7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=3.0d | null | null | null |
| ses-0d4006fc-0dae-4564-964e-91e9fb91a76e | session | `0d4006fc-0dae-4564-964e-91e9fb91a76e` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=2.3d | null | null | null |
| ses-707efa9f-96aa-49b7-be3a-9bcc32b21593 | session | `707efa9f-96aa-49b7-be3a-9bcc32b21593` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=2.1d | null | null | null |
| ses-63ce8262-26dd-48e9-bde0-d889718c89c6 | session | `63ce8262-26dd-48e9-bde0-d889718c89c6` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=2.1d | null | null | null |
| ses-3e27200b-d86d-473c-9e70-8ff03fe84286 | session | `3e27200b-d86d-473c-9e70-8ff03fe84286` | ephemeral | host | tidy | archived | archive-session | report | `file-mtime` idle=2.0d | null | null | null |

## 体积预算（测量 · 软监控）

| 分项 | 字节 | 件数 | 预算字节 | over | 30天净增(行) |
|---|---|---|---|---|---|
| runs | 19186097 | 2496 | 12582912 | true | 0 |

- `runs` 超线已登记观察项 F-182（不阻断）；其余分项在线内。
| raw_manifest | 16149 | 1 | 1048576 | false | 44 |
| events | 455944 | 1 | 2097152 | false | 434 |
| archive | 5902307 | 1672 | 8388608 | false | 32352 |

## 应用制品 / 缓存占用分析

registry 总占用 16G（含他项目 `myagent` / `mynewapi`）；本项目应用命名空间为空，`andops/runner-*` 为机器级测试基础设施（保留）。

## 动作结果（证据）

### 游离态固化（无条件）

| 目录 | 分支 | 提交 hash | 合并 master 同步 | 推送 |
|---|---|---|---|---|
| — | — | — | — | 无游离态对象 |

### 清理（代码终端态：已合并+干净+非 in-progress）

| 对象类型 | 标识 | 结果 |
|---|---|---|
| — | — | 无代码对象可清理；本 skill 不执行删除 |

### 环境回收（目标机分支派生对象）

| 对象 | 分支 | 目标机工作树 | ns | 镜像 tag |
|---|---|---|---|---|
| — | — | 残留清单见契约小节 | 残留 1（交 discard） | 见制品节 |

### 应用制品 / 缓存占用（建议清理 · 人工确认）

| 命名空间 / 仓库 | tag 数 | 占用 | 活跃分支引用 | 建议 |
|---|---|---|---|---|
| `andops/runner-python` / `runner-node` / `runner-go` | 各 1 | registry 总 16G（含他项目） | 0（机器级 runner） | 保留（测试基础设施，不是应用制品） |
| `andops` 应用命名空间 | 0 | - | 0 | 无需清理（零工作负载项目） |

### 回收（会话闲置, recycle：回收沙箱会话, 保留分支）

| 对象 | 沙箱 | 会话 | 分支(保留) |
|---|---|---|---|
| — | — | 纯会话回收见下节 | 无 feature 分支 |

### 纯会话回收（master/游离会话, 仅删会话）

| 类别 | 会话 | 闲置 | 结果 |
|---|---|---|---|
| master 会话 | `4fe04082-bb69-46b6-bd92-4d3926986aba` | 4.5d | 已归档（cleanup=unknown） |
| master 会话 | `bc50ba12-6e8a-42b5-aef3-a7babc0c3da9` | 4.4d | 已归档（cleanup=unknown） |
| master 会话 | `234b3cb2-858e-4530-b0ab-c8aa4166de93` | 4.3d | 已归档（cleanup=unknown） |
| master 会话 | `d700a4be-3f80-4fac-9d68-83cc13aced76` | 4.2d | 已归档（cleanup=unknown） |
| master 会话 | `1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63` | 4.2d | 已归档（cleanup=unknown） |
| master 会话 | `a09355b8-859a-463c-8ce4-0007b05a91c9` | 4.1d | 已归档（cleanup=unknown） |
| master 会话 | `9dc9c853-9d12-44f7-974f-223b2abbff13` | 3.9d | 已归档（cleanup=unknown） |
| master 会话 | `c9952e25-2695-46ce-b27f-9d9e03c511ca` | 3.3d | 已归档（cleanup=unknown） |
| master 会话 | `c7f97875-ba27-4509-87f7-51c8ab573499` | 3.3d | 已归档（cleanup=unknown） |
| master 会话 | `237a3f1a-a5da-46b7-b581-c5ce01ca75eb` | 3.3d | 已归档（cleanup=unknown） |
| master 会话 | `7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c` | 3.0d | 已归档（cleanup=unknown） |
| master 会话 | `0d4006fc-0dae-4564-964e-91e9fb91a76e` | 2.3d | 已归档（cleanup=unknown） |
| master 会话 | `707efa9f-96aa-49b7-be3a-9bcc32b21593` | 2.1d | 已归档（cleanup=unknown） |
| master 会话 | `63ce8262-26dd-48e9-bde0-d889718c89c6` | 2.1d | 已归档（cleanup=unknown） |
| master 会话 | `3e27200b-d86d-473c-9e70-8ff03fe84286` | 2.0d | 已归档（cleanup=unknown） |

### 会话明细（master 会话展开）

| 会话 | 状态 | 闲置 | 处置 |
|---|---|---|---|
| `4fe04082-bb69-46b6-bd92-4d3926986aba` 「Feature Admit Command」 | 闲置 | 4.5d | 已归档（cleanup=unknown） |
| `bc50ba12-6e8a-42b5-aef3-a7babc0c3da9` 「agents.md索引方式是否过时」 | 闲置 | 4.4d | 已归档（cleanup=unknown） |
| `234b3cb2-858e-4530-b0ab-c8aa4166de93` 「规划中缺少度量类工作」 | 闲置 | 4.3d | 已归档（cleanup=unknown） |
| `d700a4be-3f80-4fac-9d68-83cc13aced76` 「排查测试报红原因与解决」 | 闲置 | 4.2d | 已归档（cleanup=unknown） |
| `1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63` 「/openspec-explore 先给结论：**作」 | 闲置 | 4.2d | 已归档（cleanup=unknown） |
| `a09355b8-859a-463c-8ce4-0007b05a91c9` 「OpenSpec 未落地需求排查」 | 闲置 | 4.1d | 已归档（cleanup=unknown） |
| `9dc9c853-9d12-44f7-974f-223b2abbff13` 「在worktree继续未完成任务」 | 闲置 | 3.9d | 已归档（cleanup=unknown） |
| `c9952e25-2695-46ce-b27f-9d9e03c511ca` 「记录三件套目录结构问题」 | 闲置 | 3.3d | 已归档（cleanup=unknown） |
| `c7f97875-ba27-4509-87f7-51c8ab573499` 「Feature admit command」 | 闲置 | 3.3d | 已归档（cleanup=unknown） |
| `237a3f1a-a5da-46b7-b581-c5ce01ca75eb` 「检查三会话任务是否重叠」 | 闲置 | 3.3d | 已归档（cleanup=unknown） |
| `7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c` 「Feature admission session」 | 闲置 | 3.0d | 已归档（cleanup=unknown） |
| `0d4006fc-0dae-4564-964e-91e9fb91a76e` 「Session Feature Admit Command」 | 闲置 | 2.3d | 已归档（cleanup=unknown） |
| `707efa9f-96aa-49b7-be3a-9bcc32b21593` 「/openspec-explore 下面这个问题登」 | 闲置 | 2.1d | 已归档（cleanup=unknown） |
| `63ce8262-26dd-48e9-bde0-d889718c89c6` 「登记文章规范问题工单」 | 闲置 | 2.1d | 已归档（cleanup=unknown） |
| `3e27200b-d86d-473c-9e70-8ff03fe84286` 「证据 / 回收链」 | 闲置 | 2.0d | 已归档（cleanup=unknown） |

### 保留

| 对象 | 原因 |
|---|---|
| M（master worktree） | 执行入口 / 部署基准，固定 keep |
| 当前会话 | 会话 id 级保护 |
| 其余 44 条未过阈会话 / 子会话 | 活跃或随父继承 |

### 卡死

| 对象 | 原因 | 建议 |
|---|---|---|
| 101 目标机工作树 | SSH 不可达；deploy / closeout 目标树未回收 | 恢复 101 后交 and-feature-discard |
| 115 共享 master 工作树 | 本地改动导致 `--ff-only` 未推进 | 人工确认清点；T2 已用 origin/master 独立树 |

### 异常

| 停止点 | 原因 |
|---|---|
| 盘点（stashes） | target stash 面 `git-failed:stash-log` 未观测；本地 1 条可还原 |
| 体积预算 | `runs/` 19,186,097 字节 > 12,582,912 预算；需登记观察项（不阻断） |
| 集群观测（101） | 101 SSH 不可达，上一轮 deploy / closeout 目标机工作树未观测 |

### 声明落点之外的游离物（物主清理 · 验收）

| 对象 | 位置 | 规模 | owner | 动作 | 验收判据 | 上轮状态 |
|---|---|---|---|---|---|---|
| `~/.andops/tmp/andops` | 目标机一次性域 | 1.3M | 入口 | 入口用后即清 / 人确认 | 下轮该路径清空 | 首次 |
| `~/.andops/worktrees/andops` 历史树 | 目标机工作树域 | 433M | 丢弃场 | 交 discard 授权 | 下轮树数下降 | 首次 |

## 结果

治理完成：归档 15 条闲置会话；代码对象 0 删除；残留清单已入契约小节交 `and-feature-discard`；体积 `runs` 超线登记 F-182；报告已落盘并提交。

## 图例

- 短把手：M = `D:/code/andops`；W1.. = 迭代 worktree（本轮无）。
- 会话：`ses-<id>` ←→ title；本轮 15 条闲置 top-level 待归档。
