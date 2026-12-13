# C6 tag 收口候选复核报告（F-211 承接 · audit-tag-closeout-candidates）

> 身份锚：change = `audit-tag-closeout-candidates`（迭代 2026.12.13-open-ledger-sweep / worktree `.agents/worktrees/open-ledger-sweep`）；执行入口 = apply 代理（lead 派发）；工具 = `skills/aind-project-audit/scripts/tag_closeout.py`（改后）+ 只读 git
> 日期：2026-12-13；判据形态：design.md D1（2026-12-13 lead 裁决修正——免核 = 合并第二父 p2 ∈ HEAD 主干一阶父链，`git rev-list --first-parent HEAD` 集合成员判定；词面降级兜底）

## 一行结论

C6 免核判据拓扑化落地：候选 46 → 41（免核收敛差集恰为词面漏检的 5 条同步形态、新增 0 条，对拍锚精确命中）；41 条候选逐条复核 **34 条闭环**（迭代准入合并经台账 sha / change 名引用 + 构成归档在案）、**7 条入剩余人工核清单**；台账写动作零，处置建议交 lead 经 admit 归口。

## 判据修订记要（design D1 修正）

- 原定案形态「p2 可达区间基准 tag（`merge-base --is-ancestor`）」被首跑对拍锚证伪：区间内合并 M 恒可达右端基准、其父 p2 亦恒可达 → rc 恒 0 无区分力；实测三向破坏：①已发布区间 12 条候选全吞没（含 8 条真准入）；②42 条词面免核的真同步合并反翻候选；③末段漏检照旧。证据：`criterion-probe.json`（195 行逐条 p2 / rc / 主干链成员）。
- 2026-12-13 lead 裁决修正：主判据改 **p2 ∈ 主干一阶父链**（与区间基准解耦，design D2 末段裁量消解）；本报告即修正形态的首跑对拍与逐条复核。

## 对拍结果（对拍锚：design D2 修正锚）

- 改后脚本全量：区间合并 195 条，候选 41 条（区间分布 1.0.0..1.1.0：4 / 1.1.0..1.2.0：5 / 1.2.0..HEAD：32）；退出码恒 0（非门禁语义不变）。
- 免核收敛差集（原 46 → 改后候选移除 5 条，全部 basis=拓扑、p2 ∈ 主干链）：

| commit | 区间 | 主题 | 免核依据 |
|---|---|---|---|
| a9b2952b | 1.0.0..1.1.0 | merge(strata): 合入 master 305ec66（rebind admit  | 拓扑：p2=305ec660 ∈ 主干链（词面漏检同步形态） |
| bf06dbf9 | 1.0.0..1.1.0 | merge: master 融合（AGENTS-priority 三语义∪F-34裁决∪评分 | 拓扑：p2=58303c1c ∈ 主干链（词面漏检同步形态） |
| f1fd57f5 | 1.0.0..1.1.0 | merge master（机械合成 9 处冲突：动作分类学 × 受众三面） | 拓扑：p2=2dce50a9 ∈ 主干链（词面漏检同步形态） |
| 7405cca3 | 1.2.0..HEAD | Merge origin/master into feature/reclaim-and-f | 拓扑：p2=b18e6d33 ∈ 主干链（词面漏检同步形态） |
| e0faea5b | 1.2.0..HEAD | merge: 同步 master 至 1659f9c0（解 iteration-draft  | 拓扑：p2=1659f9c0 ∈ 主干链（词面漏检同步形态） |

- 新增候选（原词面免核翻回候选）：**0 条**。差集形态与 design D2 修正锚一致（恰为 5 条词面漏检同步形态：a9b2952b / bf06dbf9 / f1fd57f5 / 7405cca3 / e0faea5b），对拍锚命中。

## 46 条候选逐条结论态总览

| 结论态 | 条数 | 说明 |
|---|---|---|
| 免核移除（拓扑） | 5 | 词面漏检的同步形态，改后判据下免核 |
| 闭环 | 34 | 复核两判齐备（见逐条复核表） |
| 剩余人工核 | 7 | 见剩余人工核清单 |

## 41 条候选逐条复核表

复核判定序（design D3）：拓扑（改后脚本 basis=拓扑，p2 ∉ 主干链）→ 归档匹配 → 台账承接反查（`dev-notes/issues.md` / `dev-notes/backlog.md`）。机械面 `match_archive` 对 41 条全部未命中（分支名 = 迭代收敛名或无分支名形态）；归档列与承接列为本复核面按 **merge sha / change 名** 反查台账两册的判读（引用形态含 `（归档 …；merge <sha>）`、`<change>（merge <sha>…）`、`change=X；merge=<sha>；归档=…`、行内短 sha）。

| commit | 区间 | 主题 | 拓扑判定 | 归档匹配（复核面） | 承接反查 | 结论态 |
|---|---|---|---|---|---|---|
| 1490c3d9 | 1.0.0..1.1.0 | Merge branch 'feature/add-host-cle | 候选：p2=02dca6c6 ∉ 主干链 | — | — | **人工核** |
| 1a653ed2 | 1.0.0..1.1.0 | Merge branch 'feature/fix-residue- | 候选：p2=4d567e6c ∉ 主干链 | — | — | **人工核** |
| 3de5e46b | 1.0.0..1.1.0 | Merge branch 'feature/issue-ledger | 候选：p2=b5cacf43 ∉ 主干链 | — | — | **人工核** |
| c99aba2a | 1.0.0..1.1.0 | Merge branch 'feature/fix-recycle- | 候选：p2=ef9d785d ∉ 主干链 | 构成 1 条在档：close-reclaim-chain | 主题注记关联（见下） | **闭环** |
| 5fe81de6 | 1.1.0..1.2.0 | Merge branch 'feature/closeout-cha | 候选：p2=2a0ef57a ∉ 主干链 | 构成 3 条在档：closeout-evidence-prevention、closeout-reclaim-channel、refactor-closeout-standards | issues:51、issues:52、issues:53… | **闭环** |
| 874c6c0c | 1.1.0..1.2.0 | merge: fix-contract-test-ns-leak（契 | 候选：p2=8122c54f ∉ 主干链 | — | — | **人工核** |
| 8a83d0bc | 1.1.0..1.2.0 | merge: fix-ev-root-clobber-in-verb | 候选：p2=52061ead ∉ 主干链 | 构成 1 条在档：fix-ev-root-clobber-in-verb-test | issues:46 | **闭环** |
| 92455a00 | 1.1.0..1.2.0 | merge: fix-integration-evidence-in | 候选：p2=26b6912d ∉ 主干链 | 构成 1 条在档：fix-integration-evidence-integrity | 主题注记关联（见下） | **闭环** |
| a1f60565 | 1.1.0..1.2.0 | merge: 收敛远端旧历史（bcd1c8d 侧 scp 污染件以本 | 候选：p2=bcd1c8d1 ∉ 主干链 | — | — | **人工核** |
| 009dd2d0 | 1.2.0..HEAD | Merge branch 'feature/inflight-led | 候选：p2=d2798b71 ∉ 主干链 | 构成 3 条在档：carry-closeout-threshold-tasks、fix-inflight-carrier-closure、wire-ledger-push-after-append | issues:159、issues:160、issues:161 | **闭环** |
| 0186900d | 1.2.0..HEAD | Merge branch 'feature/evidence-rec | 候选：p2=d141fc13 ∉ 主干链 | 构成 8 条在档：anchor-discard-result、audit-workspace-strays、clarify-ignored-exemption-coverage… | issues:127、issues:128、issues:129… | **闭环** |
| 07dce31e | 1.2.0..HEAD | Merge branch 'feature/converge-inv | 候选：p2=51ebd442 ∉ 主干链 | 构成 10 条在档：converge-audit-value-board、derive-context-cost-ledger、derive-loop-ops-metrics… | issues:170、issues:171、issues:172… | **闭环** |
| 085180f7 | 1.2.0..HEAD | Merge branch 'feature/norm-gate-hy | 候选：p2=75abc067 ∉ 主干链 | 构成 4 条在档：add-eol-policy、align-fingerprint-scheme-replica-root、audit-migration-logic-in-norms… | issues:162、issues:163、issues:164… | **闭环** |
| 0a872c4e | 1.2.0..HEAD | Merge branch 'feature/converge-art | 候选：p2=3702714a ∉ 主干链 | 构成 3 条在档：add-article-code-ref-addressability、align-docs-audit-residue、unify-articles-product-shape | issues:158、backlog:49、backlog:50 | **闭环** |
| 0b675ddb | 1.2.0..HEAD | Merge branch 'feature/session-life | 候选：p2=2b80fe98 ∉ 主干链 | 构成 1 条在档：demarcate-host-native-boundary | backlog:41 | **闭环** |
| 2f1fdc71 | 1.2.0..HEAD | Merge branch 'feature/converge-ses | 候选：p2=098d09ce ∉ 主干链 | 构成 6 条在档：add-iteration-abandon-skill、add-session-reclaim-trigger、add-stash-lifecycle-object… | issues:166、issues:167、issues:168… | **闭环** |
| 536455bf | 1.2.0..HEAD | Merge branch 'feature/closeout-gat | 候选：p2=6be50d55 ∉ 主干链 | 构成 6 条在档：check-stance-declaration、define-session-handoff、fix-norms-root-arg… | issues:135、issues:136、issues:137… | **闭环** |
| 5c21d1f6 | 1.2.0..HEAD | Merge branch 'feature/naming-term- | 候选：p2=b587f8fc ∉ 主干链 | 构成 3 条在档：add-repo-pin-declaration-clause、decouple-article-thesis-wording、disambiguate-carrier-term | issues:205、issues:206、backlog:61… | **闭环** |
| 5ec76155 | 1.2.0..HEAD | Merge branch 'feature/skill-eviden | 候选：p2=4897d88a ∉ 主干链 | 构成 4 条在档：closeout-evidence-chain、ledger-write-chain、make-copy-sync-visible… | issues:82、issues:83、issues:84… | **闭环** |
| 5f158cbf | 1.2.0..HEAD | Merge branch 'feature/workitem-led | 候选：p2=6dbfd6af ∉ 主干链 | — | — | **人工核** |
| 61bbff10 | 1.2.0..HEAD | Merge branch 'feature/ledger-syste | 候选：p2=e4230f05 ∉ 主干链 | 构成 3 条在档：ledger-event-store、ledger-query-dispatch、repo-volume-budget | issues:76、issues:77、issues:78… | **闭环** |
| 768d7283 | 1.2.0..HEAD | Merge branch 'feature/skill-input- | 候选：p2=43ee655a ∉ 主干链 | 构成 6 条在档：align-skill-entry-anchors、fix-check-json-arg-position、harden-declaration-face-uniqueness… | issues:68、issues:71、issues:73… | **闭环** |
| 83e850a4 | 1.2.0..HEAD | Merge branch 'feature/article-qual | 候选：p2=0a08e590 ∉ 主干链 | 构成 3 条在档：add-article-human-voice-clause、add-cross-article-ref-clause、fix-engine-silent-pass | issues:69、issues:70、issues:72… | **闭环** |
| 8af72cba | 1.2.0..HEAD | Merge branch 'feature/align-declar | 候选：p2=9608eea8 ∉ 主干链 | 构成 3 条在档：align-docs-layout-declaration、normalize-utf8-bom-guard、purge-legacy-iteration-identity | issues:150、issues:151、issues:152… | **闭环** |
| 9d759de0 | 1.2.0..HEAD | Merge branch 'feature/session-doma | 候选：p2=167a056f ∉ 主干链 | 构成 4 条在档：declare-host-capability-slots、fix-iteration-draft-report-scope、fix-legacy-lifecycle-instances… | issues:154、issues:155、issues:156… | **闭环** |
| 9fde2098 | 1.2.0..HEAD | Merge branch 'feature/converge-led | 候选：p2=e302ecee ∉ 主干链 | 构成 1 条在档：deembed-ledger-doc-header-names | issues:176 | **闭环** |
| a05121a8 | 1.2.0..HEAD | Merge branch 'feature/admission-tr | 候选：p2=9046bf89 ∉ 主干链 | 构成 3 条在档：add-trigger-mechanical-signals、audit-norm-meta-injection、define-openspec-admission-criteria | issues:207、backlog:63、backlog:64 | **闭环** |
| a1c1e8af | 1.2.0..HEAD | Merge branch 'feature/recycle-chai | 候选：p2=b8609059 ∉ 主干链 | 构成 2 条在档：cleanup-static-job、fail-closed-recycle-execution-side | issues:65、issues:66 | **闭环** |
| ae384296 | 1.2.0..HEAD | Merge branch 'feature/workitem-obj | 候选：p2=5216c938 ∉ 主干链 | 构成 4 条在档：add-dispatch-parallel-criteria、add-task-workitem-type、add-workitem-roadmap-model… | issues:117、backlog:42、backlog:43… | **闭环** |
| bd1bc6f3 | 1.2.0..HEAD | Merge branch 'feature/norm-tier-an | 候选：p2=2d3d0080 ∉ 主干链 | 构成 6 条在档：align-defaults-hosts-readers、align-norm-tiers、align-target-write-domains-authority… | issues:118、issues:119、issues:120… | **闭环** |
| bef11ac6 | 1.2.0..HEAD | integrate: 20 change 迭代 clear-open | 候选：p2=76642c8f ∉ 主干链 | 构成 20 条在档：add-local-private-layout-default、align-norm-authority-surface、align-technical-upstream-anchors… | issues:208、issues:209、issues:210… | **闭环** |
| d7ab04f2 | 1.2.0..HEAD | Merge branch 'feature/closeout-gat | 候选：p2=f70156d4 ∉ 主干链 | 构成 3 条在档：add-closeout-entry-eligibility、skip-tests-for-non-program、wire-temp-hygiene-into-closeout-gate | issues:144、issues:149、issues:181… | **闭环** |
| dbb8890d | 1.2.0..HEAD | Merge branch 'feature/entry-contra | 候选：p2=5db263ec ∉ 主干链 | 构成 5 条在档：document-async-verbs-and-ns-derivation、fix-entry-contract-dup-assertions、guard-job-worktree-snapshot… | issues:107、issues:108、issues:109… | **闭环** |
| dcaacc73 | 1.2.0..HEAD | Merge branch 'feature/skill-contra | 候选：p2=f35433d4 ∉ 主干链 | 构成 1 条在档：dedupe-input-contract-judgments | issues:102、issues:103、issues:104… | **闭环** |
| e165e12f | 1.2.0..HEAD | Merge branch 'feature/checker-cons | 候选：p2=97891c83 ∉ 主干链 | 构成 4 条在档：align-governance-report-shape、define-audit-face-applicability、extend-machine-pin-scope… | issues:198、issues:199、issues:200… | **闭环** |
| e407c563 | 1.2.0..HEAD | Merge branch 'feature/deploy-entry | 候选：p2=aa0827f5 ∉ 主干链 | 构成 4 条在档：add-entry-prune-verb、align-entry-iteration-parse、prune-contract-ns… | issues:145、issues:146、issues:147… | **闭环** |
| ecf0a8fb | 1.2.0..HEAD | Merge branch 'feature/docs-restruc | 候选：p2=2aa18de7 ∉ 主干链 | — | — | **人工核** |
| f6f0e668 | 1.2.0..HEAD | Merge branch 'feature/reclaim-and- | 候选：p2=839057fc ∉ 主干链 | 构成 2 条在档：converge-unclean-target-worktree-reclaim、upgrade-session-delete-channel | issues:80、issues:81 | **闭环** |
| f7eadd5c | 1.2.0..HEAD | Merge branch 'feature/ledger-relia | 候选：p2=9ba76ba4 ∉ 主干链 | 构成 4 条在档：align-norm-surface-with-ledger-projection、converge-ledger-close-owner-wording、dedupe-ledger-participation-restatement… | issues:96、issues:97、issues:98… | **闭环** |
| fa2a2984 | 1.2.0..HEAD | Merge branch 'feature/reclaim-chai | 候选：p2=0dcd44c7 ∉ 主干链 | 构成 5 条在档：close-residue-ref-loop、enumerate-target-detached-worktrees、fix-dsh-scan-miss-reason… | issues:112、issues:113、issues:114… | **闭环** |
| ff1a2df8 | 1.2.0..HEAD | Merge branch 'feature/docs-norms-c | 候选：p2=fbdf1118 ∉ 主干链 | 构成 5 条在档：align-host-doc-placement、align-priority-pick-n-wording、align-product-tag-naming… | issues:192、issues:193、issues:194… | **闭环** |

闭环关联证据（台账行未引 sha、经合并主题注记关联的 2 条）：

- c99aba2a：合并主题注记 change=close-reclaim-chain，归档 2026-11-12-close-reclaim-chain 在场；issues:39-40 F-15/F-21 行关闭依据引该 change（行未引 sha，关联经主题注记）
- 92455a00：归档 2026-11-13-fix-integration-evidence-integrity 在场；issues:46 F-27 行按 change 名关闭（行引内部 sha ce82e525）

## 剩余人工核清单（7 条）

| # | commit | 区间 | 主题 | 缺口 | 建议动作 |
|---|---|---|---|---|---|
| 1 | 1490c3d9 | 1.0.0..1.1.0 | Merge branch 'feature/add-host-c | 归档疑缺（疑似改名） | 疑似对应 2026-11-02-add-host-clean-file-sweep（分支 add-host-clean-skill 早于该归档 1 日）；人工确证改名对应后闭环 |
| 2 | 1a653ed2 | 1.0.0..1.1.0 | Merge branch 'feature/fix-residu | 真缺归档 | fix-residue-and-merge-form 无归档目录、台账零引用；admit 复核补账或历史债注记 |
| 3 | 3de5e46b | 1.0.0..1.1.0 | Merge branch 'feature/issue-ledg | 归档疑缺（疑似改名 / 拆分） | 疑似对应 2026-11-12-issue-ledger（台账机制建立 change）；人工确证后闭环 |
| 4 | 874c6c0c | 1.1.0..1.2.0 | merge: fix-contract-test-ns-leak | 归档在场、缺台账承接行 | 2026-11-13-fix-contract-test-ns-leak 在档但台账零引用；建议 admit 归口复核补登记或豁免注记 |
| 5 | a1f60565 | 1.1.0..1.2.0 | merge: 收敛远端旧历史（bcd1c8d 侧 scp 污染件 | 无对应 change | 历史修复合并（收敛远端旧历史 bcd1c8d 侧 scp 污染件），p2 ∉ 主干链；建议豁免注记或补历史记录 |
| 6 | 5f158cbf | 1.2.0..HEAD | Merge branch 'feature/workitem-l | 真缺归档 | workitem-ledger-closure 无归档目录、台账零引用；同 1a653ed2 处置 |
| 7 | ecf0a8fb | 1.2.0..HEAD | Merge branch 'feature/docs-restr | 疑似三 change 构成、台账零引用 | p2 提交主题「环三部分 + docs 类型收敛 + 产品理念（A/B/C 三 change）」与 2026-11-22 三归档（adopt-ring-three-parts / converge-docs-taxonomy / add-product-philosophy）逐项对应；人工确证后闭环 |

## 建议 master 侧台账动作清单（交 lead，写动作归口 admit / 治理线单写者）

1. **确证后闭环**（3 条）：1490c3d9（疑似改名 add-host-clean-file-sweep）、3de5e46b（疑似 issue-ledger）、ecf0a8fb（疑似三 change 构成）——人工确证对应关系后在台账行补注 merge 关联即可闭环，无需新立 change。
2. **补台账承接行**（1 条）：874c6c0c（fix-contract-test-ns-leak）——归档在场仅缺台账行，建议 admit 归口按 `aind-workitem-close` 单件通道补登记或豁免注记。
3. **豁免注记 / 历史记录**（1 条）：a1f60565——无准入 change 的历史修复合并，建议台账豁免注记或 dev-notes 补历史记录。
4. **真缺归档复核**（2 条）：1a653ed2、5f158cbf——确属历史对账债，建议 admit 归档阶段承接反查后补账（archive 补建不可行时以台账行承载结论）。

## 五态循环对账表（C6 格 · 本轮）

| 态 | 本轮内容 |
|---|---|
| 新发现 | 0 条新 finding（本轮为 F-211 承载复核）；复核产出人工核清单 7 条（处置建议见上节，不直接登记） |
| 在途 | F-211（本 change 承载：C6 判据拓扑化 + 41 条复核完成；F-211 关闭注记随收口交 admit 台账复核） |
| 待复审 | 2026-12-11 后台账零 close 事件 → 无新增关闭行；上轮 24 行复审通过记录在案（`../2026.12.11-project-audit/README.md`） |
| 已沉淀 | C6 机械面 `tag_closeout.py` 判据已随 `norms/core/AGENTS-audit.md` v1.4 C6 行口径随行（免核 = 拓扑判定：合并第二父 ∈ 主干一阶父链）；下轮审计 C6 复跑首验锚 = 本报告对拍值（46 → 41） |
| 未检查面 | 无 blocked 格；C6 语义面即本报告逐条复核，已执行 |

## 审计纪律（design D5）

- **master 侧台账写不进本 change**：闭环 / 关闭 / 补登记属治理线单写者职责，随收口经 `aind-feature-admit` 归档阶段按承接反查归口；本 change 零台账写动作（`dev-notes/issues.md` / `backlog.md` 未触碰）。
- 本报告只出复核结论与建议动作清单；上表「建议动作」均待 lead 与 admit 归口裁决，不构成已执行动作。
- 复核不强行闭环：34 条闭环均带可指认证据指针（台账行 file:line + 构成归档目录）；7 条证据不足者如实入人工核清单。

## 证据件

- `baseline-c6-before.json`：改前脚本候选全表（46 条基线，F-211 证据面对拍底册）
- `criterion-probe.json`：字面判据预对拍 195 行逐条明细（D1 证伪依据）
- `after-c6.json`：改后脚本候选全表（41 条，JSON 含 p2 / parents / basis / closeout 注记）
- `review-worktable.json`：逐条复核工作表（台账引用行原文 / 构成归档目录 / 终裁）

**最后更新**：2026-12-13
**版本**：1.0.0
**相关文件**：`../../../norms/core/AGENTS-audit.md`（C6 口径唯一权威 v1.4）、`../../../openspec/changes/audit-tag-closeout-candidates/design.md`（D1 修正记因）、`../2026.12.13-project-audit/README.md`（上轮 C6 现场）
