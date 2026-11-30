# 集成收口报告 20261129-234032

- 时间：2026-11-30 09:16:00
- 应用：andops
- 执行入口：D:\code\andops（master worktree，checkout 在 `master`）
- 受众面：人读面 = 要点 + 各动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：`skills/and-feature-admit/references/integration-standards.md` 3.3
- entry_fingerprint：branch `master` / gitdir `D:/code/andops` / host `LAPTOP-54A5IK37` / session `1f5bba09-cda1`（宿主会话映射 `N/A（dsh 不支持 会话映射）`）

## 要点（先看这里）

- 本轮合并 3 个分支（converge-article-docs / inflight-ledger-closeout / norm-gate-hygiene，11 个 change）；未合并 0 个。
- 归档 11 个 change；T1 结构提交 `da6288f1` 与台账关闭提交（10 条 close + 1 条事件侧更正）已推送；master 与 `origin/master` 同步。
- T2 集成验证在目标机 `115` 独立 detached 树全层通过（unit 824 / systest 29 / e2e 1 / static rc=0，指纹 `59abea9`）。
- 需要你处理 / 异常：本地 3 棵树与分支、目标机 3 棵树与分支 ref 未收敛（会话归属不可判 / 基线对齐被目标机脏工作树阻断）；F-121 保持开放；10 条审计建议待登记。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/converge-article-docs | 2026.11.29-converge-article-docs | unify-articles-product-shape / align-series-ref-notation-closed-set / add-article-code-ref-addressability / align-docs-audit-residue | unit+needed / systest+needed / e2e+needed | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `0a872c4e`，形态 ok) | 成功 |
| feature/inflight-ledger-closeout | 2026.11.29-inflight-ledger-closeout | fix-inflight-carrier-closure / wire-ledger-push-after-append / carry-closeout-threshold-tasks | unit+needed / systest+needed / e2e+needed | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `009dd2d0`，形态 ok) | 成功 |
| feature/norm-gate-hygiene | 2026.11.29-norm-gate-hygiene | audit-migration-logic-in-norms / align-fingerprint-scheme-replica-root / normalize-skill-version-anchor / add-eol-policy | unit+needed / systest+needed / e2e+needed | R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, `085180f7`，形态 ok；4 文件 version 行冲突经人确认取 master 侧 `0.6.6` / `0.4.2`) | 成功 |

- 合并前 master = `410d3e70`；合并后 = `085180f7`；三棵树枝尖与 master 的 merge-base 均为 `410d3e70`（无分叉前置）。
- 门禁读面：引擎 `--dir` 显式指向各 feature worktree。**首跑曾用 `.dsh/skills/_shared` 副本引擎**，其 `parents[2]` 落在 `.dsh` 下、读不到仓库根 `norms/agents-defaults.yaml`，回落内置兜底清单后虚构出「证据口径不可比」假阻断；改用仓库源引擎（`skills/_shared/worktree_merge_check.py`）复判三棵树 `allowed=true`。F-173（本批 `align-fingerprint-scheme-replica-root`）落地后，`.dsh` 副本 `fingerprint_scheme()` 已于 2026-11-30 09:14 复核为同值 `aeba16f6acd1`，该宿主侧隐患已自愈。
- `machine_pinning`（advisory，非阻断）：converge 2 条 / inflight 5 条 / norm-gate 0 条；`dated=false` 全部，`exempted_changes=[]`。条目 ≠ 违规，不进「未合并（原因）」。
- `task_completeness`（只报数）：11 个 change 全部 `done == total`（10/10、8/8、7/7、8/8、16/16、11/11、13/13、16/16、10/10、9/9、10/10），无未完成任务。
- `pure_doc`：三棵树均 `declared=null`、`review=not_declared` → 未走纯文档豁免，按 needed 全层取证。
- `program_surface`：converge = `ambiguous`（仅行为载体 `norms/team/AGENTS-article.md`）；AI 复核判「行为变更」（该文件即 `and-article-validate` 的规则抽取源，改文即改校验行为）→ 照旧全跑。inflight / norm-gate = `program`。`t2_short_circuit` 三棵均 `none`（多分支轮，不可短路）。
- `eligibility`：三棵均 `eligible`（携带活跃 change；`ledger_conflict=[]`）；`stray_files` 均 `ok`。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.29-converge-article-docs | 全覆盖（R-1..R-9 → D2..D9 → unit/systest 判据）；R-10 为只读复校产物，按文档存在性承接 | 对齐 | R-10 非可测行为；test-plan §覆盖取舍 已显式划出「五项目复校与设计审计复跑是只读分析，不作 e2e 证据」，判据留在 requirements §判据摘要，不构成断链 |
| 2026.11.29-inflight-ledger-closeout | 全覆盖（R-1..R-11 显式挂到 unit / systest / e2e 三层，含运行级项的门槛清单） | 对齐 | test-plan §覆盖取舍 逐项声明分层映射；R-8..R-11 的运行级项以「目标机门槛 + 不判通过」承接，与 requirements R-11「只登记承接、不伪造执行」一致 |
| 2026.11.29-norm-gate-hygiene | 全覆盖（R-1/6/7 静态面、R-2/3/4/5 unit 面），三层 needed 判据齐备 | 对齐 | R-1 行尾策略以 `git check-attr` / `git ls-files --eol` 静态判据承接；静态面属声明面 `static_checks` 与层证据正交，非断链 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| unify-articles-product-shape | 过(三层 needed) | 已归档（`2026-11-29-unify-articles-product-shape`） | 跳过（项目不设 specs，`--skip-specs`，AGENTS.md §六.9） | 是（`da6288f1`） |
| align-series-ref-notation-closed-set | 过(三层 needed) | 已归档（`2026-11-29-align-series-ref-notation-closed-set`） | 同上 | 是（`da6288f1`） |
| add-article-code-ref-addressability | 过(三层 needed) | 已归档（`2026-11-29-add-article-code-ref-addressability`） | 同上 | 是（`da6288f1`） |
| align-docs-audit-residue | 过(三层 needed) | 已归档（`2026-11-29-align-docs-audit-residue`） | 同上 | 是（`da6288f1`） |
| fix-inflight-carrier-closure | 过(三层 needed) | 已归档（`2026-11-29-fix-inflight-carrier-closure`） | 同上 | 是（`da6288f1`） |
| wire-ledger-push-after-append | 过(三层 needed) | 已归档（`2026-11-29-wire-ledger-push-after-append`） | 同上 | 是（`da6288f1`） |
| carry-closeout-threshold-tasks | 过(三层 needed) | 已归档（`2026-11-29-carry-closeout-threshold-tasks`） | 同上 | 是（`da6288f1`） |
| audit-migration-logic-in-norms | 过(三层 needed) | 已归档（`2026-11-29-audit-migration-logic-in-norms`） | 同上 | 是（`da6288f1`） |
| align-fingerprint-scheme-replica-root | 过(三层 needed) | 已归档（`2026-11-29-align-fingerprint-scheme-replica-root`） | 同上 | 是（`da6288f1`） |
| normalize-skill-version-anchor | 过(三层 needed) | 已归档（`2026-11-29-normalize-skill-version-anchor`） | 同上 | 是（`da6288f1`） |
| add-eol-policy | 过(三层 needed) | 已归档（`2026-11-29-add-eol-policy`） | 同上 | 是（`da6288f1`） |

- 归档资格在合并**之后**复判：三棵树枝尖以 `worktree_merge_form.py` 历史形态判定均为 `already_merged`（`0a872c4e` / `009dd2d0` / `085180f7`）。`openspec archive` 11/11 rc=0（其中两条 proposal 触发「Why 段 > 1000 字符」告警，不阻断，按原生 validate 第二道防线放行）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: 文章文档收敛 / 台账在途闭环 / 规范门禁卫生三批 master 收口（11 个 change 归档）` | 成功（随台账提交一并推送） | T1 结构提交 `da6288f1`：47 条归档路径随此入库 |
| M | `docs(admit): 集成收口报告与 T2 证据 20261129-234032` | 成功 | 报告与 T2 证据随此入库；报告在 T1/T2 完成后一次成文（见「异常」第 1 条） |
| M | `docs(ledger): close F-41 … F-173`（10 条） | 成功（引擎自担推送） | 台账关闭归口；committer = ledger CLI |
| M | `fix(ledger): D 册 close 事件 payload 键对齐（结果 / 依据 / 日期）并重渲染投影` | 成功 | 4f7e2e16：事件侧更正（详见「异常」第 3 条） |

- 收口判定：提交仅限本次运行产物（`openspec/changes/**` 归档 + `dev-notes/governance/20261129-234032/**` + 台账事件/投影）；无超出面改动。
- 发布判据 = HEAD 领先 `origin/master`：每段提交后均领先 → 已推送；截至本报告起草，`rev-list --count origin/master..master = 0`（同步），本报告与证据提交后将再领先一次并推送。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `build` 零镜像清单幂等成功；`up --env test --branch master` 幂等建 ns `andops-master`；`check --json` = `{"overall":"pass"}` |
| unit | 已执行 | `andops` 824/824 pass（`shared-runner`）；`cli` 120/122 pass、2 skipped、0 failed |
| integration（系统内） | 已执行 | `systest/andops` 29/29 pass |
| e2e | 已执行 | 全动词演练（build → up → check → smoke → recycle ×2 → entry-contract）1/1 pass；另 `static/shell-syntax` rc=0 |

- 证据指纹：`59abea9852a646109916da0a9b4e40e2b4d624a5fe0e616b945bbaeb827419dc`、口径 `aeba16f6acd1`（主树 `e7d28300` 现算，与证据逐件一致）。
- 执行树：目标机 `~/.andops/worktrees/andops/master-t2-20261129-234032`（detached @ `origin/master`），`EV_ROOT` = 本轮档案袋 `dev-notes/governance/20261129-234032/evidence/`（`EV_LATEST=.`，单目录）。
- `down` 动词未由入口暴露 → 环境隔离记「竞争环境」：本层耗时不可作基线（AGENTS-deploy §八 / integration-standards §8.3）。
- e2e 拒绝 `--async`（整项目一份语义保持同步，入口非目标）→ 按同步执行，不走异步三件。
- **非程序改动短路**：`program_surface=ambiguous` 经 AI 复核为行为变更 → 不短路，三层全跑（判据 gate-rubric §三）。
- **散落未跟踪件复跑**：`stray_files.state=ok`（`check_stray_files`），收口提交前无违规。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| 无 | 未跳层（delivery 全层执行） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`（2026-11-30 09:15） |
| `check_norms.py` | rc=0 | `errors=0` / `warnings=11`（11 条 `norm-ref-direction` advisory 全在 core/flow 存量面）；参数传仓库根 |
| `check_core_snapshot.py` | rc=0 | `[core-snapshot] OK（权威对拍；快照 19 件）` |

- 收证回传验收（与 `verify-standards.md` 同强度）：闭集内 21 件全部回传 `evidence/runs/` 与 `evidence/<层>/`；两侧 `sha256` 逐件比对 **21/21 相等、无多件无缺件**；目标机隔离树在证据生成前 `git status --porcelain -uall` 为空。
- 证据落点：`dev-notes/governance/20261129-234032/evidence/`（`unit/andops`、`unit/cli`、`systest/andops`、`e2e/`、`checks/shell-syntax.json`，每份 `summary.json` + `report.md`）。

## 生命周期对象清单

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wt-converge | local-worktree | .agents/worktrees/converge-article-docs | ephemeral | repo | admit | 保留 | reclaim | delete | 树内仅 `__pycache__/` 忽略件（工具生成，目录级 `.gitignore` 覆盖、无受跟踪件） | blocked-session | 会话归属不可判（`dsh-failed:not-found`），删除前置不满足 | null |
| wt-inflight | local-worktree | .agents/worktrees/inflight-ledger-closeout | ephemeral | repo | admit | 保留 | reclaim | delete | 树内仅 `__pycache__/`、`.pytest_cache/` 忽略件（同款判定） | blocked-session | 同上 | null |
| wt-norm-gate | local-worktree | .agents/worktrees/norm-gate-hygiene | ephemeral | repo | admit | 保留 | reclaim | delete | 树内仅 `__pycache__/`、`.pytest_cache/` 忽略件（同款判定） | blocked-session | 同上 | null |
| br-converge | feature-branch | feature/converge-article-docs | ephemeral | repo | admit | 保留 | merge | delete | 已并入 `0a872c4e`（ancestor 成立） | blocked-session | 树未删，分支删不了 | null |
| br-inflight | feature-branch | feature/inflight-ledger-closeout | ephemeral | repo | admit | 保留 | merge | delete | 已并入 `009dd2d0` | blocked-session | 同上 | null |
| br-norm-gate | feature-branch | feature/norm-gate-hygiene | ephemeral | repo | admit | 保留 | merge | delete | 已并入 `085180f7` | blocked-session | 同上 | null |
| remote-converge | remote-branch | origin/feature/converge-article-docs | released | repo | admit | 已回收 | delete | -> | 尖端 SHA `3702714a03ea925c7ac88e133cd0de01b2243fb1`（远端删除不可回滚，SHA 为唯一还原线索） | null | null | plan |
| remote-inflight | remote-branch | origin/feature/inflight-ledger-closeout | released | repo | admit | 已回收 | delete | -> | 尖端 SHA `d2798b712ed0bc4541ba24d86a776a1aac7953da` | null | null | plan |
| remote-norm-gate | remote-branch | origin/feature/norm-gate-hygiene | released | repo | admit | 已回收 | delete | -> | 尖端 SHA `75abc067fe46d3bfe2e4a0db974d63577f7a11a7` | null | null | plan |
| mwt-converge | target-worktree | ~/.andops/worktrees/andops/feature/converge-article-docs | ephemeral | machine | admit | 未收敛 | reclaim | delete | 远端树无代码改动（T2 证据生成前 `git status --porcelain -uall` 为空） | blocked-baseline | 目标机 master worktree 存在 staged 删除脏态，`--ff-only` 对齐失败 → `baseline-stale:unrefreshed` | null |
| mwt-inflight | target-worktree | ~/.andops/worktrees/andops/feature/inflight-ledger-closeout | ephemeral | machine | admit | 未收敛 | reclaim | delete | 同上 | blocked-baseline | 同上 | null |
| mwt-norm-gate | target-worktree | ~/.andops/worktrees/andops/feature/norm-gate-hygiene | ephemeral | machine | admit | 未收敛 | reclaim | delete | 同上 | blocked-baseline | 同上 | null |
| mref-converge | target-branch-ref | andops.git feature/converge-article-docs | ephemeral | machine | admit | 未收敛 | reclaim | delete | 尖端 `70d673a88`（目标机 bare） | blocked-baseline | 基线未对齐，`branch -d` 会假拒 | null |
| mref-inflight | target-branch-ref | andops.git feature/inflight-ledger-closeout | ephemeral | machine | admit | 未收敛 | reclaim | delete | 尖端 `48b90208a` | blocked-baseline | 同上 | null |
| mref-norm-gate | target-branch-ref | andops.git feature/norm-gate-hygiene | ephemeral | machine | admit | 未收敛 | reclaim | delete | 尖端 `026d9fd2e` | blocked-baseline | 同上 | null |
| ns-converge | ns | andops-feature-converge-article-docs | ephemeral | machine | admit | 已回收 | recycle | -> | `已不存在=1`（幂等重入命中） | null | null | plan |
| ns-inflight | ns | andops-feature-inflight-ledger-closeout | ephemeral | machine | admit | 已回收 | recycle | -> | `已不存在=1` | null | null | plan |
| ns-norm-gate | ns | andops-feature-norm-gate-hygiene | ephemeral | machine | admit | 已回收 | recycle | -> | `已回收=1 删除失败=0`，复核消失 | null | null | plan |
| img-master | image-tag | 无（生产镜像清单为空） | released | machine | admit | 不适用 | -> | -> | 零工作负载项目，`build` 幂等成功且零镜像产出 | null | 无制品对象 | plan |
| t2-tree | target-worktree | ~/.andops/worktrees/andops/master-t2-20261129-234032 | ephemeral | machine | admit | 已回收 | reclaim | -> | 证据 21 件已入库（`2c9df82b`）→ 白名单清理 `dev-notes/governance/20261129-234032`（1 条目录级 dry-run 取证）→ `git worktree remove`（无 `--force`）→ 注册表与目录双消失 | null | null | plan |
| s-converge | host-session | 归属会话未指认 | ephemeral | host | admit | 保留 | archive-session | archive | 宿主会话映射 `N/A（dsh 不支持 会话映射）`；inventory `session_source=dsh-failed:not-found` | blocked-host | 通道不可用（清单引擎读不到会话面），归档无法执行 | null |
| s-inflight | host-session | 归属会话未指认 | ephemeral | host | admit | 保留 | archive-session | archive | 同上 | blocked-host | 同上 | null |
| s-norm-gate | host-session | 归属会话未指认 | ephemeral | host | admit | 保留 | archive-session | archive | 同上 | blocked-host | 同上 | null |
| ch×11 | active-change | 11 个 change 名 | released | repo | admit | 已归档 | archive | -> | `openspec/changes/archive/2026-11-29-<change>` | null | null | plan |

- 说明：`state` 取契约 §4.2 闭集；「未收敛」对象一律另栏写 `skip_reason` 且 `blocked` 非空，交 `and-feature-discard`（本地载体乙档 / 目标机载体丙档）。远端分支与 ns 的回收依据分别是「本次合并」与「标准入口 recycle 幂等重入」，均非人工逐对象授权。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| 无 | — | — | — | — |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.29-converge-article-docs | mixed | `and-norm-audit`（对象 1）+ `and-design-audit` | norm：**有发现**（1 阻断 + 2 建议）；design：有发现（0 阻断 + 7 建议） | 子代理只读直读，未写盘；结论见下表「审计发现」 |
| 2026.11.29-inflight-ledger-closeout | code | 无独立审计面 | 不适用（无 audit 面，口径 = gate-rubric §三 `code` 面） | — |
| 2026.11.29-norm-gate-hygiene | mixed | `and-norm-audit`（对象 2） | 有发现（0 阻断 + 1 建议） | 同上 |

**审计发现**（转载要点，全文由审计执行者给出）：

| # | 迭代 | 严重度 | 位置 | 问题 |
|---|------|--------|------|------|
| 1 | converge | **阻断** | `norms/team/AGENTS-article.md` §2.2:64 vs §3.9:233/245 | §2.2 规定系列篇号 = 两位数字 `NN`，§3.9「篇号式」却以 `A11` 为唯一写法且机械规则只认 `A\d+`；按 §2.2 命名的新系列（`01 §十`）无据且会被判成裸 `§` 误报——F-121 的三段互斥未真正收敛 |
| 2 | converge | 建议 | §2.2:67/70；`articles/README.md:1` | 索引允许大写 `README.md`，同节「文件名纪律」[禁止] 大写，新豁免声明正落此缝 |
| 3 | converge | 建议 | §3.9:238 | 「按 §2.1 URL 待补机制处理」指向的 §2.1 是文章结构公式，无该机制，锚点语义落空 |
| 4 | converge | 建议 | `docs/README.md:14` | 架构投影列漏「安全」且「集成与开放」被缩为「集成」 |
| 5 | converge | 建议 | `docs/architecture/data-model.md:3/14` | 规范引用缺相对路径；「无 DB」依据锚指向 `technology.md` §2（实际在 §5） |
| 6 | converge | 建议 | `docs/architecture/data-model.md:52` | 以「不变量」复述台账规则正文，未收敛为指针（§六.7） |
| 7 | converge | 建议 | 迭代 `README.md:8` vs `:13` | 正文「内容面取 docs」与页脚 `**内容面**：mixed` 自相矛盾（`docs` 不在闭集） |
| 8 | converge | 建议 | 迭代 `README.md:11` | 保留已删除的 `**分支**` 身份行（新迭代不再写） |
| 9 | converge | 建议 | `align-docs-audit-residue` proposal:15 / design:29 | 规划文本与产出事实不符（「两本投影」实为四本；「八类对象」实为五类） |
| 10 | converge | 建议 | 迭代三件套 / `qualify-report.md:55` | R-10 无 D 条目承接；test-plan 仅以 R-5/R-7 标识引用覆盖项；留痕称「R-1–R-10 全部映射」与表内不符 |
| 11 | norm-gate | 建议 | `check_skill_contracts.py:79` / `AGENTS-skill.md:64` / 根 `AGENTS.md` §六.2 | 新守卫要求 frontmatter `version` 严格 `x.y.z`，但规范正文仍写 `x.y`；格式权威缺位，F-112 已登记承接 |

**本次判定**：`content_face` 均「已跑且结论已记」（过程面通过）。第 1 条阻断级发现**未回退合并**——审计完成于合并之后（合并 23:29–23:36，审计回传 23:36），且缺陷为规范文本自洽性、可后续迭代修正；处置 = 保持 F-121 开放 + 下一轮 change 统一 §3.9 篇号形态。**时序偏差如实记入「异常」。**

## 异常

| 停止点 | 原因 |
|--------|------|
| 收口提交与发布（时序） | 报告骨架未按 T1 时序单独提交：首轮 T2 于 23:46 因台账红树失败、修复后 23:49–23:54 全绿，夜间 `e7d28300` 台账提交使指纹漂移，09:11–09:14 重置重跑后才成文。报告一次成文，T1 无前版判定可改写 |
| 门禁（首跑） | `.dsh` 副本引擎取根错误 → 虚构「证据口径不可比」阻断；改用仓库源引擎复判全绿。F-173 修复后副本 scheme 已同值（复核 `aeba16f6acd1`） |
| 合并 | `feature/norm-gate-hygiene` 合并在 4 文件 frontmatter `version` 行冲突（base `.0.6.5`/`.0.4.1`、ours `0.6.6`/`0.4.2`、theirs `0.6.5`/`0.4.1`）；经人确认取 master 侧，`git checkout --ours` 后 `085180f7` 形态 ok |
| 台账关闭 | D-40 / D-42 的 `close` 事件误用 F 册 payload 键（`关闭依据` / `关闭日`），D 册投影落空 → `check_demand_backlog` 红；按「只修事件侧」更正为 `结果` / `依据（change / 理由）` / `日期` 并重渲染，复核 rc=0 |
| 集成验证（首轮） | unit/andops 1 例失败 = `test_repo_backlog_passes`，根因即上条台账红树（自伤），非合并代码；修复后重跑 824/824 pass |
| 集成验证（证据目录） | 首两次 `test` 调用未显式 `EV_ROOT`，入口按调用时刻现造目录，证据分裂为 `20261129-234600` / `234703` 两处；改为单一 `EV_ROOT` 后归入本轮档案袋，旧目录已清 |
| 集成验证（指纹漂移） | T2 首轮证据指纹 `d0e62e3a`（树 `4f7e2e16`）；夜间台账提交 `e7d28300` 改变指纹（`dev-notes/ledger/events/*.jsonl` 不在排除面）→ 09:11 重置并全层重跑，证据指纹 `59abea9` 对齐现行 HEAD |
| 回收（本地） | 3 棵本地树 + 3 个本地分支未删：inventory `session_source=dsh-failed:not-found`、`attribution=degraded`，归属会话不可判，删除前置不满足 → `blocked-session`，交 `and-feature-discard` 乙档 |
| 回收（目标机） | 3 棵目标机树 + 3 个 bare 分支 ref 未删：目标机 master worktree 处于 staged 删除脏态（`.dsh/**`、`skills/**` 等数十条 `D`），`--ff-only` 对齐被拒（"local changes would be overwritten"）→ `baseline-stale:unrefreshed`，按 §五.1「该对象停、不连坐」，交 `and-feature-discard` 丙档 |
| 回收（会话） | 宿主会话归档通道不可用（清单引擎读不到会话面，`N/A（dsh 不支持 会话映射）`）→ `blocked-host`，回退宿主 UI 交人 |
| 内容面审计 | 1 条阻断级发现（§3.9 篇号形态）在合并后回传，未回退合并；见「内容面审计」节处置 |

## 实施发现与去向（台账）

| 发现 | 去向 |
|------|------|
| §3.9「篇号式」仍以 `A\d+` 为唯一机械形态，与 §2.2 的 `NN` 命名冲突（F-121 未真正收敛） | F-121 **保持开放**（不关闭）；下一轮开 change 统一 §3.9 示例 / 判据为 `NN`（或明确 `A11` 仅存量豁免） |
| 审计建议级 10 条（第 2–11 条） | 交 `and-workitem-register` 登记（下一轮首个动作）；本轮不伪造编号 |
| 本地 3 棵树 / 分支、目标机 3 棵树 / ref、3 个会话归属 | 交 `and-feature-discard`（乙 / 丙档）+ 宿主 UI 归档；理由见「异常」 |
| 目标机 master worktree 脏态（staged 删除数十条） | 交 `and-machine-observe` 或 `and-env-tidy` 复核现场成因（不在本 skill 范围） |
| D 册 `close` 事件键集与 F 册不一致（引擎按册读不同 payload 键，规范未区分） | 交 `and-workitem-register` 登记（建议：`ledger.py` 对 `close` 做键归一，或 ledger-standards §十 按册声明键集） |

## 图例

- M = `D:\code\andops`（master worktree）；完整路径只在此出现一次。
- 目标机 = 机器声明面 `.dsh/machines/active` = `115`（HOST `10.126.126.1`，`SSH_USER=root`）。
