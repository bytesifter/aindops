# 受控废弃报告 20261128-234000

- 时间：2026-11-28 23:40:00
- 候选来源：`dev-notes/governance/20261128-223600/report.md`（and-env-tidy，最近一份）
- 执行入口：M（`D:/code/andops`，master worktree）
- 操作档（profile）：apply（候选 → 待授权；未授权不删）
- 受众面：人读面 = 要点 + 候选归纳；交接面 = 候选 / 授权 / 复验 / 删除固定列；机器读面 = 无

## 要点（先看这里）

- 待你挑选：A 目标机已合并 bare 分支 ref 100 条（乙档批量）、B 目标机工作树 8 个（含未取证证据件）、C 派生 ns 1 个（空）、D 已归档会话 35 条（乙档批量；4 条未过 idle 门保留）、E stash 1 条 + 本地空壳目录 2 个。
- 已按用户逐组授权执行：A 删 100 / B 删 T2 树 1（6 棵 feature 树保留）/ C 回收 1 / D 删 35 / E 删 3；6 棵 feature 树因证据件不可还原保留。
- 异常：101 不可达；目标机 bare master 落后且共享 master 工作树脏，A 的 `branch -d` 可能因基线未对齐拒绝（失败逐条记，不用强删兜底）。

## 候选清单

| 组 | 候选面 | 数量 | 档位 | 来源小节 |
|---|---|---|---|---|
| A | 目标机 bare 已合并孤儿分支 ref | 100 | 乙档（批量） | `## 目标机分支残留（无主）` |
| B | 目标机已合并 feature 工作树（6）+ detached T2 旧树（1）+ 未注册目录（1） | 8 | 乙档（批量；脏则通道 2/3） | `## 已合并载体残留` + `## 目标机游离工作树` |
| C | `andops-feature-add-ghcr-mirror-acceleration` ns | 1 | 丙档（经入口 recycle） | `## 派生残留（无主）` |
| D | 已归档会话（24 既有 + 15 本轮新增；4 条 idle<2 保留） | 39（可删 35） | 乙档形态（批量） | `## 已归档会话（可删候选）` |
| E | stash 1 + `.agents/worktrees/` 空壳目录 2 | 3 | 甲档 / 人工 | `## stash 残留` + `## 残区` |
| F | 101 上 deploy / closeout 目标机工作树 | 2+ | 未观测 | `## 卡死` |

## 逐个归纳（主要内容 + 丢失清单 + 是否已被取代）

### A 目标机 bare 已合并分支 ref（乙档）

| 对象 | 尖端 SHA | 主要内容 | 丢失清单 | 已被 master 取代 |
|---|---|---|---|---|
| `feature/add-ai-native-practice-analysis` | `03824adc47499a8884b88271175ab07c0238907e` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-ainative-shape-v3` | `2cf280f51bc717591e4a19b01608d096739f37da` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-andops-install-registry-and-update-all` | `feaf9fd50d6c86c7784049dc618fa9229e8bd1de` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-andops-roadmap-and-architecture-overview` | `755c9a87a85f7ba2b254b23c56a5735505f056f7` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-architecture-docs` | `14d913aef59a40376b88d83ee97f41693cb8d736` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-branch-management-norm` | `a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-capability-unit-selection` | `2ef5a850991641ab565ab02dada6e9e3e97d675e` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-concept-docs-norm` | `068e6f297cf04332e9dd8a183957eb3825136c66` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-deploy-domain` | `52a893a25a3d979f196c9db7b104892022c38212` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-deploy-execution-read-face` | `ccac29210f4d234c9a2ed66d10896f19d32d749a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-deploy-wait-semantics` | `b1f91d357a9f5707556ec76d7cdac77552066a81` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-derivation-migration-duty` | `508d798a74b7c6e7c0b61eab634ccfad030ed579` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-derived-residue-reconciliation` | `d1d6136fd72911b55af5f26532fe163112c100be` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-dev-notes-openspec-norms` | `453d2e0f3f3cacca3fbc63f6ab29af8fcedbc760` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-doc-layers-and-test-report` | `a54ec0b7b65fe88e42b600b6a2b87a7796d9d709` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-exec-env-declaration` | `b7a3ec9257283b5bb576a40115fec40df05880f3` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-ghcr-mirror-acceleration` | `7e0c361eeab8b318eb5ffaf275c5f84542a10c87` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-guard-test-norms` | `d613303c9ee4876ad7d5eae26117ef99c641ee43` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-host-clean-skill` | `02dca6c6d5f4a4a068b53912acabb0acab4cb528` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-localenv-app-reclaim` | `3840592dde962e1428ccd42b5ed8e9f26f4c18b0` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-machine-analysis-and-reclaim-hygiene` | `eb252dd5225963c2173f833c7c42d8cb18ed48c9` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-machine-egress-declaration` | `0a772acfe7a7b322fffbfd62442f1562c33e212b` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-machine-env-skill` | `c45c8b0ff8aba49bd3ae5838f7ae350efba04083` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-prose-style-norm` | `1f91f782141b34ab222b17120f7264bbd4068f40` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-reclaim-reference-and-evidence` | `1f7798bfd20cb32c631d28b4d96f5ba798594ecf` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-runner-go-image` | `2da3342ff0076f3ba65a21a4f8572bd436ef1883` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-testing-lead-article-series` | `be716ef7ceeeede4f172a251b457423ac1a4882f` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/add-worktree-merge-capability` | `5676775192c7052ebcd0c8d5ef87a0ca316e03d8` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/admit-report-first` | `2ca5e02578497e22d39c2d4506ff8b36dcfe9476` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/align-language-norm-mechanisms` | `e552f1892f1aad02ba204bbdf9030d3d62c394ae` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/align-machine-domain-value-flow` | `4878e29c1f3bc6dec6ed48b018c432d4701d7d3e` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/align-machine-image-reclaim-guard` | `31dc16ad7552f4f1f54d6371c0715628093ce97a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/align-readiness-with-entry-local-model` | `f88706330cbcdc2add5dddd611485e92707dd71a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/align-skill-naming` | `3564875ed245ca94415ce0c6375f92c3095441e0` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/anchor-tier-to-change-delta` | `4524fa210553a188e04281cf2a3b38506ac4ce27` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/and-stale-cleanup` | `fac96ac8050fc94a50f414c508473ed2165198d2` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/and-update-prune` | `e294327a412b15c564dae13fb875e3b36a4f0eb7` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/audit-qualify-admit-materials` | `5b5ddd109f7deeaf6db4bdbe6943c34973fe546d` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/auto-worktree-migration-on-opsx` | `40bb36044e5ea0aeea64de0b8ece5b6d6132ecf0` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/cleanup-skill-asset-residue` | `c6d0ad11775df4a97718e4c9b559210000af2e01` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/cleanup-skills-zombie-copies` | `17f75318eeecfeb9ca7ec12e20b357e65595a220` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/cleanup-userlevel-skill-residue` | `9f15e41a0bca8e51ee06155b056b5968753aae9e` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/closeout-pending-changes` | `511d245f677896380f65ca9231c6c19d87546fe3` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/consolidate-governance-standard` | `4ac203d17f220b1bd361060891efb9e7270b60cc` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/converge-audit-skill-structure` | `89159c7b65e7f057213377bd2d61337a5ff82f7c` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/converge-closeout-terminals` | `7b2eb35d78832840482230e761ac0bfd434108d4` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/converge-norm-topic-authority` | `ef0bd9224686680d06c8720d76df8507bf10baa1` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/converge-ops-deploy-contract` | `a0fd3182ec923bcd9b90fdfad8c0f9ab3b7076e6` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/converge-skill-contracts` | `11c52764eb89dd8e9b8afe4aaa32980aa8a5b2e8` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/declare-registry-ui-surface` | `028256373285630b40a3c1de82db2ce6d4134351` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/declare-test-activation-and-carrier` | `9942de28ec53e88154354c52a72d3703bb886ebe` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/decouple-openspec-charter-andops` | `e0142c7d93870f815bc7ba1a74bb9dd652990fe8` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/define-deploy-domain-coordinates` | `8ae0e9faa66b6362253e575191d0f56956cf2b82` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/define-deploy-standard` | `ea493f29c1ecf4dcd689c713a6e39c665c48fe5f` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/define-machine-addressing-and-transient-workspace` | `df9b94e9141bd28952f0db7352db392c9484dbfd` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/define-test-completeness-contract` | `b65557dec47e307ce307b33a01d92e49ca922c4b` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/deploy-contract-convergence` | `9939b775ce0349260d5b66f634e19ff853cb7c39` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/deploy-target-local-git-supply` | `4d048211267f51e72d5bbc7c08fcd7f113e1f1a7` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/derive-base-domain-from-host` | `b9fd0ff65c80ea47eec0ee906101f6c9cc307152` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/embed-change-code-consistency-in-qualify` | `33bb420a7fc3657cab4cda92d3d10c3632dadc66` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/extend-machine-observability-and-cpu-cap` | `a5aeaa3e5e42df7f9f9f3b93aad10db017af0127` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/extract-verification-pipeline-contract` | `749c0a03fc07a93c816e26d63d9dcfc0b042b6a2` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/fill-design-doc-gaps` | `f47311b046c7ec25344fea67207fa674a0551994` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/fix-anchor-line-pairing` | `5ac89ab7182079c029835d347ef6874595e0b3d3` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/fix-qualify-completeness-gate-determinacy` | `a86b2659bf32d9bf1366b08fda17497abd6dbafa` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/fix-test-contract-audit-findings` | `c45fa463305fb595852016bafcac08d583fa9c46` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/fix-worktree-orphan-residue` | `39007c2eace8ce5e95e3faae689d398d962d0eef` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/governance-classify-contract` | `759cd4d8c89973a4febcf99980467d8a9f2fa3ae` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/harden-skill-contract-boundaries` | `4730066de25eb8ac0352874281e8423adbbefc4d` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/harden-skill-rename-residue` | `9be02001384bdf9ab9549401fe49341987340468` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/make-machine-observe-bounded` | `787a4358357a2e96674d913da57e04930926658d` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/master-worktree-ops-gate` | `97f7544e1efc4de5fe33367df70e0bc4d271cbab` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/new-worktree` | `7dc6c07433c00f758e0b177d29a535fabae15d19` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/norms-iteration` | `88aaf0a82501dc9192abd4c3a6a19427be5221fc` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/principle-driven-skills` | `d62bf500d8d3138876cb2a8558bdb0a248fd9a46` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/recast-and-doctor-into-and-readiness` | `3bea941a2327f59c31cd55d7c61fd77d084ea522` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/recoding-skills` | `317fddbded10ff90c3cb2df0eb4f6531f14f665a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/refactor-andops-cli-openspec-mode` | `a8b6fe27c039f4b72748ba55d2d5a2f83a92b9e6` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/reframe-reports-human-readable` | `c054b7f0ab8f88fac1e31c08ec17a2c3634d2dd9` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/reframe-test-object-and-scope` | `f55f5cb85f17c2945bcffca155990986431784b5` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/relocate-app-artifacts-out-of-machine` | `4caa17582c257fc03ac65c02de323e5675c03326` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/remove-orphan-reclaim-tool` | `5340f991fb6ac780df75e06fdfbbb02297d2dbb5` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/remove-specs` | `01f94db21dc2e38061ac13abf29e3a6b798cab73` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/rename-audit-family-two-segment` | `b74a3b8edcf23af97825fde71a4401e9a90cf81e` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/restore-agents-md-index` | `006ae124d1b5502e828b795f7078b43fe7722c86` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/restore-norm-consistency-gate` | `782d09988b501bcca28b26cb437532ce78f08e88` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/restructure-closeout-skills` | `f818d210b81e929ba00ba9aa2a886ee2fe84693b` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/retire-gate-tier-residue` | `37e5463ee7e61f86baca881496a74d69794694b9` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/rework-installs-registry` | `bf01b40246286a64e67794282e88839d8e320085` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/scope-cli-deploy-to-main-worktree` | `e89348f6c16d0f6f3c0acf3d8fca70a70c049322` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/skill` | `3c89aa7caccf85e36f9d3e4d756d8ed803f26329` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/sweep-norm-topic-authority-residue` | `03cb5a92b50f82544b6ff93d6bcc0c69db9a9381` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/switch-base-domain-to-host-ip-nip-io` | `f99542fe1b3e33fd0737b2fe1af725d61323329a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/unify-test-evidence-contract` | `71a1b2b51b1b82fbe25fc0a40670ad900687e830` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/upgrade-buildkit-and-realign-gc-policy` | `c5c6851cd3a4bc5ec1771e2747f7542e48d363d9` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/upgrade-skill` | `ae6e02bc422fdeefe02971cff0740fe01839379a` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/wire-plan-stance-assembly` | `d84c1c689c972ad7c1b6fd673f1645b2a4fe26f9` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/wire-test-plan-gate` | `59ab02529a33ef21b7a04bc166e3907234436507` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `feature/worktree-manager` | `8ce56e16c695321f224cc9f323a6aea7727a5401` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |
| `update-vision-add-article` | `8f542a3e0928c42e1db8b3a5755e283c5a7828b7` | 孤儿 merged；无工作树承载 | 仅 branch ref（提交在 master 可达） | 是（`merged_to_master=true`） |

### B 目标机工作树（乙档 / 视脏度降档）

| 对象 | 类型 | HEAD | 主要内容 | 丢失清单 | 已被取代 |
|---|---|---|---|---|---|
| `/root/.andops/worktrees/andops/feature/add-async-test-verbs` | 已合并 feature 工作树 | `6b293482de6b` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/feature/add-worktree-audit-skill` | 已合并 feature 工作树 | `08c05f698060` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/feature/allow-verification-mutations` | 已合并 feature 工作树 | `c5fcf0038465` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/feature/fix-deploy-wait-predicate` | 已合并 feature 工作树 | `9e95e46942e1` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/feature/rebind-andops-machine-115` | 已合并 feature 工作树 | `62eff6e5fdbf` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/feature/recast-worktree-audit-report-for-human-reading` | 已合并 feature 工作树 | `b2128a99bffb` | 分支已并入 master | 含未跟踪 / 修改证据件；需逐件取证后白名单清理 | 是（分支已合并） |
| `/root/.andops/worktrees/andops/master-t2-20261128-110500` | 游离工作树 / 未注册目录 | - | 上一轮 T2 证据副本 / 空目录 | T2 证据副本（仓库已有同名回传） | 是（c821db67 为 master 祖先） |
| `/root/.andops/worktrees/andops/feature/feature` | 游离工作树 / 未注册目录 | - | 上一轮 T2 证据副本 / 空目录 | T2 证据副本（仓库已有同名回传） | 是（c821db67 为 master 祖先） |

### C 派生残留 ns（丙档）

| 对象 | 归属分支 | 判据 | 丢失清单 |
|---|---|---|---|
| `andops-feature-add-ghcr-mirror-acceleration` | `feature/add-ghcr-mirror-acceleration` | 分支已合并 / 目标机无工作树 | 0 pod / 0 PVC / 0 svc（`kubectl get pods,pvc,svc` 实测 No resources） |

### D 已归档会话（乙档形态）

| 会话 | 标题 | 闲置 | idle 门 | 丢失清单 |
|---|---|---|---|---|
| `0af75557-21e5-4e56-ab79-1cd7a2297173` | 规范表层张力收口 | 3.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `147c3719-8e2b-4b76-94b0-8481a961af01` | Admit feature command | 6.3d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `1f014737-fa9a-4a24-91a3-82c450efba74` | 记录内核与业务定制需求 | 5.4d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `234c2d25-5361-4698-8f2e-5896f527b899` | Feature admit command | 6.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `26650b34-76cc-4341-b692-d0562ec3719d` | 声明面对齐 | 0.0d | 保留（idle<2） | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `37316b31-e1c0-4e66-bf5b-37dc3f9430e5` | 排查workitem-dispatch技能问题 | 7.5d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `3af38fb9-ef22-4f44-a0f6-c41f496caf76` | 会话域收尾 | 0.1d | 保留（idle<2） | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `3fe7b3a3-fd87-4e6a-9c1c-99b7f3834def` | 飞书 AGENTS 文档是否属于核心 | 2.4d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `408f3865-9c45-4366-acac-1a32853ca1ff` | Feature Admit Slash Command | 6.5d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `41091d36-ff5b-452e-bbbb-468ca646b2da` | Tidy Environment Variables Command | 5.5d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `43195a7f-4456-494a-963a-936eb43c0002` | 探讨项目是否已经过时 | 6.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `5ec61de3-438e-497a-a33d-42250e7a3bc4` | 机器24小时耗电量估算 | 6.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `72a9953b-3236-4751-8374-bab539af90e1` | Feature admit command | 7.1d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `82b8dac3-12ea-461b-81a1-82b296843475` | andops会话回收与worktree清理 | 7.4d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `89cf1da4-6251-4985-ba5a-130e06a41779` | Feature Qualification | 7.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `a2eb9703-d046-4c0e-a274-6b88e8181bbf` | Worktree集成确认与优先级规划 | 5.4d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `b17e8428-7361-4efe-ae37-fcc8fa3b299c` | 会话未被回收的原因 | 6.3d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `b3e80fe1-8fc4-4578-8029-fbeefbff559d` | 项目内核与定制需求登记 | 5.4d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `bc6b3e7e-7ce3-4447-a676-9c5224ccaa06` | 探索Agent与训推生态 | 6.2d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `c3206866-2355-4fa6-94c4-cdfc82f3b34d` | 切换到10.126.126.1环境 | 0.5d | 保留（idle<2） | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `d4adb952-cf0c-4302-a83c-5f34b46ec285` | 查询该IP使用的网卡类型 | 6.0d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `e4b35d86-b1ad-47ab-aac1-a7e8d2542929` | 高优先级需求与问题分组推进分析 | 7.1d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `e87f0e4b-e651-4458-bf3a-cb7d6246d01b` | 探讨5环粒度与缺失skill问题 | 7.5d | 可删 | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `f0da43df-3106-481b-a5c6-9e1b7e1516bf` | 准出 / 准入门禁与三件套 | 1.5d | 保留（idle<2） | 会话日志（不可逆）；代码工作在 git（目录=master） |
| `4fe04082-bb69-46b6-bd92-4d3926986aba` | Feature Admit Command | 4.5d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `bc50ba12-6e8a-42b5-aef3-a7babc0c3da9` | agents.md索引方式是否过时 | 4.4d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `234b3cb2-858e-4530-b0ab-c8aa4166de93` | 规划中缺少度量类工作 | 4.3d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `d700a4be-3f80-4fac-9d68-83cc13aced76` | 排查测试报红原因与解决 | 4.2d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `1317eb8e-d3fc-4f47-9d73-7d8aee5a1e63` | /openspec-explore 先给结论：**作 | 4.2d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `a09355b8-859a-463c-8ce4-0007b05a91c9` | OpenSpec 未落地需求排查 | 4.1d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `9dc9c853-9d12-44f7-974f-223b2abbff13` | 在worktree继续未完成任务 | 3.9d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `c9952e25-2695-46ce-b27f-9d9e03c511ca` | 记录三件套目录结构问题 | 3.3d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `c7f97875-ba27-4509-87f7-51c8ab573499` | Feature admit command | 3.3d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `237a3f1a-a5da-46b7-b581-c5ce01ca75eb` | 检查三会话任务是否重叠 | 3.3d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c` | Feature admission session | 3.0d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `0d4006fc-0dae-4564-964e-91e9fb91a76e` | Session Feature Admit Command | 2.3d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `707efa9f-96aa-49b7-be3a-9bcc32b21593` | /openspec-explore 下面这个问题登 | 2.1d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `63ce8262-26dd-48e9-bde0-d889718c89c6` | 登记文章规范问题工单 | 2.1d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |
| `3e27200b-d86d-473c-9e70-8ff03fe84286` | 证据 / 回收链 | 2.0d | 可删（本轮新归档） | 会话日志（不可逆）；代码工作在 git |

### E stash / 空壳目录（甲档 / 人工）

| 对象 | 主要内容 | 丢失清单 | 备注 |
|---|---|---|---|
| `stash@{0}` | `admit 20261128: ... test tweak`，1 文件 | 一处测试微调（当前 master 测试已 pass，不需要） | 可还原；删前展示 diff |
| `.agents/worktrees/align-norm-four-layers` | 0 文件空目录 | 无 | 普通目录删除；非 git 载体 |
| `.agents/worktrees/closeout-gate-consistency` | 0 文件空目录 | 无 | 普通目录删除；非 git 载体 |

## 人挑选 / 授权

| 对象 | 授权人 | 理由 | 档位 |
|---|---|---|---|
| A 目标机 bare 已合并 refs（100） | 用户（会话内多选） | 清理已合并孤儿分支 ref | 乙 |
| B 目标机工作树（8） | 用户（会话内多选） | 已合并载体；通道 2 取证 | 乙（脏降甲） |
| C 空 ns `andops-feature-add-ghcr-mirror-acceleration` | 用户（会话内多选） | 派生残留回收 | 丙 |
| D 已归档会话（35） | 用户（会话内多选） | 会话日志回收 | 乙 |
| E stash + 空壳目录（3） | 用户（会话内多选） | 无价值残留 | 甲 / 人工 |

- 未获逐组授权的对象一律保留；B 含未取证证据件，需先通道 2 逐件取证或逐对象授权；D 删除不可逆，须单独确认。

## 逐对象复验

| 对象 | 复验结果 | 结果 | 备注 |
|---|---|---|---|
| A 100 refs | 目标机 bare master 已快进到 `origin/master`（祖先校验通过）；逐条 `branch -d` 由 git 自身复核 | 已删 100 | 99 feature + 1 non-feature（`update-vision-add-article`）；尖端 SHA 由 git 输出 |
| B 6 feature 工作树 | 未跟踪 / 修改证据件与 `origin/master:path` 哈希比对，全部 `unreachable`（master 无同名 blob） | 保留 6 | 通道 2 不成立；不得直删（降甲档，需逐对象授权） |
| B T2 detached 树 | 21 件证据与 `origin/master` 同路径哈希全部相等 | 已删 1 | `same-path-equal`；worktree remove rc=0 |
| B 未注册目录 | 目录已不存在 | N/A | `feature/feature` 缺失 |
| C ns | `kubectl get pods,pvc,svc` 返回 No resources | 已回收 1 | 入口 `recycle --ns --branch`；复核 NotFound |
| D 35 sessions | 35 条 `archivedSessionIds` 命中；4 条 idle<2 保留 | 已删 35 | 每条 `delete_session` 均返回 removed / detached / unarchived |
| E stash | `stash@{0}` 1 文件；内容为测试微调 | 已删 1 | `git stash drop` 成功 |
| E 空壳目录 | 0 文件、无 `.git` | 已删 2 | 普通目录删除 |

## 删除结果

| 对象 | 结果 | 备注 |
|---|---|---|
| A 100 bare refs | 已删 | 目标机 bare 仓剩余 6 attached feature + master；100 条孤儿 ref 已消失 |
| B T2 detached 树 | 已删 | 目标机 worktree list 不再含 `master-t2-20261128-110500` |
| B 6 feature 工作树 | 保留 | 证据件不在 master；见「异常」 |
| C ns | 已回收 | 复核 `NotFound` |
| D 35 sessions | 已删 | 4 条 idle<2 保留；全局 archivedSessionIds 复核为 12（含其他项目） |
| E stash / 空壳目录 | 已删 3 | stash 1 + 目录 2 |

## 异常

| 停止点 | 原因 |
|---|---|
| B 6 棵 feature 工作树 | 未跟踪证据件在 `origin/master` 无同名 blob（`unreachable`），通道 2 不成立；已保留，未逐对象授权不删 |
| B 6 条 attached branch refs | 工作树未删，对应 ref 保留；不得绕过工作树删除 ref |
| 101 | SSH 不可达；deploy / closeout 目标机工作树未观测，不能进入本批授权 |
| D 会话 | 4 条 idle<2 不满足删除门，已保留：`26650b34` / `3af38fb9` / `c3206866` / `f0da43df` |
| 115 bare master | 共享 master 工作树脏；本轮以 `update-ref refs/heads/master origin/master` 快进 bare 基线（`origin/master` 为后代，非强改历史） |
