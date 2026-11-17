# 集成收口报告 20261117-084535

- 时间：2026-11-17 09:12:00
- 应用：andops（DSH 装配面，`project_id_source=dsh`）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点 + 动作小节 + 节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.1（`skills/and-feature-admit/references/integration-standards.md`）

## 要点（先看这里）

- 本轮合并 1 个分支（`feature/governance-trust`），承载 3 个 change；未合并 0 个。
- 归档 3 个 change；台账关闭 4（F-28 / F-52 / F-69 / F-64）、更新 3（F-38 / F-42 / F-65）、新增 3（F-78 / F-79 / F-80）；T1 结构 + 骨架已提交并推送，集成验证待 T2。
- 需要你处理 / 异常：目标机与本机两条工作树已回收（判据① 生成物例外首次在真实载体上实跑）；无未收敛项；master 有 2 项既有未跟踪物（他轮废弃报告 + CLI 生成锁），按「非本次产物」保持未跟踪。
- 集成验证（T2 追加）：三层全跑全 pass（unit 513 + cli 115/2 skip、systest 29、e2e 1 例含 entry-contract 全动词演练），指纹 `fc65f6f7` = `4b6c0fff` 树；无失败、无 `not_executed`；证据 18 文件回传入库；目标机 ns / Job / 隔离树 / 一次性域均已回收。

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/governance-trust | 2026.11.16-governance-trust | fix-governance-dataplane-failopen / close-target-worktree-reclaim / add-governance-trust-triad | unit=needed；systest=not_needed（理由非空）；e2e=not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, ec036190e851b89dcad226ced1cf76abe6e4f886，形态 ok) | qualify 已推 origin（1eb456b0，与本分支同点） |

- 门禁判定（准入时刻、`--dir` = 待判 feature worktree）：`worktree_merge_check.py --dir <feature worktree> --branch feature/governance-trust --iteration 2026.11.16-governance-trust` → `allowed=true`、`reasons=[]`、`notes=[]`；`per_layer` unit=pass / systest=skipped / e2e=skipped；`per_check` shell-syntax=pass；`docs_triad` 四项全 `ok`；`iteration_binding.status=ok`（携带集 3 条 ↔ 迭代 `**change 清单**` 3 条双向一致，orphans / undeclared 均空）；`pure_doc.review=not_declared`（非纯文档迭代，豁免不适用）；`evidence_source` = unit/andops 与 unit/cli 均命中本迭代目录。
- 任务完整性只报数：`--completeness-only` 逐 change 输出 complete——`fix-governance-dataplane-failopen` 12/12、`close-target-worktree-reclaim` 11/11、`add-governance-trust-triad` 6/6，0 条未完成，无需人判。
- G3 证据兑现（计划承诺 → 证据）：unit 两被测单位 `status=pass`、`carrier=shared-runner`（与 `deploy/project.yaml` 的 `test_units` 声明一致）、`code_fingerprint=037d5b02…` 与准入时刻现算树指纹一致（andops 513/513、cli 117 例 / 115 passed / 2 skipped / 0 failed，skip 理由为真实文本「仅 Windows：需真实卷/盘符 API」）；static `shell-syntax` rc=0；systest / e2e 按计划 `not_needed`（零工作负载项目、未触及 `deploy/` 与入口动词）显式豁免，不计证据义务、不记 `not_executed`。
- 语义判定（`and-feature-assess`，机械 findings + 语义 findings 6 项全 pass）→ `recommended_disposition=allow`；叠加安全红线（入口 = master worktree、无未过门禁对象、无可逆动作前置）后本 skill 计算 `allowed=true`。

| gate | status | 来源 | 理由 |
|------|--------|------|------|
| 机械面（引擎字段） | pass | `worktree_merge_check.py` 输出 | `allowed=true`；`docs_triad` 四值 ok；`iteration_binding` ok；`task_completeness` 三条 complete |
| triad_chain | pass | `dev-notes/feature/2026.11.16-governance-trust/test-plan.md` R↔判据映射表 | R-1…R-10 → design D1…D10 → unit 层通过标准全覆盖 |
| evidence_shape | pass | `test-reports/latest/unit/{andops,cli}/summary.json` + `latest/checks/shell-syntax.json` | status / carrier / 指纹 / 计数与声明一致；skip 带真实理由 |
| task_judgment | pass | 同「任务完整性」行 | 三条 change 全部 complete，无需人判 |
| content_face | pass | 本报告「内容面审计」 | mixed 面：design 实跑（3 条存量不合规落 F-41，本轮内容关全通过）；norm / article 未命中；code 无审计面 |
| waiver | pass | `test-plan.md` test-stances 段 | systest / e2e `not_needed` 各带非空理由，未与 `not_executed` 混用 |
| machine_pinning_judgment | pass | `worktree_merge_check.py` `machine_pinning` | `items=[]`、`exempted_changes=[]` |

- `machine_pinning` 摘要（advisory）：`items=[]`（0 条 dated）、`exempted_changes=[]`；条目 ≠ 违规，未进「未合并（原因）」区。
- 合并前置：`worktree_merge_form.py` precheck `verdict=pending`（退出 0，before=`c719eed9`、feature=`1eb456b0`）；合并后 `verdict=ok mode=postmerge`，`merge_sha=ec036190e851b89dcad226ced1cf76abe6e4f886`（两父 = c719eed9 / 1eb456b0）；归档时以 feature 尖端 SHA 复跑历史形态判定 → `already_merged`（同 merge_sha），非 `bypassed`。
- 本分支之外的在途分支不在本轮对象：`feature/closeout-refactor` 与 `dsh-bf4c3105-6c56` 相对 master 无领先提交（工作树脏而未固化，归 `and-feature-qualify`）；`redefine-product-theme` 与 master 同点。均不是「已准出、已推送」的待合并对象。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.16-governance-trust | 全覆盖（R-1…R-10 → D1…D10 → unit 层通过标准） | 对齐 | test-plan「R ↔ 判据映射」逐行覆盖 R-1…R-10；design 决策摘要与三条 change 的 design 决策一一对应（数据面三态 / 会话归属 / 判据① 例外 / 乙档可还原 / 演练判据）；unit 通过标准给出可判定命令与守卫清单（systest / e2e 豁免带理由） |

- 准入时刻重判（防准出后删文档的窗口）：本判定读合并前 feature 尖端 1eb456b0 的三件套实文（`requirements.md:8-20` / `design.md:20-38` / `test-plan.md:29-49`），与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-governance-dataplane-failopen | 过(unit=needed；systest/e2e=not_needed) | 已归档（12/12） | 不适用（本仓不设 specs，`skip_specs: true`） | 是（T1） |
| close-target-worktree-reclaim | 过(unit=needed；systest/e2e=not_needed) | 已归档（11/11） | 不适用（`skip_specs: true`） | 是（T1） |
| add-governance-trust-triad | 过(unit=needed；systest/e2e=not_needed) | 已归档（6/6） | 不适用（`skip_specs: true`） | 是（T1） |

- 归档资格合并后复判：三条 change 的关联分支 `feature/governance-trust` 当前已合并 master（本轮 merge ec036190）；archived 后 `openspec list` = 「No active changes found」。
- `openspec validate --all` = 3 passed / 0 failed；`openspec archive <change> --yes` 逐条退出 0，产物落 `openspec/changes/archive/2026-11-17-<name>/`；`fix-governance-dataplane-failopen` 归档时 openspec 报一条非阻断告警（proposal Why 段超 1000 字符）。
- 归档前台账复核：本轮 change 不派发既有台账项；入库台账变更 = 关闭 F-28 / F-52 / F-69（`fix-governance-dataplane-failopen`）、关闭 F-64（`close-target-worktree-reclaim`）——各带落点与 merge ec036190；更新 F-38（余项 = 9.2 演练 + 真实删除逐对象授权）、F-42（本轮 design 面实跑留痕）、F-65（承接载体落地 + 登记执行触发点）；新增 F-78（分支命名幽灵 change）、F-79（迭代 `lifecycle.json` 不在指纹排除面）、F-80（判据① 例外的 gitignore 覆盖口径）。
- F-65 执行触发点（本轮登记）：下一轮 `and-feature-discard` 按 `discard-standards.md` §九 跑一轮通道分流演练（对象按通道 1 / 2 / 3 各 ≥1），证据落该轮治理报告；9.2 活锁断开演练与真实删除逐对象授权并入 F-38 复核项。该轮此前 13 条门槛项**不计为已实现**。
- `check_issue_ledger.py` rc=0；`check_lifecycle_object_list.py` rc=0（A=26 / B=24 / 4 个实例文件）；`check_demand_backlog.py` rc=0。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: governance-trust 收口（3 change 归档 + 台账关闭 4 / 新增 3）` | 成功 | T1 结构提交：合并 + 归档产物 + 迭代 C 表 + 台账随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261117-084535` | 成功 | T1 报告骨架提交：本报告 + design 面审计结论随此提交入库，T2 只填空 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261117-084535` | 成功 | T2 证据提交：`evidence/` 18 文件 + 报告填空（四行 + 追加段）+ C 表追加 7 行（21 → 28）随此提交入库并推送 |

- 收口判定：提交范围 = 本次运行产物（合并 + 归档产物、迭代 `lifecycle.json`、台账变更、报告骨架）；`[禁止]` 裸 `git add -A`，逐路径 add。两项既有未跟踪物不属本次产物：`dev-notes/governance/20261116-214000/report.md`（他轮废弃报告，结果节未回写，F-74 在册）、`norms/business/.andops-norms.json`（`andops-cli` 生成锁，F-49 在册）——保持未跟踪，去向见「异常」。
- 发布：收口前 master 已含 3 条本地提交（ahead 3），合并 + T1 两次提交后领先 origin/master → 已 `push origin master`（提交与发布解耦判定，`integration-standards.md` §七）。
- 两段提交：T1（结构 + 骨架，本节前两行）；T2（集成验证证据 + 报告填实 + C 表追加，本节第三行）已提交并推送——T2 只填空与追加，未改写 T1 已记录的判定。
- 发布能力：`and-version-release` 为占位未实现，且本仓无版本计划 → `release` 动作 `not_applicable`，不阻塞收口。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | 隔离树 `master-t2-20261117-084535` @ `4b6c0fff`（origin/master，detached）→ `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零工作负载零镜像产出）→ `up` 幂等建 ns `andops-master`；`warm` 钩子入口未暴露（`--help` 无该动词），记「不适用」 |
| unit | 已执行 | andops 513/513 pass；cli 115 pass + 2 skip / 0 failed（skip 带真实理由）；载体 `shared-runner`；指纹 `fc65f6f7`；`evidence/unit/{andops,cli}/summary.json`（异步提交 → `wait --job` → `test --collect` 收证） |
| integration（系统内） | 已执行 | systest andops 29/29 pass；载体 `shared-runner`；指纹 `fc65f6f7`；`evidence/systest/andops/summary.json` |
| e2e | 已执行 | pass（套件级 1 例；演练步 build / up / check / smoke / recycle×2 / entry-contract 全过，rc=0；指纹 `fc65f6f7`）；`evidence/e2e/summary.json` |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行（镜像从推送的代码构建），按 `delivery` 档三层全跑（`integration-standards.md` §八）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。
- 环境层适用性：`<声明面根>/andops.yaml` 的 `env: "auto"` → 按下文执行，无 `skip` 声明。
- **T2 执行事实（追加）**：在**独立 detached 隔离树** `~/.andops/worktrees/andops/master-t2-20261117-084535` @ `4b6c0fff`（= 本轮已推送的 origin/master，非共享 master worktree）内执行；偏序 `check → unit → build → up → systest → e2e`（`unit` 先于构建，`verification-pipeline.md` §一）；一轮一个证据目录——全部入口调用（`test --async` / `wait --job` / `test --collect` / `build` / `up` / `e2e`）经同一显式 `EV_ROOT=/root/.andops/tmp/andops/admit-20261117-084535/evidence` + `EV_LATEST=.` 驱动，四份 `summary.json` 指纹同为 `fc65f6f7`（= `4b6c0fff` 树）。长动作全异步（`--async` 取句柄 → `wait --job` burst 轮询 → `test --collect` 收证），判定只读 `summary.json`，未以 `wait` 退出码作结论。
- **过程偏差（追加，不改写 T1 判定）**：`wait` 首轮漏传 `--branch master`，入口按 detached HEAD 派生 ns `andops-detached-4b6c0fff` 并报「句柄不在预期 ns」；补 `--branch` 后复核 Job 确在 `andops-master`、`wait` 返回 `complete/rc=0`。该次未产生证据（未 `collect`），不影响本节四行结果。另 `wait` 不接受 `--env`（用法面只收 `--job` / `--branch` / `--max-wait` / `--timeout` / `--json`），按错误提示去掉。
- **T2 证据回传（追加）**：目标机 `evidence/` 18 文件（`unit/{andops,cli}/{summary.json,report.md}`、`systest/andops/{summary.json,report.md}`、`e2e/{summary.json,report.md}` + `runs/` 4 批次原始件：unit×2 / systest / e2e）经 scp 回传入库至 `dev-notes/governance/20261117-084535/evidence/`；三项验收——① 文件名集合相等（18/18）、② 逐件 sha256 相等（18/18 全等，例 `unit/andops/summary.json` `afc83009…`、`e2e/summary.json` `fc2c5f08…`）、③ 目标机隔离树 `git status --porcelain -uall` = 0 行。目标机一次性域 `~/.andops/tmp/andops/admit-20261117-084535/` 用后即清（`TMP_GONE`）。
- **T2 回收（追加）**：隔离树按 `safety-redlines.md` §三 处置——无未跟踪 / 无修改件，忽略件 8 目录 327 件（`cli/node_modules` 248 / `__pycache__` 7 目录 75 / `.pytest_cache` 4）全为工具生成、无人工改动，报告列明后 `git worktree remove` rc=0（无 `--force`），注册 0 + `DIR_GONE`；本分支 ns 经入口回收（`recycle --env test --branch feature/governance-trust --json`：已回收=1 / 已不存在=0 / 不应删=0 / 删除失败=0，复核消失）；`andops-master` ns 由 e2e 演练 recycle ×2 自闭环、T2 末复跑命中「已不存在」，`kubectl` 复核无 andops ns / Job / pod。
- **T2 证据门禁复跑（追加，F-44）**：T2 证据提交**之前**在 master worktree 复跑 —— `check_issue_ledger.py` rc=0、`check_norms.py .` rc=0（errors=0 / warnings=0，按 F-63 的正确形态 `<仓库根>` 而非字面 `norms`）、`check_lifecycle_object_list.py` rc=0；时刻 2026-11-17 09:14:20。
- **T2 豁免（追加）**：无跳层——按 `delivery` 档三层全跑（unit / systest / e2e），不继承 feature 计划对 systest / e2e 的 `not_needed`（`integration-standards.md` §3.1）；本节无「T2 豁免」行。

### T2 豁免（独立人工确认）

> 计划表态只豁免**证据义务**（T1 / G3 消费），**不是** T2 集成覆盖；T2 跳层 [必须] 在此逐层记独立确认，[禁止] 继承计划 `not_needed`。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （无，按 delivery 三层全跑） | — | — | — |

### T2 证据门禁

> T2 证据入库前复跑门禁（`../and-feature-admit/references/integration-standards.md` §8.3）；任一无红才可提交，[禁止] 把红树证据入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-11-17 09:14:20，`[issue-ledger] OK` |
| `check_norms.py` | rc=0 | 2026-11-17 09:14:20，`check_norms.py <仓库根>`：errors=0 / warnings=0（按 F-63 正确形态） |
| `check_lifecycle_object_list.py` | rc=0 | 2026-11-17 09:14:20，A=26 / B=24 / 28 实例对象 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.16-governance-trust/lifecycle.json`（21 对象，checker rc=0）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| source-1 | source | /root/.andops/worktrees/andops/feature/governance-trust | ephemeral | repo | admit | promoted | promote | null | 内容随 merge ec036190 入 master（--no-ff，两父 c719eed9 / 1eb456b0） | null | null | null |
| local-worktree-1 | local-worktree | D:/code/andops/.agents/worktrees/governance-trust | ephemeral | repo | admit | reclaimed | reclaim | null | `git worktree remove` rc=0（无 `--force`）；注册 0；DIR_GONE；忽略件 5 目录 76 件工具生成缓存（判据① 例外）；所属会话不存在 | null | null | null |
| feature-branch-1 | feature-branch | feature/governance-trust | ephemeral | repo | admit | reclaimed | reclaim | null | `--unset-upstream` 去误拒 → `branch -d`（was 1eb456b0）rc=0；无 `-D` | null | null | null |
| commit-1 | commit | f09f70cf56c82deb524d85af326402284fc11434 | ephemeral | repo | admit | promoted | merge | null | merge_sha ec036190（postmerge ok） | null | null | null |
| remote-ref-1 | remote-ref | origin/feature/governance-trust | ephemeral | repo | admit | reclaimed | reclaim | null | `push origin --delete` → [deleted]；`ls-remote` 空；删除尖端 SHA 1eb456b0b9065f8a1568dfa105292f206cab2b8a | null | null | null |
| target-worktree-1 | target-worktree | /root/.andops/worktrees/andops/feature/governance-trust | ephemeral | machine | admit | reclaimed | reclaim | null | ssh 直驱 `git worktree remove` rc=0；注册 0；DIR_GONE；忽略件 8 目录 327 件工具生成缓存（判据① 例外） | null | null | null |
| k8s-ns-1 | k8s-ns | andops-feature-governance-trust | ephemeral | machine | admit | pending-reclaim | test | reclaim | 入口 `recycle --env test --branch feature/governance-trust` 待 T2 阶段执行 | null | null | null |
| job-1 | job | andops-static-shell-syntax-9b79500d | ephemeral | machine | qualify | reclaimed | collect | null | `test --collect` 收证后即清 | null | null | null |
| job-2 | job | andops-unit-andops-9b79500d | ephemeral | machine | qualify | reclaimed | collect | null | `test --collect` 收证后即清 | null | null | null |
| job-3 | job | andops-unit-cli-9b79500d | ephemeral | machine | qualify | reclaimed | collect | null | `test --collect` 收证后即清 | null | null | null |
| test-evidence-1 | test-evidence | dev-notes/feature/2026.11.16-governance-trust/test-reports/ | durable | repo | admit | promoted | promote | null | latest + runs 闭集随 merge ec036190 入 master（指纹 037d5b02） | null | null | null |
| iteration-docs-1 | iteration-docs | dev-notes/feature/2026.11.16-governance-trust/ | durable | repo | admit | promoted | promote | null | 三件套 + lifecycle.json + 证据面随 merge 入 master | null | null | null |
| report-1 | report | dev-notes/feature/2026.11.16-governance-trust/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | null | 验证报告 + consistency-report 随 merge 入 master | null | null | null |
| active-change-1 | active-change | fix-governance-dataplane-failopen | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-17-fix-governance-dataplane-failopen/` | null | null | null |
| active-change-2 | active-change | close-target-worktree-reclaim | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-17-close-target-worktree-reclaim/` | null | null | null |
| active-change-3 | active-change | add-governance-trust-triad | ephemeral | repo | admit | archived | archive | null | `openspec/changes/archive/2026-11-17-add-governance-trust-triad/` | null | null | null |
| master-commit | master-commit | ec036190e851b89dcad226ced1cf76abe6e4f886 | durable | repo | admit | created | merge | null | before c719eed9 / feature 1eb456b0；`--no-ff`；release 不适用 | null | no version plan | policy |
| archived-change-1 | archived-change | 2026-11-17-add-governance-trust-triad | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| archived-change-2 | archived-change | 2026-11-17-close-target-worktree-reclaim | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| archived-change-3 | archived-change | 2026-11-17-fix-governance-dataplane-failopen | durable | repo | admit | created | archive | null | 随 T1 结构提交入库 | null | null | null |
| report-admit | report | dev-notes/governance/20261117-084535/report.md | durable | repo | admit | created | report | null | T1 骨架提交；T2 只填空与追加 | null | null | null |
| t2-worktree | target-worktree | /root/.andops/worktrees/andops/master-t2-20261117-084535 | ephemeral | machine | admit | reclaimed | reclaim | null | `git worktree add --detach` @ 4b6c0fff；T2 后 `git worktree remove` rc=0（无 `--force`）；注册 0 + DIR_GONE；忽略件 8 目录 327 件工具生成（判据① 例外） | null | null | null |
| job-t2-unit-andops | job | andops-unit-andops-fc65f6f7 | ephemeral | machine | admit | reclaimed | collect | null | `--async` → `wait --job` → `test --collect`：status=pass（513/513）；收证即清 | null | null | null |
| job-t2-unit-cli | job | andops-unit-cli-fc65f6f7 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（117 例 / 115 passed / 2 skip 带真实理由）；收证即清 | null | null | null |
| job-t2-systest | job | andops-systest-andops-fc65f6f7 | ephemeral | machine | admit | reclaimed | collect | null | status=pass（29/29，1 worker）；收证即清 | null | null | null |
| k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | null | `up` 幂等建 ns → e2e 演练 recycle ×2 自闭环；T2 末复跑 recycle 命中「已不存在」；`kubectl` 无该 ns | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261117-084535/evidence/ | durable | repo | admit | promoted | promote | null | scp 回传 18 文件；文件名集合相等 + 逐件 sha256 相等（18/18）；T2 证据提交入库 | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | null | 零工作负载项目：build 零镜像产出，镜像判据候选空集（免采快照） | null | 候选空集（零工作负载） | policy |

- 回收分档（`reclaim-contract.md` §一 三档授权）：本轮两条工作树（目标机 / 本机）均为**生命终点主回收**，经通道 1（内容可由 git 还原）+ 判据① 生成物例外（工具生成忽略件 327 / 76 件）到达终态；远端分支与本地分支同为主回收。无对象进入 `discard` 候选面，无未收敛项。
- **T2 追加（7 行，21 → 28）**：`k8s-ns-1` 推进为 `reclaimed`（入口 recycle 四态 1/0/0/0）；新增 T2 隔离树、3 个测试 Job、`andops-master` ns、回传证据、镜像 tag（`not_applicable`）各行；全部由同一 `lifecycle.json` 同步维护，`check_lifecycle_object_list.py` rc=0。
- 会话（`host` 对象）：本轮无归属会话——准入时刻盘点 `correlations.worktree_to_session` 只映射 master 目录，`feature/governance-trust` 工作树无会话记录 → `handoff` / `archive-session` 记「无会话（not_applicable）」；本地工作树删除前置「会话已归档或不存在」因此满足。
- 判据① 例外取证（逐目录列明）：目标机 `cli/node_modules` 248 件、`__pycache__` 7 目录 75 件、`.pytest_cache` 4 件；本机 `.pytest_cache` 5 件、`__pycache__` 4 目录 69 件（`.pytest_cache` 的忽略由 pytest 自写嵌套 `.gitignore` 覆盖，口径新缺口见 F-80）。全部目录内 `git ls-files` = 0（无受跟踪文件）。
- ns + 镜像 tag 回收归**标准入口**（幂等、可重入），在 T2 阶段推送后以新入口执行（`recycle --env test --branch feature/governance-trust`），结果记「master 集成验证结果」追加段；本轮 `kubectl get jobs -A` 无 andops Job 残留。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | | | | |

- 本轮唯一待合并对象 `feature/governance-trust` 门禁通过并已合并。其余分支不构成待合并对象（见「合并门禁与合并」节尾说明）。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.16-governance-trust | mixed（design 面） | and-design-audit | 不合规 3 条（全为存量落点 / 类型归属问题，已落 F-41）；本轮 diff 未引入；三份文档「内容关」全通过 | 本报告「内容面审计」节 |

- 路由取值：迭代页脚 `**内容面**：mixed` → 准入时刻按**改动面**判定命中：`docs/architecture/contracts/reclaim.md` / `docs/architecture/lines/governance.md` / `docs/technical/shared-engine.md` 三份设计文档有内容改动 → design 面**实跑**（非复用准出侧报告）；`norms/` 未改（`git diff --name-only master...1eb456b0` 无 `norms/`）→ norm 面不命中，机械面 `check_norms.py` errors 0 / warnings 0；`articles/` 未改 → article 面不命中；code 面无独立审计面（`gate-rubric.md` 口径）。
- design 面结论明细：3 条不合规分别指 `reclaim.md`（契约投影落 `docs/architecture/contracts/`，类型不在 `AGENTS-docs.md` §1.2 枚举）、`governance.md`（线契约落 `docs/architecture/lines/`，同上）、`shared-engine.md`（技术方案平铺于 `docs/technical/`，未落 `<topic>/` 且缺 `README.md` 总览）；三条均为存量（F-41 在册），本轮未改落点 / 类型 / 章节结构。
- 本轮三份文档内容关全通过：新增行为判据 / 指针同步，目标锚可达（`reclaim-contract.md:19` 乙档口径、`safety-redlines.md` §三 判据①、`discard-standards.md` §九 均存在）；语言与格式符合 `AGENTS-writing.md`。
- 追加观察（非 norms 条款、不计不合规）：`governance.md` 新增指针未带文件路径（`reclaim.md` 同类指针带全路径）；`shared-engine.md` 版本 2.0→2.1 而「最后更新」仍 2026-11-13——属项目文档纪律（`docs/README.md` §5），记入「异常 / 去向」由文档体系轮次承接。

## 异常

| 停止点 | 原因 |
|--------|------|
| （记账，非停止）既有未跟踪物不纳入提交 | `dev-notes/governance/20261116-214000/report.md`（他轮 `and-feature-discard` 报告，结果节仍为 `<!--RESULTS-->`，F-74 在册）与 `norms/business/.andops-norms.json`（`andops-cli` 生成锁，F-49 在册）不属本次运行产物 → 保持未跟踪；去向 = 下一次 `and-feature-discard` 回写结果 / 本地环境治理。 |
| （记账，非停止）目标机历史残留（存量） | 目标机 `git worktree list` 仍有 23 条历史条目（`feature/*` 与 `master-t2-*` 游离树）与 `~/.andops/tmp/andops/` 历史作业域。属**存量载体残留**，归 `and-env-tidy` 只读出清单 → `and-feature-discard` 乙档 / 通道 3；本轮只处理本分支对象（`reclaim-contract.md` §四.4「本轮 / 存量」分界）。 |
| （记账，非停止）design 面存量不合规 | 3 条落点 / 类型归属问题（F-41）不在本轮 change 范围，未修；本轮仅保证新增内容合规并留痕。 |
| （记账，非停止）`governance.md` 指针路径与 `shared-engine.md` 页脚日期 | 非 norms 条款（项目文档纪律 `docs/README.md` §5）；本轮不改收口范围外文档，记观察并交文档体系轮次。 |
| （T2 追加·更正）目标机存量工作树计数 | T1 行写「23 条历史条目」；T2 末实测 = 22 棵非 master 历史工作树（另含共享 `master` 树 1 条与 bare 主仓 1 条，`git worktree list` 共 24 行）。差值来自本轮生命终点回收的两棵树（本分支树 + T2 隔离树）已不在其列——属计数口径更正，**不改存量结论**（存量仍归 `and-env-tidy` 只读出清单 → `and-feature-discard`）。 |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）。
