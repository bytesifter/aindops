# 集成收口报告 20261211-203005

- 时间：2026-12-11 20:30:05
- 应用：3381949a6a784e6d7ad92b28025c45963eec03d0（andops）
- 执行入口：M（master worktree，master @ 7504a1b0，与 origin/master 同步起点）
- 本轮范围：全量（未指定 `only`）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.3

## 要点（先看这里）

- 本轮合并：0 个分支（唯一候选 `feature/add-project-audit-system` 未过合并门禁：三件套仍是草案结构 + 测试计划无表态段 + 零证据，与分支尖端提交「分层表态待人确认」自洽）；未合并：1 个
- 归档：0 个 change（零合并，无归档对象）；收口提交 / 发布：T1 报告骨架已提交并推送；T2 证据待集成验证后提交
- 需要你处理 / 异常：无停止级异常；`add-project-audit-system` 交回 `aind-feature-qualify` 补准出功课（见「未合并（原因）」的 reverify 交接基座）；分支未推送属 git 状态类，由 qualify 固化链自愈，不计未合并原因
- T2 追加：master 集成验证四层全绿（unit aindops 990/990 + cli 129+2skip、systest 30/30、e2e 全动词演练 pass，指纹 d9d4181，目标机 115 隔离树 @ 1b56734c）；证据 21 件回传验收（逐件 blob 相等）入库

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/add-project-audit-system | 2026.12.11-add-project-audit-system | add-project-audit-system | 缺表态段 → unit/systest/e2e 全 needed（未表态=未豁免，integration-standards §三） | R=structure / D=structure / T=structure / 互引=broken | 未过（16 项 reasons，完整清单见「未合并（原因）」） | 未合并 | 不适用（无 master 提交） |

- 门禁判据：迭代解析（分支 → 迭代目录，页脚身份锚）+ 计划表态（迭代 `test-plan.md` 的 ` ```test-stances ` 机器读表态段）+ 三件套齐备与互引（`docs_triad` 确定性输出，判据见 AGENTS-docs.md §1.8）+ **迭代 ↔ change 双向一致**（`iteration_binding` 判定块，判据见 AGENTS-workbench.md §六「迭代与 change 的关系」）+ G3 测试完整性（计划承诺 → 证据兑现），由 `worktree_merge_check.py` 确定性输出 + AI 层语义判定；无计划即阻断（未表态 = 未豁免）。
- 引擎机械结论：`allowed=false`（exit 0）；`per_layer` unit/systest/e2e 全 `missing`；`per_check` 7 项静态检查全 `not_executed`（shell-syntax / check-norms / check-norm-map / check-core-snapshot / check-skill-contracts / check-docs / check-skill-copy-sync）。
- 迭代解析：`iteration_status=mismatch`——迭代 README 缺页脚 `**分支**`（全 ref）与 `**change 清单**` 声明，身份按声明判定记因；`iteration_binding` 携带集 `[add-project-audit-system]` vs 声明集空（旧格式记账，A1/A2 不阻断）。
- 入口资格（`eligibility`）：`eligible`（携带 1 个活跃 change，无台账写产物冲突 `ledger_conflict=[]`，判据 closeout-orchestration §一第 2 项）。
- `machine_pinning` 摘要：0 条目 / `dated` 分布无 / `exempted_changes` 空（advisory，不进未合并原因，判据 AGENTS-deploy.md §九）。
- 其余机械面：`stray_files=ok`；`pure_doc` 未声明（`not_declared`，从严照旧）；`program_surface=program`（fail-closed，命中程序面）；`bootstrap` 不需要；`triad_fingerprint` 无基线（迭代未解析身份锚所致）。
- AI 门禁层语义复核（叠加于机械判定，gate-rubric §三）：`triad_chain` fail（R→决策→通过标准链无从谈起，test-plan 无表态段）；`evidence_shape` 无证据可复核（missing）；`waiver` 无（无计划即无豁免，从严正确）；`content_face` 页脚无 `**内容面**` 声明 → 缺省 `code` → 记「不适用（无 audit 面）」；`program_surface` 维持 `program`、`t2_short_circuit=none` → T2 照旧全跑。无翻案理由，维持 `allowed=false`。
- 证据寻址：按 `summary.json` 的 `code_fingerprint` 在迭代内 `dev-notes/feature/<迭代>/test-reports/latest/**` 定位——该目录本轮不存在（零证据），与 reasons 一致。
- 触发面加载清单（`skills/_shared/tests/check_trigger_load.py`）：expected 0 / declared 0 / missing 0。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.12.11-add-project-audit-system | 缺口：机械面未过（R/D/T=structure、互引=broken），链覆盖无从核对 | 不对齐 | integration-standards §三 判据顺序 `docs_triad` 先行；机械齐备未达成，语义对齐不进入（模板规则：机械齐备通过后由 AI 判定） |

- 该迭代三件套为草案（分支尖端提交 194bc057 自述「三件套草案 + 分层表态待人确认」），引擎三条骨架小节缺失判定与草案状态自洽；补齐路径 = `aind-iteration-draft` 起草 → 人确认表态 → 重跑门禁（引擎 reasons 第 9 项原文）。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|

- 零合并 → 无归档对象：`add-project-audit-system` 归档资格复判前置（关联分支已合并）不满足，不进入归档（integration-standards §六）。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `docs(admit): 集成收口报告骨架 20261211-203005` | 成功（1b56734c，7504a1b0..1b56734c） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 本轮无结构提交（零合并零归档，无主干结构变更）；发布 = 推送（`rev-list --count origin/master..master` > 0 时 `push origin master`，与提交解耦）。
- 提交范围校验：工作区改动仅限本报告目录（`dev-notes/governance/20261211-203005/`），[禁止] `git add -A`。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 入口 `check --json` pass（`{"overall":"pass"}`）；`up` 幂等确保 ns `aindops-master`（零工作负载）；`down` / `warm` 未暴露（入口 `--help` 实证）→ 分别记「竞争环境」/「不适用」；e2e recycle 自闭环回收 ns，验证后环境净态（探针复核 ns 无 `aindops-master`、全集群无 andops Job） |
| unit | 已执行 | aindops 990/990 pass（0 失败 0 错误）；cli 129 pass + 2 skipped（0 失败 0 错误）；carrier=shared-runner；指纹 d9d4181 |
| integration（系统内） | 已执行 | systest/aindops 30/30 pass；carrier=shared-runner；指纹 d9d4181 |
| e2e | 已执行 | pass（build → up → check → smoke → recycle ×2 全动词演练 + 宿主侧入口契约校验，7 步 rc=0，188s）；指纹 d9d4181 |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，profile=delivery 三层全跑（integration-standards §八 / §十一）；零合并不豁免 T2（先例 20261106-135234 同口径）。目标机 = 115（`.dsh/machines/active`），在隔离树 `~/.aindops/worktrees/andops/master-t2-20261211-203005` @ `origin/master`（1b56734c）执行，`env: auto`（`.dsh/aindops.yaml`）。
- T2 事实：目标机基线快进 ebaa4898 → 1b56734c 后建树（detached、工作区干净）；全部入口调用经同一显式 `EV_ROOT=<T2树>/dev-notes/governance/20261211-203005/evidence` / `EV_LATEST=.` 驱动（一轮一个证据目录）；长动作按三件顺序（`--async` 取句柄 → `wait --job` → `test --collect --job` 收证，判定只读 `summary.json`）；e2e 入口恒同步（`[禁止] --async`，整项目一份语义）。
- 竞争环境注记：`down` 未暴露 → 环境隔离段缺位，**该轮耗时不可作基线**；`warm` 未暴露 → 记「不适用」。
- 收证回传验收（§8.2 三项）：① 闭集结构 `evidence/<层>/<被测单位>/` + `evidence/e2e/` 成立；② 21 件逐件 blob 相等（双端 sha256 清单 diff=0）；③ 目标机隔离树 `git status --porcelain -uall` 在证据目录外零漂移。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

- 未落行 = 未豁免、按 profile 全跑。

### T2 证据门禁

> T2 证据入库前复跑门禁；任一无红才可提交，[禁止] 把红树证据入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | `[issue-ledger] OK`（2026-12-11 20:40 前后复跑） |
| `check_norms.py .` | rc=0 | 参数 = 仓库根（integration-standards §8.4） |
| `check_core_snapshot.py` | rc=0 | `[core-snapshot] OK（权威对拍；快照 19 件）` |

- runs 外置先行执行：`python skills/_shared/scripts/runs_evidence.py externalize --repo . --keep 3` → to_externalize 5 / existing_archives 98 / zips 3 / manifest_rows 18 / duplicates 0，exit 0。任一 checker 无红后才提交本证据（[禁止] 红树证据入库）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `skills/_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feat-branch | feature-branch | feature/add-project-audit-system | ephemeral | repo | admit | active | gate | gate | 本报告「合并门禁与合并」表 + `worktree_merge_check.py` 输出（allowed=false） | null | null | null |
| feat-worktree | local-worktree | .agents/worktrees/add-project-audit-system | ephemeral | repo | admit | active | gate | gate | `git worktree list`（分支检出中，工作区干净） | null | null | null |
| t2-tree | target-worktree | ~/.aindops/worktrees/andops/master-t2-20261211-203005 | ephemeral | machine | admit | pending-reclaim | test | reclaim | @1b56734c detached；T2 全层证据收齐回传（见「master 集成验证结果」节尾） | null | null | null |
| ns-master | k8s-ns | aindops-master | ephemeral | machine | admit | reclaimed | reclaim | null | e2e recycle 自闭环回执 + 探针（ns 清单无 aindops-master） | null | null | null |
| job-unit-aindops | job | andops-unit-aindops-d9d4181d | ephemeral | machine | admit | reclaimed | collect | null | 收证回执（Job 清理：收证后即清）+ 全集群无 andops Job 探针 | null | null | null |
| job-unit-cli | job | andops-unit-cli-d9d4181d | ephemeral | machine | admit | reclaimed | collect | null | 同上 | null | null | null |
| job-systest-aindops | job | andops-systest-aindops-d9d4181d | ephemeral | machine | admit | reclaimed | collect | null | 同上 | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261211-203005/evidence/ | durable | repo | admit | kept | collect | null | summary.json ×4（unit×2 / systest / e2e）+ runs/ 原始件 ×2 目，21 件 blob 相等回传 | null | null | null |
| t2-tree | target-worktree | ~/.aindops/worktrees/andops/master-t2-20261211-203005 | ephemeral | machine | admit | reclaimed | reclaim | null | t2-tree 行终态推进（§4.3，T2 追加）：safety-redlines §三通道 2——22 件取证全 blob-reachable（见下方取证清单）→ 白名单 `git clean -fd -- dev-notes/governance/20261211-203005` → `git worktree remove` rc=0（无 `--force`）→ 终态核查（worktree 注册 grep=0 / 目录 grep=0） | null | null | null |

- 零合并轮：`gate` 未过 → 对象停该对象（closeout-orchestration §一失败处置），merge / archive / reclaim / handoff 前置全不满足，无终态动作可执行；两行 `active` = 在途迭代（feature-branch A 表 close_disposition「abandon（经授权，未合并且在途）」的未合并在途态），交回 `aind-feature-qualify` 重验后重新 `gate`。本轮无 host 对象纳入（执行入口会话 = 本会话，自不归档；feature worktree 归属会话未纳入本轮处置面）。
- T2 行（t2-tree / ns-master / job×3 / t2-evidence）：T2 期间创建与消费的对象。ns 与 Job 经入口动词终态（`recycle` / 收证即清）；t2-tree 待证据 blob 入 master 后按 safety-redlines §三**通道 2**（blob-reachable 取证落报告 → 白名单 `git clean -fd` → `worktree remove`，全程无 `--force`）移除，终态见本节追加行；t2-evidence 随本笔 T2 证据提交入 durable master（`kept`）。残留 `aindops-feature-*` ns ×4 属其他在途迭代派生物，非本轮对象（不处理）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| feature/add-project-audit-system | 2026.12.11-add-project-audit-system | add-project-audit-system | 缺表态段 → unit/systest/e2e 全 needed | 测试计划缺失（无机器读表态段）+ 三件套结构不符（R/D/T 缺骨架小节）+ 三件套互引断裂 + unit/systest/e2e 证据缺失（指纹 3be065a，test-reports 不存在）+ 静态检查 7 项无证据 + 迭代解析失败（页脚缺 `**分支**` / `**change 清单**` 身份锚） |

- 原因来源 = 引擎判定结果 + AI 语义判定；git 状态类（分支未推送）不列于此（integration-standards §十），由 qualify 固化链自愈。

**reverify 重验指引（引擎块原样透传，回 `aind-feature-qualify` 重验的交接基座）**：

```json
{
  "expected_fingerprint": "3be065a23bf95d15992ad4b6952b69708168edae2f49a843d957f80bf1d048e4",
  "needed_layers": {
    "unit": ["aindops", "cli"],
    "systest": ["aindops"],
    "e2e": null
  },
  "machine_pointer": "115",
  "master_ahead_commits": 0
}
```

## 内容面审计

> 按迭代页脚 `**内容面**`（缺省 `code`）调用对应审计 skill 的结论；`code` 面无需填本表。

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|

- 迭代页脚无 `**内容面**` 声明 → 缺省 `code` → 无独立审计面（closeout-orchestration §三），本轮机器判定按「不适用（无 audit 面）」记，不填表。

## 异常

| 停止点 | 原因 |
|--------|------|
| （无） | 本轮无目标塌停止点；门禁未过为记账 + 继续（integration-standards §九） |

## 图例

- 短把手：M = D:\code\andops（master worktree 完整路径只在图例出现一次）。

### 附录：T2 树回收取证清单（safety-redlines §三通道 2，path | blob | proof）

> 取证时刻：2026-12-11 20:5x（目标机 fetch 至 origin/master=f0d1b1e3 后）；22 件 = 21 件未跟踪证据件 + 1 件跟踪文件（report.md，T1 骨架随 1b56734c 已入库）；proof 全部 `blob-reachable`（blob 在 `git rev-list --objects --all` 可达集内）。

```text
dev-notes/governance/20261211-203005/report.md | e141c1defff6c5cb3fd9f0cb1f34c9a06615ee68 | blob-reachable
dev-notes/governance/20261211-203005/evidence/systest/aindops/report.md | 99535dc549de02d27a4a3f9ff8e112e7a87340d8 | blob-reachable
dev-notes/governance/20261211-203005/evidence/systest/aindops/summary.json | 57ea63c78a5a7a462a561d15cf19f1f5d5f5d14b | blob-reachable
dev-notes/governance/20261211-203005/evidence/systest/aindops/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/aindops/report.md | e7b786f06607d6e18c5efe411bd7c6200b15c25a | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/aindops/summary.json | ef7f832fd577a99aca03db028b42e2562782265e | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/aindops/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/cli/report.md | 5badae35928454d50651ab5e32d41e8aedde9426 | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/cli/summary.json | 47fcf5f7ea8a843cdac9e1e644d758eb03188e79 | blob-reachable
dev-notes/governance/20261211-203005/evidence/unit/cli/.handle | e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203322-d9d4181/unit/aindops/junit.xml | e2e01dd9b924b93e9356d68176495253eddb94f8 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203322-d9d4181/unit/aindops/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203322-d9d4181/unit/aindops/summary.json | ef7f832fd577a99aca03db028b42e2562782265e | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203328-d9d4181/unit/cli/junit.xml | 61d1822b32005a6636d5acaf1e43cabc18141245 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203328-d9d4181/unit/cli/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203328-d9d4181/unit/cli/summary.json | 47fcf5f7ea8a843cdac9e1e644d758eb03188e79 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203404-d9d4181/systest/aindops/rc.txt | 178421975c6f5cf5a63972cb8b02f02f7e1d1c57 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203404-d9d4181/systest/aindops/suites.rc | ca05ade03c99fb006de92ca658b0682cac21e493 | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203404-d9d4181/systest/aindops/summary.json | 57ea63c78a5a7a462a561d15cf19f1f5d5f5d14b | blob-reachable
dev-notes/governance/20261211-203005/evidence/runs/20261211-203723-d9d4181/e2e/summary.json | 6e5553280b320eb137c6cac09f469a0d8657bf6a | blob-reachable
dev-notes/governance/20261211-203005/evidence/e2e/report.md | 680708fe863d8f5cc95dc298953c24efd3e662e8 | blob-reachable
dev-notes/governance/20261211-203005/evidence/e2e/summary.json | 6e5553280b320eb137c6cac09f469a0d8657bf6a | blob-reachable
```
