# 集成收口报告 20261115-161524

- 时间：2026-11-15 16:15:24
- 应用：andops（DSH 装配面，project_id_source=dsh）
- 执行入口：M（= D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：3.0（skills/and-feature-admit/references/integration-standards.md）

## 要点（先看这里）

- 本轮合并 1 个分支（feature/unify-lifecycle-object-list，change unify-lifecycle-object-list）；未合并 0 个
- 归档 1 个 change；收口提交与推送完成（T1 结构 + 骨架）；远端分支已删除、目标机工作树与 ns 已回收
- 需要你处理：① 在 DSH 宿主归档会话 `session-97b44bbc`（qualify 会话）；② 归档后本地工作树 `.agents/worktrees/unify-lifecycle-object-list` 与本地分支可删除（本轮 blocked-human，未动）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/unify-lifecycle-object-list | 2026.11.15-unify-lifecycle-object-list | unify-lifecycle-object-list | unit=needed；systest/e2e=not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过 | 已合并(--no-ff, 3f25f5f5de23ba56942602e5a65668ed427c3de9，形态 ok) | T1 结构提交推送成功 |

- 门禁判定：`worktree_merge_check.py`（--dir feature worktree、--branch、--change、--profile delivery）`allowed=true`、`reasons=[]`、`notes=[]`；`iteration_binding=ok`（携带集 [unify-lifecycle-object-list] 与迭代清单双向一致）；`task_completeness=34/34`（无未完成任务，无需交人判）；G3 unit 证据齐备（`unit/andops` 452 pass、`unit/cli` 115 pass+2 skip、`checks/shell-syntax` rc=0，指纹均 5cc620ac…）；systest/e2e 按计划表态 skipped。`evidence_source` 全部命中本迭代。
- 语义判定（and-feature-assess）：机械 findings 空 + 语义 findings 5 项全 pass（triad_chain / evidence_shape / task_judgment / content_face / waiver），`recommended_disposition=allow`；流程叠加安全红线后 `allowed` 成立。
- machine_pinning 摘要（advisory）：`items=0` 条、无 dated 分布、`exempted_changes=[]`——无条目即无语义判定对象。
- 合并前置：`worktree_merge_form.py` precheck `pending`（退出 0）；合并后 postmerge `verdict=ok`，merge_sha=3f25f5f5de23ba56942602e5a65668ed427c3de9（before=cea6a2a0）。
- 推送列指 master 收口推送；feature 分支推送由 qualify 完成（origin 已同步）。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.15-unify-lifecycle-object-list | 全覆盖 | 对齐 | R-1..R-6 均有对应决策 D1-D6 与 unit 通过标准（checker 正负样例 / 契约解析 / 模板结构 / 既有套件回归，test-plan.md:31）支撑；R-6（W1 superseded）由 A/B/C session 行与 `archive-session` 动作表达（lifecycle-object-contract.md A/B 表） |

- 准入时刻重判（防准出后删文档窗口）：本判定读 master 合并后的三件套实文（requirements.md / design.md / test-plan.md），与门禁同刻留痕。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| unify-lifecycle-object-list | 过(unit=needed) | 已归档 | 不适用（本仓不设 specs，`AGENTS.md` §六.9；delta 随归档目录承载） | 是（T1） |

- 归档资格合并后复判：关联分支已合并（本轮 merge 3f25f5f5）；tasks 34/34（无未完成任务）；`openspec list` 报 complete。执行 `openspec archive unify-lifecycle-object-list --yes` → `openspec/changes/archive/2026-11-15-unify-lifecycle-object-list/`，退出 0（proposal 警告 1 条非阻断：Why 段超 1000 字符）。
- 归档前台账复核：issues.md / backlog.md 无该 change 派发的未关闭项。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: unify-lifecycle-object-list 收口（归档 1 change）` | 成功 | T1 结构提交：归档产物 + lifecycle.json（C 表）+ runs/ 原始件回传 + 台账（issues 2.2 / backlog 1.2 清偿）随此提交入库 |
| M | `docs(admit): 集成收口报告骨架 20261115-161524` | 成功 | T1 报告骨架提交：本报告随此提交入库，T2 只填空与追加 |

- 收口判定：提交范围 = 本次运行产物（归档产物、C 表、runs/ 回传、台账清偿、报告）+ 滞留台账修订（issues.md F-47/F-48/F-49 + backlog.md D-06，属 and-workitem-ledger 证据类产物，产出会话漏交，本轮清偿并在此声明）；`norms/business/.andops-norms.json`（生成物，F-49 已登记）不属本次产物、不纳入，保持未跟踪。HEAD 领先 `origin/master` → 已推送发布。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | master worktree 更新至 c227bf9b（ff）→ G0 check pass → build 幂等成功（零工作负载零镜像产出）→ up 幂等创建 ns andops-master → 就绪复核 pass；warm 钩子入口未暴露，记不适用 |
| unit | 已执行 | andops 452/452 pass、cli 115 pass+2 skip（0 failed；skip 无 invalid_skips 字段）；载体 shared-runner；指纹 51f2d3dd（= c227bf9b 树）；evidence/unit/{andops,cli}/summary.json |
| integration（系统内） | 已执行 | systest andops 29/29 pass；载体 shared-runner；指纹 51f2d3dd；evidence/systest/andops/summary.json |
| e2e | 已执行 | pass（演练步 smoke/recycle/entry-contract 全过；指纹 51f2d3dd）；evidence/e2e/summary.json——F-43/F-46 已知 fail 本轮未复现（F-46 的 EV_ROOT 泄漏未发生，T2 显式 EV_ROOT 下 contract 步通过） |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行，三层全跑（integration-standards.md §九）；失败不阻断收口，仅出报告驱动新迭代。T2 证据落 `dev-notes/governance/20261115-161524/evidence/`（EV_ROOT 显式固定，一轮一目录）；目标机原始件 `evidence/runs/`（4 个 run：unit×2 / systest / e2e）已回传入库。
- 证据由入口（收集方）从 junit / Job 结果派生（`summary.json` 均带 code_fingerprint 51f2d3dd 与 carrier）；T2 期 Job 经 `test --collect` 收证即清，一次性域用后即清。

## 要点更正与追加（T2）

- T2 集成验证四层全绿（unit / systest / e2e 全 pass，指纹 51f2d3dd 同 c227bf9b 树）；F-43 / F-46 已知缺口本轮未复现。
- e2e 演练含 recycle 步，ns `andops-master` 已随演练回收（零工作负载，下次 up 幂等重建）。

## 生命周期对象清单

> C 表（唯一运行清单；权威 = lifecycle-object-contract.md §四）：本轮全部对象的实例行；lifecycle.json 由 admit 兜底建立（qualify 运行于旧版 skill 未创建，本轮记 notes），checker 通过（A=26/B=23/1 实例）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| feat-commit | commit | 6d7e69db7a74f4119300254d42b6e36e3d8ae910 | ephemeral | repo | admit | promoted | merge | - | merge_sha 3f25f5f5（form ok） | null | null | null |
| master-commit | master-commit | 3f25f5f5de23ba56942602e5a65668ed427c3de9 | durable | repo | admit | created | merge | release | form postmerge ok；release 旁路（无版本计划 not_applicable） | null | null | null |
| remote-ref | remote-ref | origin/feature/unify-lifecycle-object-list | ephemeral | repo | admit | reclaimed | reclaim | - | push --delete [deleted]；ls-remote 无 | null | null | null |
| target-worktree | target-worktree | /root/.andops/worktrees/andops/feature/unify-lifecycle-object-list | ephemeral | machine | admit | reclaimed | reclaim | - | ssh git worktree remove（无 force）；终态核查 0/0 | null | null | null |
| k8s-ns | k8s-ns | andops-feature-unify-lifecycle-object-list | ephemeral | machine | admit | reclaimed | reclaim | - | recycle 四态 已回收=1 删除失败=0 | null | null | null |
| image-tag | image-tag | 192.168.56.101:5000/andops（应用镜像） | ephemeral | machine | admit | not_applicable | reclaim | - | registry tags NAME_UNKNOWN（零工作负载，候选空集免采） | null | 零工作负载项目，镜像候选空集 | policy |
| job-pod | job | qualify 轮测试 Job（andops-unit-*-5cc620a） | ephemeral | machine | admit | not_applicable | collect | - | qualify collect 收证即清；ns 删除连带 GC | null | 无终态残留 Job | policy |
| local-worktree | local-worktree | D:\code\andops\.agents\worktrees\unify-lifecycle-object-list | ephemeral | repo | admit | blocked | reclaim | reclaim | 删除前置（会话已归档或不存在）未满足；树干净、内容可由 git 还原 | blocked-human | null | null |
| local-feature-branch | feature-branch | feature/unify-lifecycle-object-list（本地半） | ephemeral | repo | admit | blocked | reclaim | reclaim | 分支仍被本地工作树 checkout（删除前提未满足） | blocked-human | null | null |
| session | session | session-97b44bbc-7580-44e9-beb9-76be5f74808a | ephemeral | host | admit | pending-archive | handoff | archive-session | 本报告 handoff 小节；executor=host UI（人执行，admit 复核） | null | null | null |
| active-change | active-change | unify-lifecycle-object-list | ephemeral | repo | admit | archived | archive | - | openspec archive → archive/2026-11-15-unify-lifecycle-object-list | null | null | null |
| archived-change | archived-change | 2026-11-15-unify-lifecycle-object-list | durable | repo | admit | created | archive | - | openspec/changes/archive/2026-11-15-unify-lifecycle-object-list/（T1 入库） | null | null | null |
| runs-evidence | test-evidence | dev-notes/feature/2026.11.15-unify-lifecycle-object-list/test-reports/runs/ | durable | repo | admit | promoted | promote | - | 目标机唯一副本 scp 回传 + T1 入库（F-50 已登记） | null | null | null |
| iteration-docs | iteration-docs | dev-notes/feature/2026.11.15-unify-lifecycle-object-list/ | durable | repo | admit | promoted | promote | - | merge 3f25f5f5 随合并入库 | null | null | null |
| report | report | dev-notes/governance/20261115-161524/report.md | durable | repo | admit | created | report | - | T1 骨架提交；T2 后填空追加 | null | null | null |
| job-t2-unit-andops | job | andops-unit-andops-51f2d3dd（T2） | ephemeral | machine | admit | reclaimed | collect | - | test --collect 收证即清（一次性域用后即清） | null | null | null |
| job-t2-unit-cli | job | andops-unit-cli-51f2d3dd（T2） | ephemeral | machine | admit | reclaimed | collect | - | test --collect 收证后即清 | null | null | null |
| job-t2-systest | job | andops-systest-andops-51f2d3dd（T2） | ephemeral | machine | admit | reclaimed | collect | - | test --collect 收证即清 | null | null | null |
| k8s-ns-master | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | - | e2e 演练 recycle 步回收（零工作负载，下次 up 幂等重建） | null | null | null |
| t2-evidence | test-evidence | dev-notes/governance/20261115-161524/evidence/ | durable | repo | admit | promoted | report | - | scp 回传 + T2 证据提交入库（21 文件含 runs/ 4 run） | null | null | null |

- C 行 `object_type` / `last_action` / `next_action` 均引用契约 A / B 表闭集；`state` 用契约 §4.2 闭集；`lifecycle.json` 同步落 `dev-notes/feature/2026.11.15-unify-lifecycle-object-list/lifecycle.json`（checker rc=0）。

## handoff 待归档会话

| 会话 id | 标题 | worktree | 归档方式 | 归档后动作 |
|---------|------|----------|----------|-----------|
| session-97b44bbc-7580-44e9-beb9-76be5f74808a | add-session-archive-handoff | D:\code\andops\.agents\worktrees\unify-lifecycle-object-list（identity.cwd=D:/code/andops，forgeWorktree 锁定 unify worktree） | DSH 宿主 UI（人执行；B 表 archive-session） | 本地工作树 `git worktree remove` + 本地分支删除（`--unset-upstream` 后 `-d`，无上游）→ 交 and-feature-discard 兜底或下轮治理 |

- DSH 会话归档为宿主 UI 动作（B 表 executor=host UI），skill 复核 `archivedSessionIds`；本轮未归档 → local-worktree / local-feature-branch 按 A 表 validation 前置记 blocked-human（不变量 §六.2：blocked 为合法终态）。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无） | | | | |

## 内容面审计

> 按迭代页脚 `**内容面**`（= code）无需调用审计 skill，本表无行。

## 异常

| 停止点 | 原因 |
|--------|------|
| （记账，非停止）合并后回收：目标机工作树首次删除被拒 | `git worktree remove` 退出 128（contains modified or untracked files）：目标机残留 qualify collect 产物（latest 5 文件 M + runs/ 8 文件未跟踪）；latest 内容与已并入 master blob 一致（可还原），runs/ 为未入库原始件 |
| （记账，非停止）证据保全 | runs/ 原始件未入库且目标机为唯一副本 → 按 reclaim-contract §二「先还原」：scp 回传 8 文件（junit/rc/summary 闭集）+ T1 入库；随后目标机 `git checkout -- .` + 删 runs/（已入库）→ 树干净 → 无 force 删除成功。缺口登记 **F-50**（P1，qualify 补回传义务） |
| （记账，非停止）滞留改动清偿 | issues.md / backlog.md 为会话 97b44bbc 的 and-workitem-ledger 产物（证据类，漏交），本轮随 T1 清偿并声明；`norms/business/.andops-norms.json` 为生成物（F-49 登记），保持未跟踪不纳入 |
| （记账，非停止）C 表缺位 | qualify 运行于旧版 skill，未创建 lifecycle.json（R-4 义务）；本轮 admit 兜底建立（契约 C 落点），checker rc=0 |

## 图例

- 短把手：M = D:/code/andops（master worktree；完整路径只在图例出现一次）。
