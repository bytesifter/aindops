# 集成收口报告 20261116-202204

- 时间：2026-11-16 20:22:04
- 应用：andops（DSH 装配面，project_id_source=dsh）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.0（`skills/and-feature-admit/references/integration-standards.md`；T2 按本轮并入的 §8.1 隔离树口径执行，见「master 集成验证结果」追加段）

## 要点（先看这里）

- 本轮合并 1 个分支（`feature/closeout-chain-hardening`），承载 4 个 change；未合并 0 个
- 归档 4 个 change（`closeout-reclaim-channel` / `closeout-evidence-prevention` 各带 8 / 5 条未完成门槛项，经人判放行）；收口提交 / 发布：T1 结构 + 骨架已提交并推送，集成验证待 T2
- 需要你处理 / 异常：本地工作树不可回收（`temp/` 71 件不可还原内容，保留并交 `and-feature-discard` 乙档）；台账关闭 10 项、新增 F-59…F-65 七项承接
- 集成验证（T2 追加）：三层全跑全 pass（unit 491 + cli 115/2 skip、systest 29、e2e 全动词演练含 entry-contract），指纹 `c71c3763` = `ad864573` 树；无失败、无 `not_executed`；证据 21 文件回传入库，目标机 ns / Job / 隔离树 / 一次性域均已回收

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/closeout-chain-hardening | 2026.11.16-closeout-chain-hardening | refactor-closeout-standards / closeout-residue-surface / closeout-reclaim-channel / closeout-evidence-prevention | unit=needed；systest=not_needed（理由非空）；e2e=needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, 5fe81de6197a775422a50d237b91c2bea0ca51c7，形态 ok) | T1 结构提交推送成功 |

- 门禁判定（准入时刻、`--dir <feature worktree>`）：`worktree_merge_check.py --dir <feature worktree> --branch feature/closeout-chain-hardening` → `allowed=true`、`reasons=[]`、`notes=[]`；`per_layer` unit=pass / systest=skipped / e2e=pass；`per_check` shell-syntax=pass；`task_completeness` 由逐 change 复核给出（reclaim 19/27、prevention 13/18，共 13 条未勾）；`docs_triad` 四项全 `ok`；`iteration_binding.status=ok`（携带集 [4 change] 与迭代 `**change 清单**` 双向一致，orphans / undeclared 均空）；`pure_doc.review=not_declared`（非纯文档迭代，豁免不适用）；`evidence_source` = unit/andops + unit/cli + e2e 均命中本迭代目录。
- G3 证据兑现（计划承诺 → 证据）：unit 两被测单位 `status=pass`、`carrier=shared-runner`（与 `deploy/project.yaml` 的 `test_units` 声明一致）、`code_fingerprint=7e2ea25f…` 与准入时刻现算树指纹一致（andops 491/491、cli 115 pass + 2 skip 且 skip 理由为真实文本）；e2e `status=pass`（套件级 1 例，含 entry-contract 全动词演练）；static `shell-syntax` rc=0；systest 按计划 `not_needed`（理由：零工作负载项目、本迭代无服务端行为变化）显式豁免。
- 语义判定（`and-feature-assess`）：机械 findings + 语义 findings 7 项（triad_chain / evidence_shape / task_judgment / content_face / waiver / machine_pinning_judgment 全 pass；另 1 条 warning 为我方追加发现，见「内容面审计」追加行）→ `recommended_disposition=allow`；叠加安全红线（入口 = master worktree、无未过门禁对象、无不可逆动作前置）后本 skill 计算 `allowed=true`。
- `machine_pinning` 摘要（advisory）：`items=1`（`closeout-residue-surface/proposal.md:7`，`dated=true` 历史事实形态 → 不提示）、`exempted_changes=[]`；条目 ≠ 违规，未进「未合并（原因）」区。
- 合并前置：`worktree_merge_form.py` precheck `verdict=pending`（退出 0，before=f2c85873、feature=2a0ef57a）；合并后 `verdict=ok mode=postmerge`，`merge_sha=5fe81de6197a775422a50d237b91c2bea0ca51c7`（两父 = f2c85873 / 2a0ef57a）；归档前以 feature 尖端 SHA 复跑历史形态判定 → `already_merged`（同 merge_sha），非 `bypassed`。
- 推送列指 master 收口推送；feature 分支推送由 qualify 完成（准入时 `origin/feature/closeout-chain-hardening` = 2a0ef57a 与本分支同点）。
- 未完成任务的人判留痕：13 条门槛项（真实删除演练 / 入口测试运行级 / 台账关闭）准出时刻已由用户裁定「门槛项留 master 侧」，准入时刻沿用同一判定**放行**（本次会话确认「沿用准出判定，放行」）；不作为「实现完成」记录，承接见台账 F-65。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.16-closeout-chain-hardening | 全覆盖（R-1…R-13 → D1…D17 → unit / e2e 通过标准） | 对齐 | R 项逐条有决策承接（R-1→D1/D2、R-2→D4、R-3→D5、R-4→D7、R-5→D8、R-6→D9、R-7→D10、R-8→D11、R-9→D13、R-10→D14、R-11→D15、R-12→D16、R-13→D17；D3/D6/D12 承接 R-1/R-2/R-6 分面）；needed 层（unit 全域、e2e 的 R-10/R-12）在 `test-plan.md`「通过标准」逐条可判定，unit 侧附用例 ↔ 需求覆盖映射 |

- 准入时刻重判（防准出后删文档的窗口）：本判定读合并前 feature 尖端 2a0ef57a 的三件套实文（`requirements.md:8-20` / `design.md:20-38` / `test-plan.md:29-49`），与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| refactor-closeout-standards | 过(unit=needed；systest/e2e=not_needed) | 已归档（19/19） | 不适用（本仓不设 specs，`skip_specs: true`） | 是（T1） |
| closeout-residue-surface | 过(unit=needed；systest/e2e=not_needed) | 已归档（29/29） | 不适用（`skip_specs: true`） | 是（T1） |
| closeout-reclaim-channel | 过(unit=needed；systest=not_needed / e2e=needed) | 已归档（19/27，8 条门槛项经人判放行） | 不适用（`skip_specs: true`） | 是（T1） |
| closeout-evidence-prevention | 过(unit=needed；systest=not_needed / e2e=needed) | 已归档（13/18，5 条门槛项经人判放行） | 不适用（`skip_specs: true`） | 是（T1） |

- 归档资格合并后复判：四个 change 的关联分支 `feature/closeout-chain-hardening` 当前已合并 master（本轮 merge 5fe81de619…）；`openspec validate --all` 4 passed / 0 failed；`openspec archive <change> --yes` 逐条退出 0，产物落 `openspec/changes/archive/2026-11-16-<name>/`；两个未完成 change 由 openspec 输出 `Warning: N incomplete task(s) found. Continuing due to --yes flag`，人判已于「合并门禁与合并」节留痕。
- 归档前台账复核（本轮实做）：派发项关闭 10 条——F-07 / F-30 / F-31 / F-43 / F-44（refactor）、F-36 / F-51（reclaim）、F-46 / F-50 / F-54（prevention），各带依据（change + merge 5fe81de6 + 落点）与日期 2026-11-16，已移入 `dev-notes/issues.md`「已关闭（索引）」。
- 未闭合派发项 5 条（保持开放，不美化）：F-06（缺真实报告体例机械校验）、F-14（内容面闭集仍缺实现 / 上游两审计）、F-42（design-audit 面适用性判据缺）、F-53（`prune` 动词已落、候选判据四步未补）、F-38（活锁演练 9.2 / 台账 9.4 未做，承接见 F-65）。
- 台账新登记 7 条：F-59（目标机共享树并发致 Job 卡死）/ F-60（同名 Job 静默复用旧句柄）/ F-61（F-36 防护无 deadline 感知）/ F-62（规范双正文：三域分工两处正文）/ F-63（本轮自写 T2 指令错误 + 章号重复）/ F-64（安全地板判据① 无工具生成忽略物例外，P0）/ F-65（归档后 13 条门槛项承接）。
- `check_issue_ledger.py` / `check_demand_backlog.py` 均 rc=0；`check_lifecycle_object_list.py` rc=0（A=26 / B=24 / 3 实例）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: closeout-chain-hardening 收口（4 change 归档 + 台账关闭 10 / 新增 7）` | 成功 | T1 结构提交：归档产物 + 迭代 C 表（`lifecycle.json` 27 对象）+ 台账（关闭 10 / 新增 7）+ 滞留台账行（D-08）随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261116-202204` | 成功 | T1 报告骨架提交：本报告 + 准入时刻 norm 审计报告随此提交入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261116-202204` | 成功 | T2 证据提交：`evidence/` 21 文件 + 报告填空（四行 + 追加段）+ C 表追加 8 行（27 → 35）随此提交入库并推送 |

- 收口判定：提交范围 = 本次运行产物（归档产物、C 表、台账、报告骨架、norm 审计报告）+ 用户明确裁决纳入的滞留台账行（`dev-notes/backlog.md` 的 D-08 行，属台账类产物）；`temp_norms_master.txt` 与 `norms/business/.andops-norms.json` 不属本次产物、不纳入（保持未跟踪，见「异常」）。[禁止] 裸 `git add -A`，逐路径 add。
- 发布：收口前 master 与本轮合并前同点（`origin/master..master` = 0），合并 + T1 两次提交后领先 → 已 `push origin master`（提交与发布解耦判定，`integration-standards.md` §七）。
- 两段提交：T1（结构 + 骨架，本节两行）；T2（集成验证证据 + 报告填实 + C 表追加）待「master 集成验证结果」追加段。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261116-202204` @ `ad864573`（origin/master，detached）→ `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零工作负载零镜像产出）→ `up` 幂等建 ns `andops-master`；`warm` 钩子入口未暴露（`--help` 无该动词），记「不适用」 |
| unit | 已执行 | andops 491/491 pass；cli 115 pass + 2 skip / 0 failed（skip 带真实理由）；载体 `shared-runner`；指纹 `c71c3763`；`evidence/unit/{andops,cli}/summary.json`（异步提交 → `wait --job` → `test --collect` 收证） |
| integration（系统内） | 已执行 | systest andops 29/29 pass；载体 `shared-runner`；指纹 `c71c3763`；`evidence/systest/andops/summary.json` |
| e2e | 已执行 | pass（演练步 build / up / check / smoke / recycle×2 / entry-contract 全过，rc=0；指纹 `c71c3763`）；`evidence/e2e/summary.json`（套件级 1 例） |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行（镜像从推送的代码构建），三层全跑（`integration-standards.md` §八）；失败**不阻断收口**，仅出报告驱动新迭代。
- **T2 执行事实（追加）**：按本轮并入的 §8.1 在**独立 detached 隔离树** `~/.andops/worktrees/andops/master-t2-20261116-202204` @ `ad864573`（= 本轮已推送的 origin/master）内执行，未复用共享 master worktree；偏序 `check → unit → build → up → systest → e2e`（unit 先于构建，`unit=pass` 后才 build/up）；一轮一个证据目录 —— 全部入口调用（`test --async` / `wait --job` / `test --collect` / `build` / `up` / `e2e`）经同一显式 `EV_ROOT=/root/.andops/tmp/andops/admit-20261116-202204/evidence` + `EV_LATEST=.` 驱动，四份 `summary.json` 指纹同为 `c71c3763`（= ad864573 树）；长动作全异步（`--async` 取句柄 → `wait --job` 轮询 → `test --collect` 收证），判定只读 `summary.json`，未以 `wait` 退出码作结论（三个 Job 收证即清）。
- **过程偏差（追加，不改写 T1 判定）**：首次执行在隔离树内先跑了 `build` / `up` 再跑 unit，违反 `verification-pipeline.md` §一 偏序（`unit < build`）；该次产物**整轮丢弃**（重建隔离树 + 清空一次性证据域后按正确偏序重跑），本节四行只记重跑结果，首次尝试不计入证据。
- **T2 证据回传（追加）**：目标机 `evidence/` 21 文件（含 `runs/` 4 个 run：unit×2 / systest / e2e 原始件）经 scp 回传入库至 `dev-notes/governance/20261116-202204/evidence/`；三项验收——① 文件名集合相等（21/21）、② 逐件 sha256 相等（21/21 全等，例 `unit/andops/summary.json` af5a5cc1…、`e2e/summary.json` 3e518f9f…）、③ 目标机隔离树 `git status --porcelain -uall` = 0 行（证据未入工作树）。目标机一次性域 `~/.andops/tmp/andops/admit-20261116-202204/` 用后即清（`TMP_GONE`）。
- **T2 回收（追加）**：隔离树按 `safety-redlines.md` §三 处置——无未跟踪 / 无修改件，忽略件 324 类缓存（`cli/node_modules` 248 / `__pycache__` 6 目录 72 / `.pytest_cache` 4）全为工具生成、无人工改动，报告列明后 `git worktree remove` rc=0（无 `--force`），注册 0 + `DIR_GONE`；本分支 ns 经新入口回收（`recycle --env test --branch feature/closeout-chain-hardening`：已回收=1 / 已不存在=0 / 不应删=0 / 删除失败=0，复核消失）；`kubectl` 复核无 andops ns / Job / pod。
- **T2 证据门禁复跑（追加，F-44）**：T2 证据提交**之前**在 master worktree 复跑 —— `check_issue_ledger.py` rc=0（2026-11-16 21:08）、`check_demand_backlog.py` rc=0、`check_skills_contracts.py` / `check_lifecycle_object_list.py` / `check_skill_copy_sync.py` / `check_docs.py` / `check_contracts.py` / `check_no_action_verbs.py` 全 rc=0。`check_norms.py` 按**正确形态** `check_norms.py <仓库根>` 跑 = rc=0（errors=0 / warnings=0）；同刻按本轮标准 §8.3 字面形态 `check_norms.py norms` 复验 = rc=1（errors=20，登记文件被判缺失的假红）→ 该字面形态不采信，已登记 F-63，本轮以正确形态作为证据门禁结论。
- **T2 豁免（追加）**：无跳层——按 `delivery` 档三层全跑（unit / systest / e2e），不继承 feature 计划对 systest 的 `not_needed`（`integration-standards.md` §3.1）；本节无「T2 豁免」行。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.16-closeout-chain-hardening/lifecycle.json`（35 对象，checker rc=0）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| active-change-1 | active-change | closeout-residue-surface | ephemeral | repo | admit | archived | archive | null | openspec archive → openspec/changes/archive/2026-11-16-closeout-residue-surface/ | null | null | null |
| active-change-2 | active-change | refactor-closeout-standards | ephemeral | repo | admit | archived | archive | null | openspec archive → openspec/changes/archive/2026-11-16-refactor-closeout-standards/ | null | null | null |
| active-change-3 | active-change | closeout-reclaim-channel | ephemeral | repo | admit | archived | archive | null | openspec archive → openspec/changes/archive/2026-11-16-closeout-reclaim-channel/ | null | 8 条门槛项（真实删除演练 / 入口测试 / 台账 / 评审）留 master 侧 | human |
| active-change-4 | active-change | closeout-evidence-prevention | ephemeral | repo | admit | archived | archive | null | openspec archive → openspec/changes/archive/2026-11-16-closeout-evidence-prevention/ | null | 5 条门槛项（套件运行 / 目标机实测 / 三件套下游）留 master 侧 | human |
| feature-branch | feature-branch | feature/closeout-chain-hardening | ephemeral | repo | admit | blocked | reclaim | null | 本地分支仍被本地工作树 checkout（git worktree list 显示），不可删；见 local-worktree 行 | blocked-human | null | null |
| local-worktree | local-worktree | D:/code/andops/.agents/worktrees/closeout-chain-hardening | ephemeral | repo | admit | blocked | reclaim | null | 保留：gitignored temp/ 71 件（开发期补丁脚本 + 输出）无 blob-reachable / same-path-equal 证据，按 safety-redlines §三 判据① 不可自删；丢失清单见收口报告「异常」；交 and-feature-discard 乙档 | blocked-human | null | null |
| target-worktree | target-worktree | /root/.andops/worktrees/andops/feature/closeout-chain-hardening | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 git worktree remove rc=0（无 --force）：注册已移除 + DIR_GONE；忽略件 324 件全为工具生成缓存（node_modules 248 / __pycache__ 72 / .pytest_cache 4），报告列明判定依据 | null | null | null |
| k8s-ns | k8s-ns | andops-feature-closeout-chain-hardening | ephemeral | machine | admit | reclaimed | reclaim | null | admit 轮经入口 recycle --env test --branch feature/closeout-chain-hardening：已回收=1 已不存在=0 不应删=0 删除失败=0，复核 ns 消失；kubectl 无 andops ns | null | null | null |
| job-unit-andops | job | andops-unit-andops-2028b726 | ephemeral | machine | qualify | reclaimed | collect | null | test --collect 收证后即清 | null | null | null |
| job-unit-cli | job | andops-unit-cli-2028b726 | ephemeral | machine | qualify | reclaimed | collect | null | test --collect 收证后即清 | null | null | null |
| job-static | job | andops-static-shell-syntax-1794824101 | ephemeral | machine | qualify | reclaimed | collect | null | test --layer static 同步执行后收证即清 | null | null | null |
| test-evidence | test-evidence | dev-notes/feature/2026.11.16-closeout-chain-hardening/test-reports/ | durable | repo | qualify | promoted | promote | null | latest/{unit,e2e,checks} + runs/ 3 个 run 目录（回传验收三项全满足，指纹 2028b726） | null | null | null |
| report-qualify | report | test-reports/qualify-report.md | durable | repo | qualify | promoted | report | null | 本报告（含 waiver 记录） | null | null | null |
| report-consistency | report | test-reports/consistency-report.md | durable | repo | qualify | promoted | report | null | 可复核 CRITICAL 数 0 | null | null | null |
| report-norm-audit | report | test-reports/norm-audit.md | durable | repo | qualify | promoted | report | null | norm 面 0 CRITICAL，4 W + 4 S 各有去向 | null | null | null |
| feat-commit | commit | 2a0ef57a4d554d323395614eef82c441cb17ac25 | ephemeral | repo | admit | promoted | merge | null | merge_sha 5fe81de6197a775422a50d237b91c2bea0ca51c7（worktree_merge_form postmerge ok / 历史判定 already_merged） | null | null | null |
| master-commit | master-commit | 5fe81de6197a775422a50d237b91c2bea0ca51c7 | durable | repo | admit | created | merge | release | before f2c85873；--no-ff --no-edit；release 旁路（无版本计划 not_applicable） | null | null | null |
| remote-ref | remote-ref | origin/feature/closeout-chain-hardening | ephemeral | repo | admit | reclaimed | reclaim | null | git push origin --delete → [deleted]；ls-remote 空；尖端 SHA 2a0ef57a4d554d323395614eef82c441cb17ac25 | null | null | null |
| session | session | session-0166fc5e-9d80-41cb-a1be-a81559f4d4a5 | ephemeral | host | admit | archived | archive-session | null | archive_session 直驱（wait_cleanup_ms=30000）；archivedSessionIds 命中；cleanup=retained（分支始终保留，不作为工作树已删证据） | null | null | human |
| job-static-late | job | andops-static-shell-syntax-1794831002 | ephemeral | machine | admit | reclaimed | reclaim | null | 随 ns 删除连带 GC（recycle 复核后 job/pod 均无） | null | null | null |
| iteration-docs | iteration-docs | dev-notes/feature/2026.11.16-closeout-chain-hardening/ | durable | repo | admit | promoted | promote | null | 随 merge 5fe81de6197a775422a50d237b91c2bea0ca51c7 入库（三件套 + lifecycle.json + 证据面） | null | null | null |
| report-norm-audit-admit | report | dev-notes/governance/20261116-202204/norm-audit.md | durable | repo | admit | created | report | null | 准入时刻 norm 面审计（八维度；确证 1 + 待确认 7 + 通用 3；8 检查器 rc=0） | null | null | null |
| report-admit | report | dev-notes/governance/20261116-202204/report.md | durable | repo | admit | created | report | null | T1 骨架提交；T2 只填空与追加 | null | null | null |
| archived-refactor-closeout-standards | archived-change | 2026-11-16-refactor-closeout-standards | durable | repo | admit | created | archive | null | openspec/changes/archive/2026-11-16-refactor-closeout-standards/（T1 入库） | null | null | null |
| archived-closeout-residue-surface | archived-change | 2026-11-16-closeout-residue-surface | durable | repo | admit | created | archive | null | openspec/changes/archive/2026-11-16-closeout-residue-surface/（T1 入库） | null | null | null |
| archived-closeout-reclaim-channel | archived-change | 2026-11-16-closeout-reclaim-channel | durable | repo | admit | created | archive | null | openspec/changes/archive/2026-11-16-closeout-reclaim-channel/（T1 入库） | null | null | null |
| archived-closeout-evidence-prevention | archived-change | 2026-11-16-closeout-evidence-prevention | durable | repo | admit | created | archive | null | openspec/changes/archive/2026-11-16-closeout-evidence-prevention/（T1 入库） | null | null | null |
| t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261116-202204 | ephemeral | machine | admit | reclaimed | reclaim | null | git worktree add @ ad864573 --detach；T2 后 git worktree remove rc=0（无 --force）；注册 0 + DIR_GONE；忽略件 324 类缓存，判定依据见报告 | null | null | null |
| job-t2-unit-andops | job | andops-unit-andops-c71c3763 | ephemeral | machine | admit | reclaimed | collect | null | test --async → wait --job → test --collect：status=pass（491/491）；收证即清（TTL 7200s 兜底） | null | null | null |
| job-t2-unit-cli | job | andops-unit-cli-c71c3763 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（117 例 / 115 passed / 2 skip 带真实理由）；收证即清 | null | null | null |
| job-t2-systest | job | andops-systest-andops-c71c3763 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（29/29）；收证即清 | null | null | null |
| k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | null | up 幂等建 ns → e2e 演练 recycle ×2 自闭环；复核 kubectl 无 andops ns | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载项目：build 零镜像产出；prune --dry-run 候选空集 not_applicable | null | 镜像候选空集（零工作负载） | policy |
| t2-evidence | test-evidence | dev-notes/governance/20261116-202204/evidence/ | durable | repo | admit | promoted | report | null | scp 回传 21 文件；文件名集合相等 + 逐件 sha256 相等（21/21）；T2 证据提交入库 | null | null | null |
| runs-evidence | test-evidence | dev-notes/governance/20261116-202204/evidence/runs/ | durable | repo | admit | promoted | promote | null | 4 个 run 目录（unit×2 / systest / e2e）原始件随 T2 入库；目标机一次性域用后即清 | null | null | null |

- 回收分档（`reclaim-contract.md` §一 三档授权）：本轮为**生命终点主回收**（remote-ref / target-worktree / session / k8s-ns）+ **乙档兜底候选**（local-worktree / feature-branch 两条 `blocked-human`，因含不可还原内容，见「异常」）；无未合并对象进入删除。
- 会话归档的 `cleanup=retained` 只陈述状态，**不作为工作树已删的证据**；本地工作树删除是独立动作且本轮未执行（原因见其行）。
- T2 追加：集成验证阶段对象（`k8s-ns` 进度推进、`job-static-late`、`k8s-ns-master`、T2 各 Job、`master-t2` 隔离树、回传证据）在「master 集成验证结果」追加段同刻追加进 C 表并同步 `lifecycle.json`。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | | | | |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.16-closeout-chain-hardening | norm | and-norm-audit | 确证项 1（规范双正文）+ 待确认 7 + 通用 3；八维度中 ①归属与加载 / ⑦语言政策 通过；8 个确定性检查器全 rc=0 | `dev-notes/governance/20261116-202204/norm-audit.md` |

- 路由取值：迭代页脚 `**内容面**：norm` → 准入时刻**实跑**（非复用准出侧报告）：确证项 = `skills/_shared/references/safety-redlines.md:15` ↔ `norms/AGENTS-deploy.md:56-60` 同一「目标机写操作三域分工」两处规则正文、双方各自声明权威——两处**均不在本轮 diff 面**（`git diff master...2a0ef57a` 不含 `norms/AGENTS-deploy.md`，`safety-redlines.md` 改动起于 `:30`），属既有缺口，已登记 F-62。
- 待确认 7 条（`AGENTS-test.md:127-128` 锚点 / 忽略件判据 / 元数据未升版、`AGENTS-skill.md:4` 无出处断言、`AGENTS-deploy.md:184` ↔ `:251` 对象数口径、引用源重定向等）与通用 3 条均带位置与去向，全文见审计报告；处置由人裁决，不阻断本轮。
- 追加行（我方 AI 复核发现，advisory 非阻断）：本轮新写入的 T2 复跑门禁条指令为 `check_norms.py norms`，实测 errors=20 / rc=1（正确形态 `check_norms.py <仓库根>` 为 rc=0），同处 `### 8.3` 章号重复（`:116` / `:128`）→ 已登记 F-63，本轮 T2 以正确形态执行并在追加段记明。

## 异常

| 停止点 | 原因 |
|--------|------|
| （记账，非停止）合并后回收：本地工作树与本地分支**保留** | 本地工作树 `D:\code\andops\.agents\worktrees\closeout-chain-hardening` 的 gitignored `temp/` 有 71 件（开发期补丁脚本 + `inv_new.json` / `norms_out.txt` / `reclaim_proof_list.json` 等输出），无 `blob-reachable` / `same-path-equal` 证据，按 `safety-redlines.md` §三 判据① 属不可还原内容 → [禁止] 自删；`.pytest_cache`（5 件）与 4 个 `__pycache__`（68 件）为工具生成物。**丢失清单** = 上述 71 件（清单见本节尾注）→ 保留并交 `and-feature-discard` **乙档**（批量授权后可删工作树 + 本地分支）。本地分支仍被该工作树 checkout，git 会拒绝删除，故未尝试。 |
| （记账，非停止）目标机工作树忽略件判定 | 目标机分支工作树含 324 件忽略件（`cli/node_modules` 248 / `__pycache__` 6 目录共 72 / `.pytest_cache` 4），全部为工具生成、无人工改动；按 §三 判据② 的「工具拥有且不承载人工改动」例外精神列入报告后 `git worktree remove` rc=0（无 `--force`），终态已收敛。该缺口（判据① 对工具生成忽略物无例外）已登记 F-64。 |
| （记账，非停止）工具生成物 / 临时文件未纳入收口提交 | `temp_norms_master.txt`（11 KB 临时输出，未跟踪）与 `norms/business/.andops-norms.json`（`{}` 生成物，未跟踪）不属本次运行产物、`[禁止] 擅自纳入` → 保持未跟踪；两者去向归本地环境治理（`and-localenv-govern` / `and-env-tidy`）。 |
| （记账，非停止）目标机 ns / 镜像 tag 回收在 T2 阶段执行 | 本轮并入的 §8.1 要求 T2 在隔离树 @ origin/master 上执行，而 `recycle` 的两条新防护（含 Running pod 的 ns 拒收回 / `*/runner-*` 保留集）只存在于**合并后**的 `deploy/deploy.sh`。为免用旧防护误删共享 runner 镜像（F-36 历史事故），ns 回收后置到推送后、以新入口执行，结果记「master 集成验证结果」追加段。 |
| （存量，不在本轮范围）目标机历史残留 | 目标机 `git worktree list` 仍有 21 条历史条目（`feature/*` 与 `master-t2-*` 游离树）、`~/.andops/tmp/andops/` 下历史作业域。属**存量载体残留**，归 `and-env-tidy` 只读出清单 → `and-feature-discard` 乙档批量；本轮只处理本分支对象（`reclaim-contract.md` §四.4「本轮 / 存量」分界）。 |

**丢失清单（本地工作树 `temp/`，71 件，逐件入报告以便授权核对）**：`add_findings.py`、`append_tests.py`、`check_prevention_tasks.py`、`check_reclaim_tasks.py`、`check_refactor_5.py`、`check_refactor_tasks.py`、`check_refactor_tasks2.py`、`check_tasks_1_3.py`、`check_tasks_2_3.py`、`check_tasks_7_34.py`、`check_tasks_8.py`、`fill_reports.py`、`find_restatement.py`、`fix_admit_pipeline.py`、`fix_anchor_pair.py`、`fix_audit_findings.py`、`fix_four_failures.py`、`fix_invalid_init.py`、`fix_meta.py`、`fix_pointer.py`、`fix_proof_granularity.py`、`fix_restatement_and_session.py`、`fix_root_cause.py`、`fix_session_block.py`、`fix_stash_tests.py`、`fix_t2_regex.py`、`fix_typos.py`、`fix_verbs.py`、`fix_w4.py`、`insert_block.py`、`insert_stash.py`、`inspect_f12.py`、`inspect_skips.py`、`inv_new.err`、`inv_new.json`、`norms_out.txt`、`patch_checker.py`、`patch_contract.py`、`patch_discard_skill.py`、`patch_docs.py`、`patch_docs2.py`、`patch_dsh.py`、`patch_entry_contract_test.py`、`patch_evroot.py`、`patch_gate_rubric.py`、`patch_integ_tpl.py`、`patch_inv_arch.py`、`patch_lifecycle.py`、`patch_offplace.py`、`patch_pointers.py`、`patch_prevention_norms.py`、`patch_prevention_return.py`、`patch_proof2_docs.py`、`patch_prune.py`、`patch_prune2.py`、`patch_qualify_tpl.py`、`patch_reclaim_contract.py`、`patch_recycle_guard.py`、`patch_safety.py`、`patch_skills.py`、`patch_skills_2_3.py`、`patch_skills2.py`、`proof_drill_5_1.py`、`reclaim_proof_list.json`、`refactor_patch.py`、`refactor_patch2.py`、`skip_check.py`、`update_reports_final.py`、`update_return.py`、`verify_8_1.py`、`waiver_lifecycle.py`。

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）。
