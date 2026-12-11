# 集成收口报告 20261211-213711

- 时间：2026-12-11 21:37:11
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0（andops）
- 执行入口：M（master worktree，合并后 @ 91d5c2dc；起点 3a0e9c4f 与 origin/master 同步）
- 本轮范围：全量（唯一待合并对象 `feature/add-project-audit-system`）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.3

## 要点（先看这里）

- 本轮合并：1 个分支（`add-project-audit-system`，--no-ff @ 91d5c2dc，形态 ok，--before 3a0e9c4f + feature ec7b9490）；未合并：0 个
- 归档：1 个 change（`2026-12-11-add-project-audit-system`，validate rc0）；收口提交 / 发布：T1 已提交并推送；T2 证据待集成验证后提交
- 需要你处理 / 异常：无停止级异常；① 115 目标机树含 8 件不可还原旧轮证据件（blocked-human）交 `aind-feature-discard` 甲档授权；② 内容面审计 5 fail（同 commit 机械替换收尾缺陷，allow 附跟进）+ 2 needs_human 交 `aind-workitem-register`；③ 触发面加载 missing 6（记因见「合并门禁与合并」节尾）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-project-audit-system | 2026.12.11-add-project-audit-system | add-project-audit-system | unit=needed（证据兑现）/ systest=not_needed（显式豁免）/ e2e=not_needed（显式豁免） | R=ok / D=ok / T=ok / 互引=ok | 过（allowed=true，reasons 空） | 已合并(--no-ff, 91d5c2dc，形态 ok) | 成功（91d5c2dc 推送，快进自 10b3bef7） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-workbench.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。
- 引擎机械结论：`allowed=true`；`per_layer` unit=pass（aindops 990/990 + cli 129+2skip，指纹 c4064199）、systest/e2e=skipped（计划豁免）；`per_check` 七项静态检查全 pass；`iteration_binding` ok（携带 = 声明 = `[add-project-audit-system]`，批次 2026.12.11）；`docs_triad` 全 ok；`stray_files=ok`；`bootstrap` 不需要。
- 准入时刻重判留痕：qualify 侧 20:30→21:09 补齐（8 提交：三件套骨架 + test-stances 表态 + 互引 R-<n> 映射 + 页脚身份锚 + 七项 checks 证据 + unit 证据归位）后重跑引擎，从上一轮 `allowed=false`（报告 20261211-203005）翻转为本轮 `allowed=true`；分支已推送（origin/feature/add-project-audit-system @ ec7b9490）满足「已准出、已推送」前提。
- **waiver 语义留痕**（gate-rubric §三 `waiver` 判据 + 引擎 advisory note）：systest `not_needed` 理由引声明面载体事实（`deploy/project.yaml` test_units：systest 载体 = bash 套件面）+ 本轮 diff 核查 `*.sh` 触及 0 件；e2e `not_needed` 理由引 deploy/ 域零触及（diff 核查 0 件）并显式声明「master T2 按 profile 照旧全跑，不继承计划豁免」——两理由均引声明面结论，语义成立；T1 跳层（systest/e2e）与 T2 跑层（delivery 全层）不构成矛盾，报告分栏记。
- AI 门禁层语义复核（gate-rubric §三）：`triad_chain` pass（R-1~R-5 → D1-D12 → 通过标准全可判定，下游承接两边一致）；`evidence_shape` pass（两份 unit summary 同指纹 c4064199、status=pass、carrier=shared-runner 与声明一致，七件 checks 同指纹 rc=0）；`waiver` pass（如上）；`program_surface=program` → T2 照旧全跑；`task_completeness` 判 `complete`（12/12，归档人判放行条件满足）。无翻案理由。
- `machine_pinning` 摘要：0 条目 / `dated` 分布无 / `exempted_changes` 空（advisory，判据 AGENTS-deploy.md §九）。
- 触发面加载清单（`skills/_shared/tests/check_trigger_load.py`）：**expected 6 / declared 0 / missing 6**——missing：`norms/core/AGENTS-audit.md`、`norms/core/AGENTS-norm-authoring.md`、`norms/core/AGENTS-skill.md`、`norms/flow/AGENTS-docs-flow.md`、`norms/flow/AGENTS-test-flow.md`、`norms/flow/AGENTS-workbench.md`。理由：本轮 admit 编排的门禁 / 合并 / 回收判据全部经 skill 内部权威（integration-standards.md）+ 共享契约（safety-redlines / gate-rubric / lifecycle-object-contract / reclaim 前置判据）指针消费完成，未逐份加载触发型规范正文，属加载面记因而非义务缺口；按标准 [禁止] 阻断，缺项交 `aind-workitem-register` 评估（checker declared 口径 or admit 编排补加载声明）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.11-add-project-audit-system | 全覆盖：R-1→D1/D2/D3/D4→check_norms rc=0；R-2→D4/D5/D10→check_skill_contracts rc=0（retired-names 活跃面 0 命中）；R-3→D6/D7/D9/D11→check_skill_contracts rc=0；R-4→D6→单测 7 + C1 回归锚；R-5→预算棘轮 --update→skill_surface_budget.json 落地 | 对齐 | requirements「判据摘要」逐条有可判定判据；design「决策摘要」逐 D 可溯；test-plan「计划 → 需求映射」表逐项 R-<n> 引用；下游承接（F-205/F-206 去向、矩阵复议点）两文档一致 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| add-project-audit-system | 过（unit needed / systest+e2e 显式豁免） | 已归档（`archive/2026-12-11-add-project-audit-system`） | 无主 spec 可并（本仓 openspec 仅作变更工作台，不设 specs，根 AGENTS.md §六.9；delta 随归档目录留存） | 是（T1 结构提交） |

- 归档资格【合并后复判】：关联分支已合并（merge_sha 91d5c2dc，历史形态判定 `already_merged`）✅ + tasks `complete`（12/12）✅ → 归档执行。`openspec validate --specs` rc=0（第二道防线）。
- 归档钩子按 `norms/flow/AGENTS-workbench.md` §三执行；活跃 change 目录清零。

### 台账关闭归口

- 按 `承接:` 迭代段反查本迭代（`2026.12.11-add-project-audit-system`）：三本台账（issues / backlog / milestones）**零命中** → 台账关闭归口**不执行**（义务条款：无承接行则跳过、不阻断收口）。迭代页脚声明的 F-205 / F-206「保持待修」与台账现状一致，其修复去向已列独立拟立 change（`refresh-doc-footer-freshness` / `ledger-reversal-linkage`）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: add-project-audit-system master 收口（合并 + 归档）` | 成功（ad7792c9） | T1 结构提交：合并 + 归档产物随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261211-213711` | 成功（f6faca1a，3a0e9c4f..f6faca1a 快进推送） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 发布判定：HEAD 领先 `origin/master` → `push origin master`；与提交解耦。
- 提交范围校验：工作区改动 = 归档产物（openspec/changes 移入 archive/）+ 本报告目录，无超范围非证据类改动；[禁止] `git add -A`。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 入口 `check --json` pass；`up` 幂等确保 ns `aindops-master`（零工作负载）；`down` 未暴露（入口 `--help` 实证）→ 记「竞争环境」，该轮耗时不可作基线；e2e recycle 自闭环回收 ns，验证后环境净态 |
| unit | 已执行 | aindops 990/990 pass（0 失败 0 错误）；cli 129 pass + 2 skipped（0 失败 0 错误）；carrier=shared-runner；指纹 bd01868a |
| integration（系统内） | 已执行 | systest/aindops 30/30 pass；carrier=shared-runner；指纹 bd01868a |
| e2e | 已执行 | pass（build → up → check → smoke → recycle ×2 全动词演练 + 宿主侧入口契约校验，7 步 rc=0，187s）；指纹 bd01868a |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，profile=delivery 三层全跑。T2 事实：目标机基线快进 3a0e9c4f → f6faca1a 后建隔离树（detached @ origin/master，工作区干净）；`check --json` pass；全部入口调用经同一显式 `EV_ROOT=<T2树>/dev-notes/governance/20261211-213711/evidence` / `EV_LATEST=.` 驱动；长动作三件顺序（`--async` → `wait --job` → `--collect --job`，判定只读 `summary.json`）；e2e 恒同步。
- 收证回传验收（§8.2 三项）：① 闭集结构成立；② 21 件逐件 blob 相等（双端 sha256 清单 diff=0）；③ 目标机树 `git status --porcelain -uall` 证据外零漂移。
- 覆盖强度：delivery 全层实跑；计划 systest/e2e `not_needed` 不继承（§3.1），T2 豁免表未落行。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

- 未落行 = 未豁免、按 profile 全跑（计划 e2e `not_needed` 不继承，§3.1）。

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`（2026-12-11 21:57 前后复跑） |
| `check_norms.py .` | rc=0 | 参数 = 仓库根（integration-standards §8.4） |
| `check_core_snapshot.py` | rc=0 | `[core-snapshot] OK（权威对拍；快照 19 件）` |
| `check_skill_contracts.py` | rc=0 | 内容面审计 F7 的 merge 后旧名终检并入本复跑：四面 0 / 旧名 0 / 模态 0 / 章结构 0 命中 |

- runs 外置先行：`runs_evidence.py externalize --repo . --keep 3` → to_externalize 1 / zips 1 / manifest_rows 3 / duplicates 0，exit 0。任一 checker 无红后才提交本证据（[禁止] 红树证据入库）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `skills/_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。T1 建行、T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feat-branch | feature-branch | feature/add-project-audit-system | ephemeral | repo | admit | reclaimed | reclaim | null | promote 经 merge 91d5c2dc（形态 ok）→ 本地分支 `-d` 删除（was ec7b9490，`-d` 把关通过，upstream 先摘除） | null | null | null |
| remote-ref | remote-ref | origin/feature/add-project-audit-system | ephemeral | repo | admit | reclaimed | reclaim | null | `git push origin --delete` 成功（`[deleted]`，尖端 SHA ec7b9490 留痕本行与本报告） | null | null | null |
| feat-worktree | local-worktree | D:\code\andops\.agents\worktrees\add-project-audit-system | ephemeral | repo | admit | reclaimed | reclaim | null | 通道 1（树干净）：`worktree remove` rc=0；删除前置四项：attribution=ok、ghost_sessions_source=observed、归属会话已归档（session-ff9db493）、三值并列见本行 | null | null | null |
| target-worktree | target-worktree | 115:~/.aindops/worktrees/andops/2026.12.11-add-project-audit-system | ephemeral | machine | admit | blocked | reclaim | null | 12 件未跟踪件取证：4 件 blob-reachable、**8 件 NOT-REACHABLE**（双层 latest 旧轮 summary/report ×4 + runs junit/summary ×4，blob 不在 rev-list --objects --all 可达集）→ 判据① 不满足，通道 3 整树保留，交 `aind-feature-discard` 甲档逐对象授权 | blocked-human | null | null |
| ns-feature-audit | k8s-ns | aindops-feature-add-project-audit-system | ephemeral | machine | admit | reclaimed | reclaim | null | 标准入口 `recycle --env test --branch feature/add-project-audit-system`：已回收=1、删除并复核消失（ns 清单 grep 空） | null | null | null |
| qualify-session | session | session-ff9db493-ffe9-4cb6-812a-648a929426cd | ephemeral | host | admit | archived | archive-session | null | `archive_session` 直驱（wait_cleanup_ms=30000）返回已归档；`cleanup` 状态=检出清理 unknown（分支始终保留）——只陈述状态，不当作工作树已删的证据（工作树由上列 feat-worktree 行独立证明） | null | null | null |
| audit-child-session | child-session | （本会话 subagent：norm-audit-face） | ephemeral | host | admit | active | cascade | null | 内容面审计执行会话，随父（本会话 = admit 执行入口）级联；父不归档（执行入口会话自不归档，§五.1 预期态），子随父保留 | null | null | null |
| merge-commit | master-commit | 91d5c2dc（合并提交） | durable | repo | admit | kept | promote | null | `git log` 两父 3a0e9c4f + ec7b9490；worktree_merge_form postmerge verdict=ok | null | null | null |
| archived-change | archived-change | archive/2026-12-11-add-project-audit-system | durable | repo | admit | archived | archive | null | `openspec archive --yes` Task status ✓ Complete；validate rc0 | null | null | null |
| feature-evidence | test-evidence | dev-notes/feature/2026.12.11-add-project-audit-system/test-reports/latest/（13 件） | durable | repo | admit | kept | collect | null | 随 feature 分支合并入库（unit ×2 + checks ×7 + handle/report）；代码指纹 c4064199 | null | null | null |
| t2-tree | target-worktree | 115:~/.aindops/worktrees/andops/master-t2-20261211-213711 | ephemeral | machine | admit | pending-reclaim | test | reclaim | @f6faca1a detached；T2 四层证据收齐回传（21 件 blob 相等，见「master 集成验证结果」节尾） | null | null | null |
| ns-master-t2 | k8s-ns | aindops-master | ephemeral | machine | admit | reclaimed | reclaim | null | e2e recycle 自闭环回执；unit/systest Job 亦在此 ns 执行并收证即清 | null | null | null |
| job-unit-aindops | job | andops-unit-aindops-bd01868a | ephemeral | machine | admit | reclaimed | collect | null | 收证回执（test --collect 完成，一次性域用后即清） | null | null | null |
| job-unit-cli | job | andops-unit-cli-bd01868a | ephemeral | machine | admit | reclaimed | collect | null | 同上 | null | null | null |
| job-systest-aindops | job | andops-systest-aindops-bd01868a | ephemeral | machine | admit | reclaimed | collect | null | 同上 | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261211-213711/evidence/（21 件） | durable | repo | admit | kept | collect | null | summary.json ×4 + runs/ 原始件 ×4 目，21 件 blob 相等回传；随 T2 证据提交入库 | null | null | null |
| t2-tree | target-worktree | 115:~/.aindops/worktrees/andops/master-t2-20261211-213711 | ephemeral | machine | admit | reclaimed | reclaim | null | t2-tree 行终态推进（§4.3，T2 追加）：safety-redlines §三通道 2——22 件取证全 blob-reachable（附录清单）→ 白名单 `git clean -fd -- dev-notes/governance/20261211-213711` → `git worktree remove` rc=0（无 `--force`）→ 终态核查（注册 grep=0 / 目录 grep=0，clean 后 porcelain=0） | null | null | null |

- 单会话降级声明：本轮 admit 在 master 会话（lead）端到端执行；feature worktree 归属会话（qualify 侧，session-ff9db493）由本 skill 端到端归档（B 表 `archive-session`，executor=admit）后删除承载对象——非 §五.1「单会话模式」情形（两会话分属两树）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|

- 本轮无未合并对象。

## 已合并载体残留（无主）

> 交 `aind-feature-discard` 的候选与未收敛项（交接面；判据 = integration-standards §五.1 / safety-redlines §三）。

| 对象 | 归属 | 内容 | 未收敛项 |
|------|------|------|---------|
| 115:~/.aindops/worktrees/andops/2026.12.11-add-project-audit-system（含检出分支 feature/add-project-audit-system @ b858755a） | 已合并迭代载体（merge_sha 91d5c2dc） | qualify 测试执行树；12 件未跟踪件中 8 件不可还原 | **不可还原（8 件）**：`test-reports/latest/latest/unit/{aindops,cli}/{report.md,summary.json}` ×4 + `test-reports/latest/runs/20261211-210946-c406419/unit/aindops/{junit.xml,summary.json}` ×2 + `runs/20261211-210947-c406419/unit/cli/{junit.xml,summary.json}` ×2——blob 均不在仓库可达集（旧轮测试产物，未入库）；删除需逐对象授权（甲档），[禁止] 以「已合并」假定乙档无损 |

- 取证清单（path | blob | proof）留存于目标机脚本执行输出与本报告 C 表 target-worktree 行；取证时刻 fetch 基线 origin/master=3a0e9c4f。
- 同型残留（非本轮对象，列作对账参考，不处理）：`master-t2-20261210-133105`（上轮 T2 树）、`docs-norms-conformance`、4 个 `aindops-feature-*` ns（其他在途迭代派生）。

## 内容面审计

> 迭代页脚 `**内容面**：norm` → 按 closeout-orchestration §三路由执行（合并后路由权威 = `aind-project-audit` 规范面组；审计经独立只读会话执行，聚焦本轮规范面改动）。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.12.11-add-project-audit-system | norm | aind-project-audit（规范面组 N 格；子代理承载，聚焦语义面） | **disposition=allow（附跟进清单）**：12 findings——5 fail / 2 needs_human / 5 pass | 本节 findings 全录 |

- **fail（5，同 commit 33325dff 机械替换收尾缺陷，不改规范语义，可机械修复）**：
  - F1：8 个本轮实质改写的契约页脚「最后更新/版本」未推进（AGENTS-docs.md:161、AGENTS-skill.md:111、AGENTS-priority.md:142、safety-redlines.md:89、report-contract.md:119、closeout-orchestration.md:89、readiness-standards.md:140、AGENTS-article.md:332）——违反根 AGENTS.md §六.2 元数据修订语义，且与 AGENTS-audit.md C1 格自设断言「页脚 ≥ 最后实质修订日」自相矛盾（根 AGENTS.md 自己 bump 4.18→4.19，说明政策是 bump；机械面不查新鲜度故全绿）
  - F2：AGENTS-skill.md:24 命名例写 `aind-project-audit`（对象段实为 `project`），沿用 aind-norm-audit 旧分解未随改名更新
  - F3：AGENTS-priority.md:13、readiness-standards.md:126 机械替换未去重（三家 skill 名替换成同名三连写）
  - F4：AGENTS-docs.md:75、AGENTS-article.md:7 残留退役八维度词汇「边界与重复维度」（新矩阵对应 N3/N4），跨源术语未同步
  - F5：AGENTS-audit.md:14/89/91 引擎路径锚 `scripts/`（仓库根无此目录），实际落点 `skills/aind-project-audit/scripts/`——唯一权威规范内死链
- **needs_human（2）**：F6 AGENTS-audit.md:85-99 发现面格子 C8 缺位无注记、SKILL.md:86 区间「C1–C11」字面含不存在的 C8（毕业退役 or 漏登记，人确认）；F7 `skills/and-article-validate/` gitignore 空壳目录（旧前缀名残留，pyc 忽略产物）——merge 后旧名终检待跑 + 本地目录待回收（不入库）
- **pass（5）**：F8 路由自洽（根 AGENTS.md §2.2/§2.3/§三 ↔ AGENTS-audit.md ↔ triggers 信号 ↔ docs/reference 六文件全同步）；F9 交叉引用全存在；F10 无主题复述（§六.7 未破坏）；F11 语言政策与模态合规；F12 版本锚唯一
- **未检查面（如实声明）**：四分域 references 仅 spot grep 未逐行全量复核；`.dsh/` 镜像装配面旧名依赖机械面兜底
- **去向**：F1-F5 + F6 + F7 交 `aind-workitem-register` 登记（5 行修复 + 1 行人确认）；[禁止] 打包进本轮收口提交（超范围）

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止级异常） | 门禁 / 合并 / 归档 / 收口提交 / 集成验证均无目标塌；记账项：① 115 树 blocked-human 交 discard 甲档（见「已合并载体残留（无主）」）；② 内容面审计 5 fail + 2 needs_human 交 register；③ 触发面 missing 6 记因（见门禁节尾）；④ F7 旧名终检并入 T2 证据门禁复跑 |

## 图例

- 短把手：M = D:\code\andops（master worktree 完整路径只在图例出现一次）。

### 附录：T2 树回收取证清单（safety-redlines §三通道 2，path | blob | proof）

> 取证时刻：2026-12-11 21:5x（目标机 fetch 至 origin/master=a98f2cdf 后）；22 件 = 21 件未跟踪证据件 + 1 件跟踪文件（report.md，T1 骨架随 f6faca1a 已入库）；proof 全部 `blob-reachable`。

```text
dev-notes/governance/20261211-213711/report.md | a93eaf207b3d19c0eada5edf012fe3b025491800 | blob-reachable
dev-notes/governance/20261211-213711/evidence/systest/aindops/report.md | 0f4b385b29317960333f1c51032f4cfe8f57e66c | blob-reachable
dev-notes/governance/20261211-213711/evidence/systest/aindops/summary.json | ed6060d9efbfa493605227db31857514070a2522 | blob-reachable
dev-notes/governance/20261211-213711/evidence/systest/aindops/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/aindops/report.md | 642d4649279c9d00fad44047d08ffe7017a877ff | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/aindops/summary.json | c56ca3d21b05e12388b3339708d1b62396fc2ea2 | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/aindops/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/cli/report.md | 3a8efeec8a3609542d8a83df116d33ae7e9723bc | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/cli/summary.json | b522e387d1a003e29e25ead109a8e70ec362aeb8 | blob-reachable
dev-notes/governance/20261211-213711/evidence/unit/cli/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-215630-bd01868/e2e/summary.json | 88d93c211edce8ee4ae5b4b0a594d4188c8afeca | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-215315-bd01868/systest/aindops/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-215315-bd01868/systest/aindops/suites.rc | 8bd17051b708e37f25f69fb16eaf0b27f93c550a | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-215315-bd01868/systest/aindops/summary.json | ed6060d9efbfa493605227db31857514070a2522 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214256-bd01868/unit/cli/junit.xml | 3a6989988f383ffcd85bf374c59f4328cda45a03 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214256-bd01868/unit/cli/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214256-bd01868/unit/cli/summary.json | b522e387d1a003e29e25ead109a8e70ec362aeb8 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214255-bd01868/unit/aindops/junit.xml | 68e6e1b5b94f136b406f3a78a5d58615e22e47a4 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214255-bd01868/unit/aindops/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-213711/evidence/runs/20261211-214255-bd01868/unit/aindops/summary.json | c56ca3d21b05e12388b3339708d1b62396fc2ea2 | blob-reachable
dev-notes/governance/20261211-213711/evidence/e2e/report.md | 5b9615ba1630ec77ca3329696d12b794bedb7911 | blob-reachable
dev-notes/governance/20261211-213711/evidence/e2e/summary.json | 88d93c211edce8ee4ae5b4b0a594d4188c8afeca | blob-reachable
```
