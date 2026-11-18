# 受控废弃报告 20261116-214000

- 时间：2026-11-16 21:40:00
- 应用：andops（DSH 装配面；`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree，tip `4be8a182`）
- 候选来源（硬顺序）：主源 = `and-env-tidy` 治理报告 `dev-notes/governance/20261116-211500/report.md`（本轮同一会话刚产出，按目录名最新）；补充源 = 其中六个稳定小节 + `_shared/worktree_branch_changes.py` 分支台账
- 受众面：人读面 = 要点 / 归纳；交接面 = 授权与丢弃结果 / 保留·停；机器读面 = 无
- 操作档（profile）：apply
- 废弃标准版本：1.7（`skills/and-feature-discard/references/discard-standards.md`）
- 报告口径：**报告 = 菜单，非通行证**；下列候选仅指明「值得看」，删除须逐对象复验（§四）+ 人工授权

## 要点（先看这里）

- 候选总量：**乙档（已合并载体，无损，批量授权）** = 目标机 104 条已合并孤儿分支 ref + 1 棵可还原 detached 树；**甲档（逐对象授权）** = 本地 2 棵工作树 + 2 条本地分支 / 目标机 19 棵分支工作树 + 2 棵 T2 树 + 2 条未合并孤儿分支 / 8 个已归档会话 / 2 条 stash
- **不入候选（保留）**：本地 W3（`dsh-bf4c3105-6c56`）与 W4（`dsh-c51d59cd-9b35`）——其未跟踪件是**未入库的 change 定义**，未被 master 取代，删除即丢工作（归 `and-feature-qualify` 固化）
- 需要你处理：逐组授权（本报告「废弃候选」六组）；未授权对象一律保留

## 废弃候选（逐个归纳 + 丢失清单）

### 乙档 F · 目标机 104 条已合并孤儿分支 ref（无损）

- **主要内容**：目标机 bare 仓 `~/.andops/repos/andops.git` 中**无工作树承载**的分支 ref，全部 `merge-base --is-ancestor <tip> master` 成立（已并入 master），多数落后 master 87–1193 提交；逐条尖端 SHA 见下表。
- **删除会丢什么**：仅「分支 ref 索引」本身——提交已在 master，内容零丢失。无未跟踪文件、无远端 ref（远端 `origin` 侧对应分支不存在）。
- **是否已被 master 取代**：是（全部为 master 祖先）。
- **授权形态**：乙档 = 批量清单 + **一次**授权 + 全量尖端 SHA；删除前逐条复验 `merge-base --is-ancestor`，漂移即摘出该条、不中止整批。
- **删除方式**：ssh 直驱 `git -C ~/.andops/repos/andops.git branch -d <分支>`（[禁止] `-D`；[禁止] 触碰 `master` 与 `~/.andops/worktrees/andops/master`）。

| 分支名 | 尖端 SHA | 落后 master |
|---|---|---|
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

### 乙档 G · 目标机 1 棵可还原 detached 树（通道 2）

- **对象**：`/root/.andops/worktrees/andops/feature/converge-dev-notes-strata`（detached HEAD `a9b2952b`）
- **主要内容**：2026-11-08/09 迭代 `2026.11.08-converge-dev-notes-strata` 的目标机现场；HEAD 已是 master 祖先（已合并）。
- **删除会丢什么**：31 件未跟踪件经逐件核对 **31/31 `same-path-equal`（与 master 同路径 blob 逐字节相同）** → 零丢失（内容全部在 git）。忽略件仅缓存类。
- **是否已被 master 取代**：是。
- **授权形态**：乙档批量（同上一次授权）；执行按 `safety-redlines.md` §三 通道 2（逐件清单 `path | blob | proof` → 白名单 `git clean -fd --` → `git worktree remove`，[禁止] `-x` / `--force`）。

### 甲档 A1 · 本地 W1 工作树 + 本地分支 `feature/closeout-chain-hardening`

- **对象**：`D:/code/andops/.agents/worktrees/closeout-chain-hardening`（tip `2a0ef57a`，已合并；工作区 0 件未跟踪、9 项忽略）+ 本地分支 `feature/closeout-chain-hardening`
- **主要内容**：本轮 admit（`20261116-202204`）的 feature 现场；change 4 个已归档；远端分支已由 admit 删除。
- **删除会丢什么（丢失清单）**：gitignored `temp/` 下 **71 件**开发期补丁脚本与输出（`patch_*.py` / `fix_*.py` / `inv_new.json` / `norms_out.txt` / `reclaim_proof_list.json` 等，逐件清单见 admit 报告 `:255-275`）+ `.pytest_cache`（5 件）与 4 个 `__pycache__`（68 件）缓存。**这些未跟踪件无 `same-path-equal` / `blob-reachable` 证据 → 不可由 git 还原**。
- **是否已被 master 取代**：代码内容已被 master 取代（merge `5fe81de6`）；**但 `temp/` 为不可还原内容** → admit 已记 `blocked-human`，本 skill 通道 3 逐对象授权。
- **删除方式**：白名单清理不可行（无证据）→ 经授权后 `git worktree remove`（通道 3 authorized）→ `git branch --unset-upstream`（无 upstream 则跳过）→ `git branch -d`（已合并，`-d` 把关）。

### 甲档 A2 · 本地 W2 工作树 + 本地分支 `feature/machine-pinning-guard`

- **对象**：`D:/code/andops/.agents/worktrees/dsh-712307ae-1487`（tip `f0a24373`，已合并；18 件未跟踪）+ 本地分支 `feature/machine-pinning-guard`
- **主要内容**：`machine-pinning-guard` 迭代的旧现场（change 已归档并并入 master）；未跟踪件为**损坏路径目录**产生的证据副本，文件名形如 `D：codeandopsdev-notesgovernance20261114-092523 2/runs/…`（分隔符/冒号丢失后整段路径当单段目录名）。
- **删除会丢什么**：18 件未跟踪文件（损坏路径目录内的 `junit.xml` / `summary.json` / `.handle` 等证据副本）——同内容是否可从别处还原**未知**（路径已损坏，无从逐件比对）→ 按不可还原处理；原始证据的权威副本在 `dev-notes/governance/20261114-092523…`（项目侧是否完好需另核）。
- **是否已被 master 取代**：分支内容已并入 master；损坏目录为 `and-env-tidy` 判定的垃圾产物（F-71 已登记根因）。
- **删除方式**：通道 3（经授权 `git worktree remove`）→ 分支 `-d`。

### 甲档 B · 目标机 19 棵已合并分支工作树（含不可还原未跟踪件）

- **主要内容**：`~/.andops/worktrees/andops/feature/*` 等 19 棵，分支全部已合并 master；每棵 3–32 件未跟踪（抽样 `add-capability-unit-selection` 13/13 `ABSENT`、`fix-integration-evidence-integrity` 19 `SAME` / 4 `DIFF` / 6 `ABSENT`）+ 5–47 项忽略缓存。
- **删除会丢什么**：各棵未跟踪件（目标机侧运行期证据副本，其中 `ABSENT` 项在 master 无同路径 blob → **不可由 git 还原**）；逐条清单见下表（`未跟踪件数` / `忽略项数`）；逐对象丢失清单在执行时按 §三 展开为 `path | blob | proof`。
- **是否已被 master 取代**：分支内容已并入 master；未跟踪件为运行期残留。
- **删除方式**：通道 3（经授权 `git worktree remove`，[禁止] `--force`；拒绝即该对象停）。

| 对象 | 尖端 SHA | 未跟踪 / 忽略 |
|---|---|---|
| `/root/.andops/worktrees/andops/feature/add-capability-unit-selection` | 5259e655e4 | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/add-concept-docs-norm` | 983bad991b | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/add-g3-reverify-guidance` | 2702ed0f7d | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/add-prose-style-norm` | 1998bd02c7 | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/add-runner-go-image` | 9fcff4817c | 8 件未跟踪 / 20 项忽略 |
| `/root/.andops/worktrees/andops/feature/audit-qualify-admit-materials` | 0e9ccffd05 | 3 件未跟踪 / 5 项忽略 |
| `/root/.andops/worktrees/andops/feature/define-andops-2x` | 8c90e02413 | 15 件未跟踪 / 27 项忽略 |
| `/root/.andops/worktrees/andops/feature/define-audience-faces-converge-templates` | a07af17a3e | 19 件未跟踪 / 30 项忽略 |
| `/root/.andops/worktrees/andops/feature/enforce-branch-change-binding` | 279b7cf208 | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/fix-ev-root-clobber-in-verb-test` | 6965ddae7c | 6 件未跟踪 / 9 项忽略 |
| `/root/.andops/worktrees/andops/feature/fix-integration-evidence-integrity` | b510faf8f0 | 29 件未跟踪 / 43 项忽略 |
| `/root/.andops/worktrees/andops/feature/fix-residue-and-merge-form` | ab3b79e45f | 19 件未跟踪 / 30 项忽略 |
| `/root/.andops/worktrees/andops/feature/fix-test-contract-audit-findings` | dc254a9bb3 | 11 件未跟踪 / 22 项忽略 |
| `/root/.andops/worktrees/andops/feature/issue-ledger-redesign` | 97e6f5921b | 8 件未跟踪 / 19 项忽略 |
| `/root/.andops/worktrees/andops/feature/machine-pinning-guard` | 44918771e5 | 31 件未跟踪 / 47 项忽略 |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-101-temp` | d51a36cf74 | 32 件未跟踪 / 43 项忽略 |
| `/root/.andops/worktrees/andops/feature/restore-executor-quota-and-dash-idle-semantics` | 9d5b60729d | 13 件未跟踪 / 23 项忽略 |
| `/root/.andops/worktrees/andops/feature/retire-fallback-evidence-face` | 6e8043c6db | 24 件未跟踪 / 35 项忽略 |
| `/root/.andops/worktrees/andops/issue-ledger-redesign` | 2cea432577 | 13 件未跟踪 / 23 项忽略 |

### 甲档 B' · 目标机 2 棵历史 T2 隔离树

- **对象**：`master-t2-20261115-001218`（`0f1d60b4`）、`master-t2-20261115-103758`（`6305e193`）
- **主要内容**：历史 admit 轮的 T2 隔离工作树（detached，@ 旧 master），各 22 件未跟踪 + 33 项忽略。
- **删除会丢什么**：22 件未跟踪件（T2 期证据副本，含不可还原件）；历史 T2 证据的权威副本在项目 `dev-notes/governance/<对应时间戳>/evidence/`。
- **是否已被 master 取代**：是（旧 master 树，已被后续轮次取代）。
- **删除方式**：通道 3（经授权 `git worktree remove`）。

### 甲档 C · 目标机 2 条未合并孤儿分支 ref

| 对象（分支名） | 尖端 SHA | 落后 master | 归纳 |
|---|---|---|---|
| `feature/add-host-liveness-probe` | orphan-unmerged | 529077cf2b4f3dc4e2b527ab6dcc510546186ec5 | 落后 master 657 提交；内容经人核对已被 master 取代或未落地 → 甲档逐对象授权 |
| `feature/align-machine-dashboard-catalog` | orphan-unmerged | 2905bdae908573297753c8006df1fdf37c24928b | 落后 master 504 提交；内容经人核对已被 master 取代或未落地 → 甲档逐对象授权 |

- **删除会丢什么**：未入 master 的提交（`add-host-liveness-probe` 与 `align-machine-dashboard-catalog` 各自最后的 qualify 轮提交）；内容是否已被 master 取代需人判（报告仅列事实）。
- **删除方式**：甲档逐对象授权后 `git branch -D`（[禁止] 无授权使用 `-D`）。

### 甲档 D · 已归档会话（8 个，目录仍占盘）

| 会话 | 标题 | 目录大小 | 闲置 |
|---|---|---|---|
| `0166fc5e-9d80-41cb-a1be-a81559f4d4a5` | And Env Tidy Command（本轮 admit 已归档） | 3,272.2 KB | 0.06 天 |
| `2ccbf186-9796-4c36-a6e4-1aa0c1ccdfff` | F-19 与 F-05 修复会话 | 29.6 KB | 0.03 天 |
| `3fbda75a-7ad1-4b65-8e64-5d69b44d15f0` | 【数据恢复占位会话】 | 32.5 KB | 0.02 天 |
| `4dc33f2a-12f7-41d3-bf48-7026a32ec701` | 【数据恢复占位会话】 | 29.2 KB | 0.02 天 |
| `667c8d9b-355c-4b8e-9e38-6ec43a53a6e5` | 【数据恢复占位会话】 | 38.7 KB | 0.09 天 |
| `aff36d82-2484-49ee-8308-fde3149e0f9f` | 会话归档与删除功能开发 | 1,219.2 KB | 0.05 天 |
| `be63b007-f1e7-4f9c-9fa4-f71493c7d59d` | 路线图第七行高优问题 | 28.4 KB | 0.02 天 |
| `dcc15905-2459-4ce9-af55-2993bbb5038d` | 【数据恢复占位会话】 | 30.1 KB | 0.02 天 |

- **删除会丢什么**：会话对话记录的宿主可读性（归档态可恢复；删除不可逆）。只清宿主记录，不动工作树与分支。
- **删除方式**：甲档逐对象授权 → `delete_session(dry_run:true)` 预览 → `delete_session(dry_run:false)` 执行；[禁止] 直接删 `~/.dsh/sessions` 文件。

### 甲档 E · stash 残留（2 条）

| ref | 提交 | 改动面 | 可还原 | 丢失清单 |
|---|---|---|---|---|
| `stash@{0}` | 394dd9cc | 1 文件（`.opencode/commands/and-openspec-upstream-audit.md` 微调） | 是（0 件不可达） | 内容已可还原（`restorable=true`） |
| `stash@{1}` | f04c0719 | 14 文件（`upgrade-buildkit` 旧快照 + `machine-standards` / `baseline.env` / `configure-*` 等） | **否（14/14 不可达）** | 丢弃即丢内容：14 件改动仅存于该 stash（2026-10-24「收口前滞留工作区保全」），需逐件人判 |

- **删除方式**：甲档逐对象授权 → `git stash drop <ref>`；不可还原项 [必须] 展示丢失清单（上表）。

## 保留（不入候选）

| 对象 | 原因 |
|---|---|
| 本地 W3 `dsh-bf4c3105-6c56` + 分支 `dsh-bf4c3105-6c56` | 4 件未跟踪 = change `fix-contract-test-ns-leak` 全套（proposal/design/tasks/.openspec.yaml）**未入库**，未被 master 取代 → 归 `and-feature-qualify` 固化，[禁止] 作废弃候选 |
| 本地 W4 `dsh-c51d59cd-9b35` + 分支 `feature/closeout-refactor` | 13 件未跟踪 = 1 份分析报告 + 5 个 change 目录**未入库** → 同上 |
| M（master worktree）与目标机 master 工作树 | 执行入口 / 部署基准，自保护 |
| 目标机 ns / 镜像 tag | `## 派生残留（无主）` 为空集（`kubectl` 无 `andops*` ns）→ 丙档无候选 |

## 授权与丢弃结果

> 待人工逐组授权后补落（总览先落盘，结果后落）。

<!--RESULTS-->
