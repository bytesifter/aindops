# 集成收口报告 20261213-141241

- 时间：2026-12-13 14:12:41
- 应用：andops
- 执行入口：M = D:\code\andops（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.3

## 要点（先看这里）

- 本轮合并 1 个分支（feature/open-ledger-sweep @ 31f7a092，承载 9 change：F-205/F-206/F-207+F-208/F-209/F-211/F-212/D-52/D-53）；未合并 0
- 归档 9 个 change（全部移入 `openspec/changes/archive/2026-12-13-*`）；台账关闭 9 行（F×7 + D×2，逐条 append 即推送）；生命周期对象全部收敛（远端分支 / 目标机工作树 / ns / 会话 / 本地工作树与分支）
- 需要你处理 / 异常：`.dsh/.aindops-manifest.json` 有 2026-12-11 宿主侧生成的历史滞留改动（退役旧名清理），非本轮产物、未纳入收口提交，交人裁决（异常表）；F-211 剩余 7 条人工核清单与 2 条登记候选（`align-footer-mechanical-semantics` / `extend-tree-view-inline-links`）留待人门处置（qualify 报告「实施发现 + 去向」）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/open-ledger-sweep | 2026.12.13-open-ledger-sweep | clarify-article-ref-notation, declare-project-tier-fallback, ledger-reversal-linkage, audit-tag-closeout-candidates, seed-tree-view-whitelist, pin-doc-footer-semantics, refresh-doc-footer-freshness, add-skill-lifecycle-doc-mapping, add-update-solidify-option | unit/systest/e2e 全 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]；G3 三层证据 pass + 7 项静态门 pass） | 已合并(--no-ff, 0aef5f7c，形态 ok) | 成功（2128f2f9..f2094591） |

- 门禁判据：`worktree_merge_check.py --dir <feature worktree> --branch feature/open-ledger-sweep --iteration 2026.12.13-open-ledger-sweep --profile delivery`（AGENTS-test.md §1.3 计划表态；AGENTS-docs.md §1.8 三件套；AGENTS-workbench.md §六 迭代↔change 绑定）。机械结论：`iteration_binding` ok（携带 9 = 声明 9，orphans=[] / undeclared=[]）、`eligibility.state=eligible`（台账写产物零承载冲突）、`stray_files` ok、`t2_short_circuit=none`（多 change 轮不短路）。
- 任务完整性报数（逐 change `--completeness-only`，只报数）：add-skill-lifecycle-doc-mapping 6/6、add-update-solidify-option 18/18、audit-tag-closeout-candidates 14/14、clarify-article-ref-notation 10/10、declare-project-tier-fallback 11/11、ledger-reversal-linkage 9/9、pin-doc-footer-semantics 9/9、refresh-doc-footer-freshness 41/41、seed-tree-view-whitelist 5/5——9/9 全 complete，无未勾项交人判面。
- `machine_pinning` advisory：5 条 / 0 dated / 0 豁免——全部来自 clarify-article-ref-notation 工件内规范小节行号引用（`:240` / `:244` / `:323`，qualify 已判误报形态：规范节锚非机器标识），advisory 非违规，未进「未合并（原因）」。
- 证据寻址：`evidence_source` 四层全部锚 2026.12.13-open-ledger-sweep（unit/aindops 1002、unit/cli 151、systest/aindops 30、e2e 1 case；代码指纹 131cb4bc 一致）。
- `triad_fingerprint.state=no-baseline`（准出报告未留痕完整指纹，无法承继）——引擎 note 级，非 reasons 成员；qualify 报告「三件套内容指纹」表已留三件 sha256，可按指认复核。
- 语义面（aind-feature-assess）：`recommended_disposition: allow`（qualify 步骤 10 后产出，绑定尖端 31f7a092；准入时刻复核尖端未漂移 = origin/feature 尖端同 SHA，`docs_triad` 机械复跑四项 ok）——门禁 `allowed` = 引擎机械通过 + 语义 allow + 安全红线核查（入口 = master worktree、合并形态判定器两跑 pending→already_merged、无语义冲突、远端删除留痕尖端 SHA）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.13-open-ledger-sweep | 全覆盖：R-1..R-9 → D1-D5（件2）+ B1-B10（批级十项人裁）→ unit + systest + e2e 三层 needed 通过标准逐 R 兑现 | 对齐 | 机械齐备（`docs_triad` 全 ok）+ assess 三件套链判定 pass（qualify-report.md:54）+ 准入时刻尖端同 SHA 复核，文档删除窗口不存在 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-skill-lifecycle-doc-mapping | 过(needed×3) | 已归档 → 2026-12-13-add-skill-lifecycle-doc-mapping | 不适用（本仓不设 specs，`openspec/` 仅工作台，AGENTS.md §六.9） | 是 |
| add-update-solidify-option | 过(needed×3) | 已归档 → 2026-12-13-add-update-solidify-option | 同上 | 是 |
| audit-tag-closeout-candidates | 过(needed×3) | 已归档 → 2026-12-13-audit-tag-closeout-candidates | 同上 | 是 |
| clarify-article-ref-notation | 过(needed×3) | 已归档 → 2026-12-13-clarify-article-ref-notation | 同上 | 是 |
| declare-project-tier-fallback | 过(needed×3) | 已归档 → 2026-12-13-declare-project-tier-fallback | 同上 | 是 |
| ledger-reversal-linkage | 过(needed×3) | 已归档 → 2026-12-13-ledger-reversal-linkage | 同上 | 是 |
| pin-doc-footer-semantics | 过(needed×3) | 已归档 → 2026-12-13-pin-doc-footer-semantics | 同上 | 是 |
| refresh-doc-footer-freshness | 过(needed×3) | 已归档 → 2026-12-13-refresh-doc-footer-freshness | 同上 | 是 |
| seed-tree-view-whitelist | 过(needed×3) | 已归档 → 2026-12-13-seed-tree-view-whitelist | 同上 | 是 |

- 归档资格合并后复判：关联分支已合并（0aef5f7c 两父核对）+ 9 change 任务全 complete → 逐个 `openspec archive --yes` rc=0（openspec 原生 validate 为第二道防线）。归档后活跃 change 区清零。

## 台账关闭归口（承接反查）

| 编号 | 册 | 承接 change | 关闭动作 | 结果 |
|------|----|------------|---------|------|
| F-205 | issues | refresh-doc-footer-freshness | `ledger.py append` close 事件 | appended + pushed |
| F-206 | issues | ledger-reversal-linkage | 同上 | appended + pushed |
| F-207 | issues | clarify-article-ref-notation | 同上 | appended + pushed |
| F-208 | issues | clarify-article-ref-notation | 同上 | appended + pushed |
| F-209 | issues | declare-project-tier-fallback | 同上 | appended + pushed |
| F-211 | issues | audit-tag-closeout-candidates | 同上（关闭依据内嵌 7 条人工核清单指针） | appended + pushed |
| F-212 | issues | seed-tree-view-whitelist | 同上 | appended + pushed |
| D-52 | backlog | add-update-solidify-option | 同上（结果=已交付） | appended + pushed |
| D-53 | backlog | add-skill-lifecycle-doc-mapping | 同上 | appended + pushed |

- 复核：`check_issue_ledger.py` rc=0、`check_demand_backlog.py` rc=0（关闭写入后复跑，AGENTS.md 台账义务）。F-210 派发当日已人裁关闭（close 事件 2026-12-13T06:25 在案），本步不重处理。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: open-ledger-sweep 批次 9 change master 收口` | 成功 | T1 结构提交：归档产物 46 路径随此提交入库（2128f2f9..f2094591） |
| M | `docs(admit): 集成收口报告骨架 20261213-141241` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交范围限本次运行产物（归档移动 + 报告 + 台账事件由 ledger CLI 独立提交 ×9）；[禁止] `git add -A` 已遵守——`.dsh/.aindops-manifest.json` 历史滞留改动未纳入（见异常）。
- 台账 close ×9 提交（committer = ledger CLI，`docs(ledger): close <编号>`）随各 append 即时推送，先于本表两行提交入库。
- T2 证据提交：`docs(admit): T2 集成验证证据 20261213-141241`——范围 = 本报告 T2 填空 + `evidence/` 21 件 + sweep 迭代 runs 外置（18 件删除 + `runs/manifest.jsonl`，sha256 外部库指针）；本文件随该提交入库并推送（hash 由 git log 提供）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | T2 隔离树 master-t2-20261213-141241 @ d0a82d7e（origin/master）；`build` 幂等成功零镜像（零工作负载项目）；`up --env test --branch master` 幂等建 ns aindops-master |
| unit | 已执行 | unit/aindops **1002/1002 pass**（31s，workers=4）；unit/cli 153 cases（151 passed / 2 skipped 带真实理由 / 0 failed）；指纹 `607ee6344854…` 一致（scheme aeba16f6acd1） |
| integration（系统内） | 已执行 | systest/aindops **30/30 pass**（23s，workers=1）；同指纹 |
| e2e | 已执行 | **1/1 case pass**（rc=0）：up → check → smoke → recycle×2 → entry-contract 全步通过；同指纹 |

- 环境隔离：入口未暴露 `down` 动词 → 记「竞争环境」，**该轮耗时不可作基线**（integration-standards.md §8.3）；`warm` 未暴露 → 预热不适用。unit 先于构建执行（§8.3 偏序）。
- 证据回传验收（§8.2）：`evidence/` 21 件 scp 回传，逐件 SHA256 相等 21/21、mismatch=0；runs 副本唯一（duplicates=0）；目标机隔离树 `git status --porcelain -uall` 回传后 = 0 行，副本已清，树随后移除。
- 收证后清理：三个 Job 均收证即清（一次性域用后即清 §五）；T2 隔离树已按安全地板 §三 判据移除（先 scoped `git clean` 清证据副本 → status 0 行 → `git worktree remove`，无 --force）。

### T2 豁免（独立人工确认）

> 无豁免行 = 未豁免、按 profile 全跑。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无） | — | — | — |

### T2 证据门禁

> T2 证据入库前复跑，未落行 = 未复跑、证据不得入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | OK（台账 close ×9 后复跑仍绿） |
| `check_norms.py .` | rc=0 | OK（参数 = 仓库根） |
| `check_core_snapshot.py` | rc=0 | OK（权威对拍；快照 19 件） |

- 复跑时刻：2026-12-13T14:31+08:00（T2 证据提交前，integration-standards.md §8.4）；任一非零即停——本轮三件全绿，红树未入库。

## 生命周期对象清单

> C 表（lifecycle-object-contract.md §四）；本轮全部对象实例行，T1 建行、T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| branch-remote-sweep | branch | origin/feature/open-ledger-sweep @ 31f7a092 | ephemeral | repo | admit | reclaimed | delete | - | `git push origin --delete` rc=0；尖端 31f7a092 为唯一还原线索（远端删除不可回滚） | null | null | null |
| wt-machine-sweep | worktree | 115:~/.aindops/worktrees/andops/feature/open-ledger-sweep @ 912b06b0(detached) | ephemeral | machine | admit | reclaimed | delete | - | status 净（porcelain 0 行）→ `git worktree remove` rc=0（无 --force） | null | null | null |
| ref-bare-sweep | branch | 115:~/.aindops/repos/andops.git refs/heads/feature/open-ledger-sweep | ephemeral | machine | admit | reclaimed | delete | - | bare 无该 ref（qualify 为 detached fetch 检出，未建分支）→ 无可删对象，`for-each-ref` 零命中 | null | 对象不存在 | gate |
| ns-sweep | ns | aindops-feature-open-ledger-sweep | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 `recycle --env test --branch feature/open-ledger-sweep` rc=0（已不存在=1，幂等重入命中） | null | null | null |
| session-sweep | session | session-b78033aa-f861-48d4-bf34-4e637f9ba7a9 | ephemeral | host | admit | archived | archive | - | `archive_session` 归档确认；检出清理 unknown（分支始终保留，只陈述状态不作工作树证据） | null | null | null |
| wt-local-sweep | worktree | D:\code\andops\.agents\worktrees\open-ledger-sweep | ephemeral | repo | admit | reclaimed | delete | - | 会话已归档前置满足 → `git worktree remove` rc=0（树净可 git 还原） | null | null | null |
| branch-local-sweep | branch | feature/open-ledger-sweep @ 31f7a092 | ephemeral | repo | admit | reclaimed | delete | - | `--unset-upstream` → `branch -d` rc=0（was 31f7a092，已被 0aef5f7c 合并） | null | null | null |
| wt-master-t2 | worktree | 115:~/.aindops/worktrees/andops/master-t2-20261213-141241 @ d0a82d7e(detached) | ephemeral | machine | admit | reclaimed | delete | - | 证据回传 21/21 后 scoped `git clean`（status 0 行）→ `git worktree remove` rc=0（无 --force） | null | null | null |

- 存量残留观察（非本轮对象，交 `aind-env-tidy` / `aind-feature-discard` 候选面）：目标机遗留 master-t2-20261210-133105（2026-12-10 轮 T2 树）与多棵已合并 feature 工作树（admission-trigger-signals / checker-consistency / clear-open-workitems / closeout-report-conformance / naming-term-convergence / docs-norms-conformance / 2026.12.11-add-project-audit-system），本轮不越权处置。

- 盘点降级留痕：引擎 `data_plane.attribution=degraded:not-found`（DSH 会话查询 not-found）——会话身份改由**本次输入**（用户点名 session-b78033aa）承载，归档动作经宿主直驱成功；`ghost_sessions_source=unobserved:project-not-found` 同因。删除前置 ① 的引擎 degraded 以直接宿主证据替代（会话归档确认 + 树净核对），逐对象证据已列本表。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | — |

## 内容面审计

> 按迭代页脚 `**内容面**：mixed` 路由（closeout-orchestration.md §三）；准入时刻复用 qualify 排除留痕并复核复议触发点仍在。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.13-open-ledger-sweep | code | 不适用 | pass（无 audit 面，按 norms/team/AGENTS-code.md 既有纪律） | — |
| 2026.12.13-open-ledger-sweep | norm / design | aind-project-audit（排除留痕，准入时刻复核成立） | 排除：本批即治理批，审计职能由前置承担——四组取证决策简报 + 逐 change 一致性核对（CRITICAL 0）+ 九守卫 + L2/N1/对拍锚实跑；复议触发点 = 下轮 aind-project-audit 常规复审覆盖本批规范改动面（ledger-reversal / tag-closeout 报告已登记复审点） | dev-notes/analysis/2026.12.13-tag-closeout-review/README.md |
| 2026.12.13-open-ledger-sweep | article | 不适用 | 不适用（本批无 articles/ 产物） | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| 收口提交（范围校验） | `.dsh/.aindops-manifest.json` 存在非本次产物的工作区改动（mtime 2026-12-11 22:04，宿主侧清理退役旧名 aind-design-audit / aind-implementation-audit / aind-norm-audit / aind-upstream-audit → aind-project-audit；HEAD 仍留旧名）：按 integration-standards §七 不擅自纳入、不回退（回退将复活退役名），留待人裁决——单独提交或登记台账候选。本轮收口提交范围校验通过（仅归档移动 + 报告入库），未阻断 |

## 图例

- 短把手：M = D:\code\andops（master worktree，完整路径只在图例出现一次）。
- 机器：115 = 目标测试机 10.126.126.1（deploy/envs/test.env，root）。
- 触发面加载清单（check_trigger_load.py）：expected 3 / declared 3 / missing 0——declared = norms/core/AGENTS-audit.md、norms/core/AGENTS-norm-authoring.md、norms/core/AGENTS-skill.md（消费指针：AGENTS-audit.md 门禁与 tree-view 白名单消费面、AGENTS-norm-authoring.md 元数据分派复用 qualify 结论、AGENTS-skill.md 投影条款复用 qualify 结论；触碰集 = 批次规范 / defaults / 契约 / 引擎 / 审计 skill 面 11 路径，与 qualify 同集）。
