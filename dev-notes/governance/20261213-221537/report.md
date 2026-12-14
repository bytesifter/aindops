# 集成收口报告 20261213-221537

- 时间：2026-12-13 22:15:37
- 应用：andops
- 执行入口：M = D:\code\andops（master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.3

## 要点（先看这里）

- 本轮合并 1 个分支（feature/add-audit-conformance-dimension @ 379f00f1，承载 2 change：审计三维度重构 + §六.11 内容边界修宪）；未合并 0
- 归档 2 个 change（移入 `openspec/changes/archive/2026-12-13-*`）；台账承接反查零命中（本步跳过）；收口提交 / 发布：T1 ×2 + T2 证据提交，均已推送（最终 master = 本报告 T2 提交）
- 集成验证：T2 隔离树 @ c756ff63 全层绿（unit 1008 + 153、systest 30、e2e 1/1），指纹 `b470371d` 全层一致；证据 18 件逐件哈希相等回传
- 需要你处理 / 异常：`.dsh/.aindops-manifest.json` 历史滞留改动（宿主侧退役旧名清理，非本轮产物）未纳入收口提交；qualify 报告 2 条待登记候选已带去向（交 master 侧 `aind-workitem-register`）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-audit-conformance-dimension | 2026.12.13-add-audit-conformance-dimension | add-audit-conformance-dimension, add-meta-rule-content-boundary | unit/systest needed；e2e not_needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons=[]） | 已合并(--no-ff, 09ff73cf，形态 ok) | 成功（62aba359..14dbca75） |

- 门禁判据：`worktree_merge_check.py --dir .agents/worktrees/add-audit-conformance-dimension --branch feature/add-audit-conformance-dimension --change add-audit-conformance-dimension`（读面按 integration-standards.md §三 显式指向待判 feature worktree；AGENTS-test.md §1.3 计划表态；AGENTS-docs.md §1.8 三件套；AGENTS-workbench.md §六 迭代↔change 绑定）。机械结论：`iteration_binding` ok（携带 2 = 声明 2，orphans=[] / undeclared=[]）；`eligibility.state=eligible`（台账写产物零承载冲突）；`stray_files.state=ok`；`program_surface.state=program`（判据 `norms/agents-defaults.yaml` gate.paths，含 norms / skills / 守卫测试面）。
- G3 逐层：`per_layer.unit=pass`（unit/aindops 1008、unit/cli 153）、`per_layer.systest=pass`（30）、`per_layer.e2e=skipped`（计划表态 not_needed）；`per_check` 七项（shell-syntax / check-norms / check-norm-map / check-core-snapshot / check-skill-contracts / check-docs / check-skill-copy-sync）全 pass。
- 任务完整性报数（只报数）：add-audit-conformance-dimension 7/7、add-meta-rule-content-boundary 12/12——incomplete=0，无交人判面。
- `machine_pinning` advisory：0 条 / 0 dated / 0 豁免（本批 change 工件无机器取值形态）。
- 证据寻址：`evidence_source` unit/aindops、unit/cli、systest/aindops 三层锚 2026.12.13-add-audit-conformance-dimension；代码指纹 `84c204b`（scheme `aeba16f6acd1`）全层一致。
- `triad_fingerprint.state=no-baseline`（准出报告未留痕完整指纹，无法承继）——引擎 note 级；qualify 报告「三件套内容指纹」表已留三件 sha256，可按指认复核。
- 语义面（aind-feature-assess）：准入时刻复跑 `assess.py --dir .agents/worktrees/add-audit-conformance-dimension --ref HEAD --profile delivery` → `findings=[]`、`recommended_disposition=allow`；门禁 `allowed` = 引擎机械通过 + 语义 allow + 安全红线核查（入口 = master worktree、形态判定器 pending→ok、无语义冲突、远端删除留痕尖端 SHA）。
- `t2_short_circuit=none`（本轮合并对象数 = 2，仅单分支轮可短路）→ T2 按 profile delivery 全层跑。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.13-add-audit-conformance-dimension | 全覆盖：R-1..R-11 → D1–D14（三维度模型 / 义务注册表 X1–X7 / §六.11 修宪 / 登记簿瘦列与迁出 / 落点去项目化）→ unit + systest 两层 needed 通过标准逐 R 兑现（e2e 显式豁免） | 对齐 | 机械齐备（`docs_triad` 全 ok）+ test-plan「通过标准」逐条锚 R-1..R-11 + assess `triad_chain=pass`；准入时刻 feature 尖端 = origin 尖端（379f00f1）未漂移，准出后删文档窗口不存在 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-audit-conformance-dimension | 过(needed×2 / e2e not_needed) | 已归档 → 2026-12-13-add-audit-conformance-dimension | 不适用（本仓不设 specs，`openspec/` 仅工作台，AGENTS.md §六.9） | 是 |
| add-meta-rule-content-boundary | 过(needed×2 / e2e not_needed) | 已归档 → 2026-12-13-add-meta-rule-content-boundary | 同上 | 是 |

- 归档资格合并后复判：关联分支已合并（09ff73cf 两父核对）+ 两 change 任务全 complete（7/7、12/12）→ 逐个 `openspec archive --yes` rc=0（原生命令自带 validate 第二道防线）。归档后活跃 change 区清零。归档前以 feature 尖端 SHA 跑 `worktree_merge_form.py`：`already_merged`（merge_sha 09ff73cf），允许归档。

## 台账关闭归口（承接反查）

| 编号 | 册 | 承接 change | 关闭动作 | 结果 |
|------|----|------------|---------|------|
| （无） | — | — | — | 零命中，本步不执行 |

- 承接反查：`dev-notes/issues.md` / `backlog.md` / `milestones.md` 对 `add-audit-conformance-dimension` / `add-meta-rule-content-boundary` 零命中（迭代 lifecycle 亦记「台账零承接行、零台账写产物」）→ 按 SKILL 义务条「无承接行即跳过」处理，不阻断收口。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-audit-conformance-dimension 批次 2 change master 收口` | 成功 | T1 结构提交：归档产物 10 路径随此提交入库（62aba359..14dbca75） |
| M | `docs(admit): 集成收口报告骨架 20261213-221537` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |
| M | `docs(admit): T2 集成验证证据 20261213-221537` | 成功 | T2 证据提交：本报告 T2 填空 + `evidence/` 18 件 + 迭代 C 实例终态 + runs 外置（26 目外置 / manifest 62 行） |

- 收口判定：提交范围限本次运行产物（归档移动 + 报告 + T2 证据）；[禁止] `git add -A` 已遵守——`.dsh/.aindops-manifest.json` 历史滞留改动未纳入（见异常）。发布与提交解耦：HEAD 领先 origin/master 即 push。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | T2 隔离树 `master-t2-20261213-221537` @ c756ff63（origin/master）；`build` 幂等成功零镜像（零工作负载项目）；`up --env test --branch master` 幂等建 ns `aindops-master`（e2e 末步 recycle ×2 已回收，ns 复核不存在） |
| unit | 已执行 | unit/aindops **1008/1008 pass**（29s）；unit/cli 153 cases（151 passed / 2 skipped 带真实理由 / 0 failed）；指纹 `b470371d`（scheme `aeba16f6acd1`）全层一致 |
| integration（系统内） | 已执行 | systest/aindops **30/30 pass**；同指纹 |
| e2e | 已执行 | **1/1 case pass**（rc=0，193s）：build → up → check → smoke → recycle ×2（幂等重入）→ entry-contract 全步 rc=0；同指纹 |

- 环境隔离：入口未暴露 `down` 动词 → 记「竞争环境」，**该轮耗时不可作基线**（integration-standards.md §8.3）；`warm` 未暴露 → 预热不适用。unit 先于构建执行（§8.3 偏序）。
- 证据回传验收（§8.2）：目标机隔离树 `evidence/` **18 件** scp 回传，逐件 SHA256 相等 **18/18**、mismatch=0；runs 副本唯一（duplicates=0）；目标机隔离树 `git status --porcelain -uall` 回传后清副本，`git worktree remove` 成功（git 在脏树下拒绝，成功即证净树），注册 0 命中 / 目录 GONE。
- 收证后清理：T2 三个 Job 均同步收证后即删（一次性域用后即清 §五）；`aindops-master` ns 由 e2e 末步 recycle 回收。
- `runs/` 外置（§8.2）：T2 证据提交前执行 `python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3` → 1 zip / manifest **62 行** / 26 个 git 跟踪 run 目外置；当前 T2 run 目在窗口内保留，`archive.zip` 未触碰。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无） | — | — | — |

- 无豁免行 = 未豁免、按 profile 全跑。

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | OK |
| `check_norms.py .` | rc=0 | OK（参数 = 仓库根；13 warnings 非红） |
| `check_core_snapshot.py` | rc=0 | OK（权威对拍；快照 19 件） |

- 复跑时刻：2026-12-14T09:49+08:00（T2 证据提交前，integration-standards.md §8.4）；三件全绿，红树未入库。复跑路径 = 仓库根 `skills/_shared/tests/`（**非** `.dsh/skills/...`——后者的 `parents[3]` 解析为 `.dsh`，会把权威目录误判缺失）。

## 生命周期对象清单

> C 表（唯一运行清单；权威 = lifecycle-object-contract.md §四）；本轮全部对象实例行，替代旧「合并后回收」/「待归档会话」分表。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`state` 用 §4.2 闭集；T1 建行、T2 只追加（T2 隔离树行在 T2 追加）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| branch-remote-audit | remote-ref | origin/feature/add-audit-conformance-dimension @ 379f00f1 | ephemeral | repo | admit | reclaimed | reclaim | null | `git push origin --delete` rc=0；尖端 379f00f1（唯一还原线索） | null | null | null |
| wt-machine-audit | target-worktree | 115:/root/.aindops/worktrees/andops/feature/add-audit-conformance-dimension @ 5018d266(detached) | ephemeral | machine | admit | reclaimed | reclaim | null | 白名单取证（__pycache__ 6 件）→ clean → `worktree remove` rc=0；注册/目录双消失 | null | null | null |
| ref-bare-audit | branch | 115:~/.aindops/repos/andops.git refs/heads/feature/add-audit-conformance-dimension | ephemeral | machine | admit | not_applicable | reclaim | null | `for-each-ref` 零命中（对象不存在） | null | 对象不存在 | gate |
| ns-audit | k8s-ns | aindops-feature-add-audit-conformance-dimension | ephemeral | machine | admit | reclaimed | reclaim | null | 入口 `recycle` 已回收=1；删除并复核消失 | null | null | null |
| image-tag-audit | image-tag | （零工作负载，无镜像产出） | ephemeral | machine | admit | not_applicable | build | null | `build` 幂等零镜像（镜像清单为空） | null | 无候选镜像 | gate |
| job-unit-aindops | job | aindops-unit-aindops-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | 1008/1008 pass；收证即清（qualify 轮，ns 内零资源复核） | null | null | null |
| job-unit-cli | job | aindops-unit-cli-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | 153 cases（151 pass / 2 skipped）；收证即清 | null | null | null |
| job-systest-aindops | job | aindops-systest-aindops-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | 30/30 pass；收证即清 | null | null | null |
| job-static-shell-syntax | job | aindops-static-shell-syntax-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；逐 Job 收证即清 | null | null | null |
| job-static-check-norms | job | aindops-static-check-norms-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| job-static-check-norm-map | job | aindops-static-check-norm-map-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| job-static-check-core-snapshot | job | aindops-static-check-core-snapshot-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| job-static-check-skill-contracts | job | aindops-static-check-skill-contracts-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| job-static-check-docs | job | aindops-static-check-docs-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| job-static-check-skill-copy-sync | job | aindops-static-check-skill-copy-sync-84c204b | ephemeral | machine | admit | reclaimed | reclaim | null | rc=0；收证即清 | null | null | null |
| session-qualify-audit | session | session-1f888de4-9e49-47fd-be3d-2a852b47793f | ephemeral | host | admit | archived | archive-session | null | `archive_session` 归档确认；检出清理 unknown | null | null | null |
| wt-local-audit | local-worktree | D:\code\andops\.agents\worktrees\add-audit-conformance-dimension | ephemeral | repo | admit | reclaimed | reclaim | null | 6 白名单目录 125 件取证 → clean → `worktree remove` rc=0；会话已归档前置 | null | null | null |
| branch-local-audit | feature-branch | feature/add-audit-conformance-dimension @ 379f00f1 | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` → `branch -d` rc=0（无 -D） | null | null | null |
| commit-feature-audit | commit | 379f00f1（feature 尖端） | ephemeral | repo | admit | promoted | merge | null | 09ff73cf 第二父；已并入 master | null | null | null |
| master-commit-audit | master-commit | 09ff73cf | durable | repo | admit | kept | merge | null | `worktree_merge_form` postmerge=ok（first_parent=62aba359 / second_parent=379f00f1） | null | null | null |
| change-audit-main | archived-change | 2026-12-13-add-audit-conformance-dimension | durable | repo | admit | kept | archive | null | `openspec archive --yes` rc=0；归档目录在场 | null | null | null |
| change-audit-meta | archived-change | 2026-12-13-add-meta-rule-content-boundary | durable | repo | admit | kept | archive | null | `openspec archive --yes` rc=0；归档目录在场 | null | null | null |
| evidence-qualify-audit | test-evidence | dev-notes/feature/2026.12.13-add-audit-conformance-dimension/test-reports/（latest + runs） | durable | repo | admit | kept | collect | null | 指纹 84c204b 全层一致；runs 69 件回传逐件哈希 0 差异 | null | null | null |
| iteration-docs-audit | iteration-docs | dev-notes/feature/2026.12.13-add-audit-conformance-dimension/ | durable | repo | admit | kept | commit | null | 三件套 + 验证报告已入库（随合并提交） | null | null | null |
| report-admit-audit | report | dev-notes/governance/20261213-221537/report.md | durable | repo | admit | kept | report | null | 本报告 T1 骨架随 T1 提交入库 | null | null | null |
| job-t2-unit-aindops | job | andops-unit-aindops-1797171613 | ephemeral | machine | admit | reclaimed | reclaim | null | 1008/1008 pass（指纹 b470371d）；同步收证后即清 | null | null | null |
| job-t2-unit-cli | job | andops-unit-cli-1797171657 | ephemeral | machine | admit | reclaimed | reclaim | null | 153 cases（151 pass / 2 skipped / 0 failed）；收证即清 | null | null | null |
| job-t2-systest-aindops | job | andops-systest-aindops-1797171725 | ephemeral | machine | admit | reclaimed | reclaim | null | 30/30 pass；收证即清 | null | null | null |
| wt-master-t2 | target-worktree | 115:/root/.aindops/worktrees/andops/master-t2-20261213-221537 @ c756ff63(detached) | ephemeral | machine | admit | reclaimed | reclaim | null | 18 件证据回传逐件哈希相等 → `git clean -fd` 清副本 → `worktree remove` 成功（无 --force）；注册/目录双消失 | null | null | null |

- C 实例同步：`dev-notes/feature/2026.12.13-add-audit-conformance-dimension/lifecycle.json` 已由 admit 更新为终态（`check_lifecycle_object_list.py --iteration` rc=0：A=28 对象类型 / B=27 动作 / 1 实例文件），随 T2 证据提交入库。
- 会话前置：盘点 `data_plane.attribution=ok`、`ghost_sessions_source=observed`、`session_source=dsh`（三态均 ok）；归属会话先归档、后删本地工作树。归属面 `worktree_to_session` 无该工作树行，但宿主投影 `sessions[].working_directory` 关联该树 → 从严按「宿主投影有关联」先归档（不判「会话不存在」）。
- 单会话降级：本轮 admit 会话与 qualify 会话分离（qualify 会话 = session-1f888de4，树内完成准出 → 合并后归档成功），无「会话为执行入口」预期残留。
- 回收四态汇总：已回收 6（目标机工作树 / 本地工作树 / 本地分支 / 远端分支 / ns / T2 隔离树）+ Job 域 13（收证即清）；已不存在 2（bare ref / 无候选镜像，记 `not_applicable`）；已归档 1（会话）；不应删 0；失败 0。`path` = whitelist 2（两棵工作树的忽略件白名单清理）/ null 其余。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | — | — | — | — |

## 内容面审计

> 按迭代页脚 `**内容面**：mixed` 路由（closeout-orchestration.md §三）；准入时刻复核 qualify 排除留痕与复议触发点。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.13-add-audit-conformance-dimension | code | 不适用 | pass（无 audit 面，按 norms/team/AGENTS-code.md 既有纪律） | — |
| 2026.12.13-add-audit-conformance-dimension | norm / design | aind-project-audit（排除留痕，准入时刻复核成立） | 排除：本批即审计规范自身重构 + 宪法立法，审计职能由前置承担（逐 change 一致性核对 CRITICAL 0 + 守卫 6 断言 + 九守卫全绿 + 三轮用户复检裁决内嵌 design）；复议触发点仍在 = 下轮维度②符合性审计（新能力 dogfooding）覆盖本批 norms 改动面 | dev-notes/feature/2026.12.13-add-audit-conformance-dimension/test-reports/consistency-report.md |
| 2026.12.13-add-audit-conformance-dimension | article | 不适用 | 不适用（本批无 articles/ 产物） | — |

## 实施发现 + 去向 / 待登记清单

| 编号 | 类型(D/F) | 一句话 | 去向 / 建议承接 |
|------|-----------|--------|----------------|
| （待登记） | F | 显式 `EV_ROOT` 时误置 `EV_LATEST=.` 导致目标机证据平铺布局（qualify 场景与 admit T2 场景 EV_LATEST 语义不同，入口可考虑拒收或文档钉死） | 交 master 侧 `aind-workitem-register` 登记（拟立 `fix-ev-latest-qualify-layout`；本轮重排后证据无损 40/40 对账） |
| （待登记） | F | AGENTS-audit.md §3.3 维度声明块行清单与 `references/cells.md` 行表弱耦合（行增删两处同步） | 交维度②审计复核；登记来源本轮 consistency-report WARNING-1（守卫断言①已锁一致性） |

## 异常

| 停止点 | 原因 |
|--------|------|
| 收口提交（范围校验） | `.dsh/.aindops-manifest.json` 存在非本次产物的历史滞留改动（宿主侧清理退役旧名 aind-design-audit / aind-implementation-audit / aind-norm-audit / aind-upstream-audit → aind-project-audit；HEAD 仍留旧名）：按 integration-standards.md §七 不擅自纳入、不回退，留待人裁决——单独提交或登记台账候选。本轮收口提交范围校验通过（仅归档移动 + 报告入库），未阻断 |
| 存量残留观察（非本轮对象） | 目标机遗留 `master-t2-20261210-133105` 与多棵已合并 feature 工作树（admission-trigger-signals / checker-consistency / clear-open-workitems / closeout-report-conformance / naming-term-convergence / docs-norms-conformance / 2026.12.11-add-project-audit-system）与未注册目录 `~/.aindops/worktrees/andops/feature`——本轮不越权处置，交 `aind-env-tidy` / `aind-feature-discard` 候选面 |

## 图例

- 短把手：M = D:\code\andops（master worktree，完整路径只在图例出现一次）。
- 机器：115 = 目标测试机 10.126.126.1（deploy/envs/test.env，root）。
- 触发面加载清单（check_trigger_load.py）：expected 5 / declared 5 / missing 0——declared = norms/core/AGENTS-audit.md、norms/core/AGENTS-norm-authoring.md、norms/core/AGENTS-skill.md、norms/flow/AGENTS-test-flow.md、norms/flow/AGENTS-workbench.md（触碰集 = 本批 127 路径：规范正文 / 审计 skill 面 / 守卫测试 / 三件套与验证工件；本迭代实际消费：AGENTS-audit.md 为改动对象、AGENTS-norm-authoring.md 为修宪细则判据、AGENTS-skill.md 为 §四 从属声明对象、AGENTS-test-flow.md 为计划表态与证据体例、AGENTS-workbench.md 为迭代↔change 绑定与归档钩子）
