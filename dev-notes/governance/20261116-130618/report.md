# 集成收口报告 20261116-130618

- 时间：2026-11-16 13:06:18
- 应用：andops（DSH 装配面，project_id_source=dsh）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.0（skills/and-feature-admit/references/integration-standards.md）

## 要点（先看这里）

- 本轮合并 1 个分支（feature/wire-session-ops，change wire-session-ops）；未合并 0 个
- 归档 1 个 change；生命周期对象 19 行全部到达终态（会话已由 admit 经 `archive_session` 直驱归档，本地工作树与本地分支已删）
- 收口提交 / 发布：T1 结构 + 骨架已提交并推送，集成验证待 T2
- 需要你处理 / 异常：无阻塞（4 条可记账项见「异常」）
- 集成验证（T2 追加）：三层全跑全 pass（unit 464+115 / systest 29 / e2e），指纹 fa6f8a7c = c92f5453 树；无失败、无 `not_executed`

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/wire-session-ops | 2026.11.16-wire-session-ops | wire-session-ops | unit=needed；systest/e2e=not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, 6ac3b12e2e26d6cb4f09d8ce32feb633e8796889，形态 ok) | T1 结构提交推送成功 |

- 门禁判定：`worktree_merge_check.py --dir <feature worktree> --branch feature/wire-session-ops --change wire-session-ops` → `allowed=true`、`reasons=[]`、`notes=[]`；`per_layer` unit=pass / systest=skipped / e2e=skipped；`per_check` shell-syntax=pass；`task_completeness` 15/15（无未完成任务）；`docs_triad` 全 ok；`iteration_binding` ok（携带集 [wire-session-ops] 与迭代 `**change 清单**` 双向一致）；`pure_doc.review=not_declared`（非纯文档迭代，豁免不适用）；`evidence_source` = unit/andops + unit/cli 均命中本迭代。
- 语义判定（and-feature-assess）：机械 findings 空 + 语义 findings 6 项全 pass（triad_chain / evidence_shape / task_judgment / content_face / waiver / machine_pinning_judgment）→ `recommended_disposition=allow`；流程叠加安全红线后 `allowed` 成立。
- `machine_pinning` 摘要（advisory）：`items=0` 条、`dated` 分布为空、`exempted_changes=[]`——条目为空集即无语义判定对象，非违规。
- 合并前置：`worktree_merge_form.py` precheck `verdict=pending`（退出 0，before=729c379e、feature=1dbcd92f）；合并后 `verdict=ok mode=postmerge`，merge_sha=6ac3b12e2e26d6cb4f09d8ce32feb633e8796889（两父 = 729c379e / 1dbcd92f）。
- 推送列指 master 收口推送；feature 分支推送由 qualify 完成（合并前 origin 已同步至 1dbcd92f）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.16-wire-session-ops | 全覆盖 | 对齐 | R-1..R-6 逐条有决策承接（R-1→D1/D2、R-2→D3/D6、R-3→D5、R-4→D2/D4、R-5→D3/D6+契约 checker、R-6→D1 回退+既有套件回归），unit 通过标准（12 条 `test_session_ops_wiring.py` 断言 + 既有套件 + 4 个 checker）逐条可判定（test-plan.md:31-33）；systest / e2e 显式豁免且理由非空，与 diff 面一致（仅触 skills/ docs/ dev-notes/ openspec/） |

- 准入时刻重判（防准出后删文档窗口）：本判定读合并前 feature 尖端 1dbcd92f 的三件套实文，与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| wire-session-ops | 过(unit=needed；systest/e2e=not_needed) | 已归档 | 不适用（本仓不设 specs，`AGENTS.md` §六.9；`skip_specs: true`，delta 随归档目录承载） | 是（T1） |

- 归档资格合并后复判：关联分支已合并（本轮 merge 6ac3b12e）；tasks 15/15（无未完成任务）；`openspec list` 报 `✓ Complete`；归档前以 feature 尖端跑 `worktree_merge_form.py --feature 1dbcd92f` → `already_merged`（有合并提交，非 bypassed）。
- 执行 `openspec archive wire-session-ops --yes` → `openspec/changes/archive/2026-11-16-wire-session-ops/`，退出 0，无警告。
- 归档前台账复核：本 change 派发项 D-07 已随本轮关闭（`dev-notes/backlog.md` 索引段「已交付」，依据 = wire-session-ops + merge 6ac3b12e + 本报告）；F-51 按 tasks.md 声明**不随本 change 关闭**，仍为 `待修`；`check_demand_backlog.py` / `check_issue_ledger.py` 均 rc=0。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: wire-session-ops 收口（归档 1 change）` | 成功 | T1 结构提交：归档产物 + lifecycle.json（C 表）+ 台账（D-07 关闭）随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261116-130618` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只填空与追加 |
| M | `docs(admit): T2 集成验证证据与报告填实 20261116-130618` | 成功 | T2 证据提交：`evidence/` 21 文件 + 报告填实（四行 + 追加段）+ C 表追加 6 行 |
| M | `docs(admit): T2 报告更正（C 表行数与宿主记录精确化）` | 成功 | T2 追加更正行（不改写 T1 判定，按 §六 T2 追加语义） |

- 收口判定：提交范围 = 本次运行产物（归档产物、C 表、D-07 关闭、报告骨架）+ 滞留证据类产物清偿（`dev-notes/issues.md` 的 F-55..F-58 四行，属 `and-workitem-ledger` 证据类产物、产出会话漏交，本轮清偿并在此声明）+ 已提交未推送的存量证据类提交（729c379e 在途盘点报告，随 T1 推送发布）；`norms/business/.andops-norms.json`（生成物，F-49 已登记）不属本次产物、不纳入，保持未跟踪。
- 发布：收口前 master 已领先 `origin/master` 1（729c379e），T1 两次提交后仍领先 → 已 `push origin master`（提交与发布解耦判定，`integration-standards.md` §六）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | master worktree 更新至 c92f5453（ff）→ `check --json` = `{"overall":"pass"}` → `build` 幂等成功（零工作负载零镜像产出）→ `up` 幂等创建 ns `andops-master`；`warm` 钩子入口未暴露，记「不适用」 |
| unit | 已执行 | andops 464/464 pass；cli 115 pass + 2 skip / 0 failed；载体 `shared-runner`；指纹 fa6f8a7c；`evidence/unit/{andops,cli}/summary.json` |
| integration（系统内） | 已执行 | systest andops 29/29 pass；载体 `shared-runner`；指纹 fa6f8a7c；`evidence/systest/andops/summary.json` |
| e2e | 已执行 | pass（演练步 build / up / check / smoke / recycle×2 / entry-contract 全过；指纹 fa6f8a7c）；`evidence/e2e/summary.json` |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（见 `integration-standards.md` §九）；失败**不阻断收口**，仅出报告驱动新迭代。T1 骨架四行固定 `未执行(待 T2)`，T2 验证后填空。
- **T2 执行事实（追加）**：一轮一个证据目录——全部入口调用（`test --async` / `wait` / `test --collect` / `build` / `up` / `e2e`）经同一显式 `EV_ROOT=/root/.andops/tmp/andops/admit-20261116-130618/evidence` + `EV_LATEST=.` 驱动，指纹 fa6f8a7c（= master c92f5453 树）四份证据同源；长动作全异步（`--async` 取句柄 → `wait --job` burst 轮询 → `test --collect --job` 收证），判定只读 `summary.json`，未以 `wait` 退出码作结论（4 个 Job 的 `wait` rc 均为 0，收证后 Job 即清）。
- **T2 证据回传（追加）**：目标机 `evidence/` 21 文件（含 `runs/` 4 run：unit×2 / systest / e2e）经 scp 回传入库至 `dev-notes/governance/20261116-130618/evidence/`，抽样 sha256 与目标机逐一相等（`unit/andops/summary.json` f44ae9c0…、`e2e/summary.json` 04f8db99…）；目标机一次性域 `~/.andops/tmp/andops/admit-20261116-130618/` 用后即清。e2e 演练末步已回收 `andops-master` ns（`recycle` 幂等 ×2），复核 `kubectl` 无 andops ns / Job 残留。
- **更正（T2 追加）**：「要点」第 2 条的「生命周期对象 19 行」为 T1 时点值；T2 追加集成验证阶段 6 行后 C 表为 25 行（`lifecycle.json` objects=25，checker rc=0）。另一处精确化：`local-worktree` 行「宿主记录无残留」的准确事实是——宿主会话记录仍带该 worktree 路径但已自行标注「（已不在磁盘）」，`worktree_inventory` 的 `orphan_records=0` / `unregistered_worktrees=0`（登记面无残留，无「记录待回收」状态）。

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行。`object_type` / `last_action` / `next_action` 引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。落盘 `dev-notes/feature/2026.11.16-wire-session-ops/lifecycle.json`（checker rc=0）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feat-commit | commit | 1dbcd92f55a4bd7ef9cc92f24de339277eb11a5e | ephemeral | repo | admit | promoted | merge | - | merge_sha 6ac3b12e（form postmerge ok） | null | null | null |
| master-commit | master-commit | 6ac3b12e2e26d6cb4f09d8ce32feb633e8796889 | durable | repo | admit | created | merge | release | before=729c379e；release 旁路（无版本计划 not_applicable） | null | null | null |
| remote-ref | remote-ref | origin/feature/wire-session-ops | ephemeral | repo | admit | reclaimed | reclaim | - | push --delete（[deleted]）；ls-remote 空；尖端 SHA 1dbcd92f | null | null | null |
| local-feature-branch | feature-branch | feature/wire-session-ops（本地半） | ephemeral | repo | admit | deleted | reclaim | - | `--unset-upstream` → `git branch -d`（was 1dbcd92f，无 -D） | null | null | null |
| local-worktree | local-worktree | D:\code\andops\.agents\worktrees\dsh-aff36d82-34e7 | ephemeral | repo | admit | deleted | reclaim | - | `git worktree remove` rc=0；注册移除 / 目录 GONE / 节点 GONE / 宿主记录无残留 | null | null | null |
| session | session | session-aff36d82-2484-49ee-8308-fde3149e0f9f | ephemeral | host | admit | archived | archive-session | - | `archive_session` 直驱（wait_cleanup_ms=30000）；cleanup=retained（分支始终保留） | null | null | null |
| active-change | active-change | wire-session-ops | ephemeral | repo | admit | archived | archive | - | openspec archive → archive/2026-11-16-wire-session-ops | null | null | null |
| archived-change | archived-change | 2026-11-16-wire-session-ops | durable | repo | admit | created | archive | - | openspec/changes/archive/2026-11-16-wire-session-ops/（T1 入库） | null | null | null |
| target-worktree | target-worktree | /root/.andops/worktrees/andops/feature/wire-session-ops | ephemeral | machine | admit | reclaimed | reclaim | - | ssh 直驱 `git worktree remove` rc=0（无 --force）；worktree list 无；DIR_GONE | null | null | null |
| k8s-ns | k8s-ns | andops-feature-wire-session-ops | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 recycle --env test --branch：已回收=1 已不存在=0 不应删=0 删除失败=0；kubectl 无 andops ns | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | - | 零工作负载，镜像候选空集免采快照 | null | 镜像候选空集（零工作负载） | policy |
| job-pod-qualify | job | qualify 轮测试 Job（andops-unit-*-f08cea5） | ephemeral | machine | admit | not_applicable | collect | - | qualify collect 收证即清；ns 删除连带 GC | null | 无终态残留 Job | policy |
| iteration-docs | iteration-docs | dev-notes/feature/2026.11.16-wire-session-ops/ | durable | repo | admit | promoted | promote | - | merge 6ac3b12e 随合并入库 | null | null | null |
| qualify-report | report | dev-notes/feature/2026.11.16-wire-session-ops/test-reports/qualify-report.md | durable | repo | admit | promoted | promote | - | 随合并入库 | null | null | null |
| consistency-report | report | dev-notes/feature/2026.11.16-wire-session-ops/test-reports/consistency-report.md | durable | repo | admit | promoted | promote | - | 随合并入库（CRITICAL 0） | null | null | null |
| evidence-unit-andops | test-evidence | latest/unit/andops/summary.json | durable | repo | admit | promoted | promote | - | pass 464/464，carrier=shared-runner，指纹 f08cea5 | null | null | null |
| evidence-unit-cli | test-evidence | latest/unit/cli/summary.json | durable | repo | admit | promoted | promote | - | pass 115/2 skip/0 failed，carrier=shared-runner，指纹 f08cea5 | null | null | null |
| evidence-shell-syntax | test-evidence | latest/checks/shell-syntax.json | durable | repo | admit | promoted | promote | - | rc=0，unit=andops，指纹 f08cea5 | null | null | null |
| report | report | dev-notes/governance/20261116-130618/report.md | durable | repo | admit | created | report | - | T1 骨架提交；T2 只填空与追加 | null | null | null |
| job-t2-unit-andops | job | andops-unit-andops-fa6f8a7c（T2） | ephemeral | machine | admit | reclaimed | collect | - | `test --collect` 收证即清（TTL 7200s 兜底） | null | null | null |
| job-t2-unit-cli | job | andops-unit-cli-fa6f8a7c（T2） | ephemeral | machine | admit | reclaimed | collect | - | `test --collect` 收证即清 | null | null | null |
| job-t2-systest | job | andops-systest-andops-fa6f8a7c（T2） | ephemeral | machine | admit | reclaimed | collect | - | `test --collect` 收证即清 | null | null | null |
| k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | `up` 幂等创建 → e2e 演练 `recycle` 回收（幂等 ×2）；`kubectl` 复核无 andops ns | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261116-130618/evidence/ | durable | repo | admit | promoted | report | - | scp 回传 + T2 证据提交入库（21 文件，sha256 抽验一致） | null | null | null |
| runs-evidence | test-evidence | dev-notes/governance/20261116-130618/evidence/runs/ | durable | repo | admit | promoted | promote | - | 4 个 run（unit×2 / systest / e2e）原始件随 T2 入库 | null | null | null |

- 回收动作按 `reclaim-contract.md` §一 三档授权：本轮对象全部属「甲档」语义中的**已合并载体残留**（乙档：批量清单 + 一次授权 + 全量尖端 SHA）与「本轮生命终点」主回收，无未合并对象进入删除。
- T2 追加：末 6 行为集成验证阶段对象（T1 建行、T2 追加），`object_type` / `last_action` 仍取 A / B 表闭集；`lifecycle.json` 同步追加，checker rc=0。
- 会话归档不走四态账：`archive-session` 的 cleanup 结论为 `retained（分支始终保留）`，**不作为工作树已删的证据**（本地工作树删除为独立动作、单独核查，见上表末条 local-worktree）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | | | | |

## 内容面审计

> 迭代页脚 `**内容面**：code` → 无审计 skill 调用义务（`and-feature-qualify/references/verify-standards.md` §二 路由；本 skill 按同一路由判定），本表无行。

## 异常

| 停止点 | 原因 |
|--------|------|
| （记账，非停止）合并后回收：目标机工作树删除前需先还原 | 目标机工作树有 9 项残留（5 个 `latest/**` 已修改 + 2 个空 `.handle` + 3 个 `runs/` 未跟踪目录）。逐条核对与 feature 尖端 1dbcd92f 的 blob：5 个修改文件与 8 个 runs 文件 `git hash-object` 全部 **SAME**（内容已在库），2 个 `.handle` 为 0 字节认领锚。按「先证明可由 git 还原」→ `git checkout -- .` + 删空 `.handle` 与已入库 runs 目录 → `git worktree remove` rc=0（全程无 `--force`） |
| （记账，非停止）滞留台账清偿 | `dev-notes/issues.md` 工作区有未提交的 F-55..F-58 四行（`and-workitem-ledger` 证据类产物、产出会话漏交，属「证据类产物由产出 skill 各自提交」口径，不构成「超出本次产物」）→ 随 T1 清偿并在「收口提交与发布」声明；checker rc=0 |
| （记账，非停止）生成物保持未跟踪 | `norms/business/.andops-norms.json` 为 `andops-cli` 生成物（F-49 已登记），不属本次运行产物，保持未跟踪不纳入 |
| （记账，非停止）本地分支删除前的上游状态 | 远端分支已删，本地跟踪上游变 `[gone]`；按标准先 `git branch --unset-upstream` 去误拒再 `git branch -d`（删除子命令仍把关，全程无 `-D`） |
| （存量，不在本轮范围）目标机 23 棵历史工作树 | `worktree list` 仍有 23 条历史条目（含 `master-t2-*` 游离）。属存量载体残留，归 `and-env-tidy` 只读出清单 → `and-feature-discard` 乙档批量；本轮只处理本分支对象（`reclaim-contract.md` §四.4「本轮 / 存量」分界） |
| （存量，不在本轮范围）目标机一次性域残留 | `~/.andops/tmp/andops/` 下有 18 项历史条目（`andops-unit-*` 作业域、`t2-20261114-140507`、`stale-evidence-20261105` 等）。本轮自有域已用后即清；上述条目属他轮存量，记原因不改动（同上「本轮 / 存量」分界） |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）。
