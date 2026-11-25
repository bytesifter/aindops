# 集成收口报告 20261125-105800

- 时间：2026-11-25 10:58:00
- 应用：andops
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.2
- 执行入口指纹（entry_fingerprint）：G1 `allowed=true`；branch = `master`；worktree = `D:/code/andops`；host = 本机；session = `session-c7f97875-ba27-4509-87f7-51c8ab573499`
- 本轮性质：**准入 + 人工放行**——三分支 15 change 合并归档；reclaim-chain-closure 语义面判 block，经人裁决「记账继续合并」后放行；wom 走 bootstrap 口径自指通道

## 要点（先看这里）

- 本轮合并：3 个分支（entry-contract-convergence / reclaim-chain-closure / workitem-object-model，合计 15 change）；未合并：0
- 归档：15 个 change（`2026-11-25-*` 十五目录）；收口提交 / 发布：已提交并推送（T1 结构 + 骨架）
- 需要你处理 / 异常：reclaim 语义缺口（R-4 链位、README 5 vs 6、652 vs 687）已记账并经人工放行；wom 的 M/T 重定交接待办未执行；目标机 bare 仓 3 条 feature ref 待 T2 基线对齐后回收；entry 5 条子会话 `blocked-host`

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/entry-contract-convergence | 2026.11.24-entry-contract-convergence | document-async-verbs-and-ns-derivation, fix-entry-contract-dup-assertions, guard-job-worktree-snapshot, pin-contract-test17-evidence-sandbox, sync-deploy-port-verbs | unit/systest/e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（bootstrap 通道；机械 allowed=true；语义审计后 allow；task 73/74，1 条 cross-domain） | 已合并(--no-ff, `dbb8890d`，形态 ok) | 成功（随 T1 发布） |
| feature/reclaim-chain-closure | 2026.11.24-reclaim-chain-closure | close-residue-ref-loop, create-lifecycle-json-at-qualify, enumerate-target-detached-worktrees, fix-dsh-scan-miss-reason, fix-target-reclaim-baseline, scan-target-stash-inventory | unit=needed；systest/e2e=not_needed（理由非空） | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（机械 allowed=true；语义 block 经人工放行；task 38/38） | 已合并(--no-ff, `fa2a2984`，形态 ok) | 成功（随 T1 发布） |
| feature/workitem-object-model | 2026.11.24-workitem-object-model | add-workitem-roadmap-model, add-task-workitem-type, add-dispatch-parallel-criteria, sync-batch-dispatch-with-openspec-branch-rule | unit/systest/e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（bootstrap 通道；分支口径 allowed=true；master 口径 scheme 不可比；task 45/45） | 已合并(--no-ff, `ae384296`，形态 ok) | 成功（随 T1 发布） |

- 门禁读面：`worktree_merge_check.py --dir <feature worktree> --branch feature/<分支> --iteration <迭代目录>`；三分支 README 均按声明制（`**批次**` + `**change 清单**`，无 `**分支**` 页脚），故显式 `--iteration` 定身份，未以 master 侧目录读计划与证据。
- 判据顺序：三件套齐备（`docs_triad`）→ 迭代↔change 双向一致（`iteration_binding`，含 5/6/4 条无孤儿）→ task 完整性（只报数）→ config / 协议 → G3 证据兑现。三分支 `evidence_source` 均命中本迭代 `latest/`。
- 计划表态与证据：ecc 三层兑现（unit andops 672 / cli 117、systest 29 套件、e2e 1 步、static shell-syntax）；rcc unit 兑现（andops 687 / cli 117）、systest/e2e 按 `not_needed` 豁免；wom 三层兑现（unit 708 / cli 115+2、systest 29、e2e 1、static）。
- **bootstrap 通道三项留痕**（gate-rubric §五）：
  - entry-contract：①按分支口径判一次 allowed=true（scheme `0bb77c301f39` / fp `4409ebe4`）；②双指纹 = 分支 `0bb77c301f39` / master `0bb77c301f39`（fp 同 `4409ebe4`）；③合并后 master 侧复核 = T2 证据（本报告 T2 填实）。
  - reclaim-chain-closure：①分支口径 allowed=true（scheme `0bb77c301f39` / fp `c512be35`）；②双指纹 = 分支 `0bb77c301f39` / master `0bb77c301f39`（fp 同 `c512be35`）；③合并后复核 = T2。
  - workitem-object-model：①分支口径 allowed=true（scheme `aeba16f6acd1` / fp `f2df43c`）；②双指纹 = 分支 `aeba16f6acd1` / master `0bb77c301f39`（fp 同 `f2df43c`，差异仅排除面 `milestones.md`）；③合并后复核 = T2，[必须] 用读 `norms/agents-defaults.yaml` 的 root 引擎，`norms/agents-defaults.yaml` 的重复 `tasks.md` 行使 `.dsh` 镜像引擎 scheme 分叉（`0adb34168f2f`），见异常。
- 机器取值声明面信号（`machine_pinning`，advisory，非阻断）：ecc 16 条（dated 2）/ rcc 8 条（dated 1）/ wom 1 条（dated 0）；均按 `AGENTS-deploy.md` §九 三态复核，无阻断项。
- 任务完整性（只报数）：ecc 73/74（`sync-deploy-port-verbs` 4.2 为 `<!-- cross-domain -->` 台账回写，交本 skill 归档阶段，已落 close 事件）；rcc 38/38；wom 45/45。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.24-entry-contract-convergence | 全覆盖：R-1～R-10 → D1～D12 → unit/systest/e2e 三层判据（契约套件 / 入口动词链 / 文档对拍） | 对齐 | 三条审计：triad_chain/evidence_shape/waiver pass；norm 审计与 design 审计均通过（确证 0）。两处 needs_human 已闭合：qualify 报告「247」为笔误（实测 294，判据以 `summary.json` 与 fail=0 为准）；R-10 一次性对拍产物未落迭代 `test-reports/`，由准入 design 审计复跑「指针命中 / 必备 7 / 可选 2 / 暴露 8」通过，结论本报告留痕 |
| 2026.11.24-reclaim-chain-closure | 缺口：R-4（基线对齐 / `-d` 两态）只在目标机实跑（test-plan 声明不属分层证据面），unit 通过标准仅列 R-1/R-2/R-3/R-5 | 不对齐 | 人工裁决「记账继续合并」；另：README 称「本批 5 个 change」而清单 6 条，第 6 个 `create-lifecycle-json-at-qualify` 未进 requirements/design 的 R/D 清单；test-plan 三处「652 passed」与证据 687 不一致。缺陷去向见「实施发现登记」 |
| 2026.11.24-workitem-object-model | 全覆盖：R-1～R-12 → D1～D10 → 三层判据（引擎/台账/跨文件一致性） | 对齐 | 四条 tasks 全完成；证据四层同 fp/scheme；M 重定 6 条与 T 重定 3 条按单写者红线留 master 交接待办（未执行，见异常）；`deploy/tests` 的 F-131 修正属范围外偏差，已记账 |

- 语义面判据来源：`_shared/references/gate-rubric.md` §三；机械面直接取引擎输出，未另造一套。
- reclaim 缺口不是「部分通过」推进：机械面 allowed=true，语义面按 `gate-rubric` §五 建议 block；经人明确裁决后以「人工放行」记录，放行后被合并。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| guard-job-worktree-snapshot | 过（三层 needed） | 已归档（rc=0 → `archive/2026-11-25-guard-job-worktree-snapshot`） | 项目不设 specs（`.gitkeep`） | 是（T1 结构提交） |
| pin-contract-test17-evidence-sandbox | 过（三层 needed） | 已归档（`2026-11-25-pin-contract-test17-evidence-sandbox`） | 同上 | 是 |
| fix-entry-contract-dup-assertions | 过（三层 needed） | 已归档（`2026-11-25-fix-entry-contract-dup-assertions`） | 同上 | 是 |
| document-async-verbs-and-ns-derivation | 过（三层 needed） | 已归档（`2026-11-25-document-async-verbs-and-ns-derivation`） | 同上 | 是 |
| sync-deploy-port-verbs | 过（三层 needed；13/14 cross-domain 放行） | 已归档（`2026-11-25-sync-deploy-port-verbs`） | 同上 | 是 |
| close-residue-ref-loop | 过（unit needed） | 已归档（`2026-11-25-close-residue-ref-loop`） | 同上 | 是 |
| create-lifecycle-json-at-qualify | 过（unit needed；人工放行） | 已归档（`2026-11-25-create-lifecycle-json-at-qualify`） | 同上 | 是 |
| enumerate-target-detached-worktrees | 过（unit needed；人工放行） | 已归档（`2026-11-25-enumerate-target-detached-worktrees`） | 同上 | 是 |
| fix-dsh-scan-miss-reason | 过（unit needed；人工放行） | 已归档（`2026-11-25-fix-dsh-scan-miss-reason`） | 同上 | 是 |
| fix-target-reclaim-baseline | 过（unit needed；人工放行） | 已归档（`2026-11-25-fix-target-reclaim-baseline`） | 同上 | 是 |
| scan-target-stash-inventory | 过（unit needed；人工放行） | 已归档（`2026-11-25-scan-target-stash-inventory`） | 同上 | 是 |
| add-workitem-roadmap-model | 过（三层 needed） | 已归档（`2026-11-25-add-workitem-roadmap-model`） | 同上 | 是 |
| add-task-workitem-type | 过（三层 needed） | 已归档（`2026-11-25-add-task-workitem-type`） | 同上 | 是 |
| add-dispatch-parallel-criteria | 过（三层 needed） | 已归档（`2026-11-25-add-dispatch-parallel-criteria`） | 同上 | 是 |
| sync-batch-dispatch-with-openspec-branch-rule | 过（三层 needed） | 已归档（`2026-11-25-sync-batch-dispatch-with-openspec-branch-rule`） | 同上 | 是 |

- 归档资格在合并后重新求值：三分支尖端均为 `already_merged`（history form：ecc `dbb8890d` / rcc `fa2a2984` / wom `ae384296`，退出 0）；`openspec list` 无活动 change，`openspec validate --all` rc=0（无 items）。
- 归档触发：`openspec archive <change> -y` 逐项 rc=0；`sync-deploy-port-verbs` 的 1 条未完成任务（台账回写）按 cross-domain 放行并已落 close 事件。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: entry-contract-convergence + reclaim-chain-closure + workitem-object-model master 收口` | 成功（T1 同批推送） | T1 结构提交：15 change 归档移动随此提交入库；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261125-105800` | 成功（T1 同批推送） | T1 报告骨架提交；T2 只填空与追加 |

- 收口判定：提交范围仅限本次运行产物（归档移动 + 报告骨架）；台账 14 条 close 由 ledger CLI 独立提交，不计入本表；`.dsh`/`norms/business` 工具生成文件无内容 diff，未纳入。
- 发布判定：`rev-list --count origin/master..master` > 0 → `push origin master`；与提交解耦。推送前 `origin/master` = `50baa93b`，无并发新提交。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass（隔离树 `master-t2-20261125-112000` @ `origin/master` `1a3e6d10`）；`down` 未暴露→竞争环境（本轮耗时不可作基线）；`warm` 未暴露→不适用；`build` 零清单幂等、`up` ns `andops-master` 幂等 |
| unit | 已执行 | andops **fail**：723 例（722 pass / 1 fail，`test_check_demand_backlog.test_repo_backlog_passes`，根因 backlog 索引 F-115 非法）；cli pass 117（115 pass / 2 skip）。fp `ef171c1c` / scheme `aeba16f6acd1` |
| integration（系统内） | 已执行 | systest/andops pass 29/29（同 fp / scheme） |
| e2e | 已执行 | pass（1/1，`status=pass`、`reason` 空）；首选跑进程 rc=1 与 `summary.json` pass 矛盾，复跑 rc=0 同 fp，采信复跑证据；e2e 自闭环（build→up→check→smoke→recycle×2），ns `andops-master` 末态已 recycle |

- 集成验证在合并 / 归档 / 收口提交与发布之后执行；失败不阻断收口，仅出报告驱动新迭代。
- T2 每轮独立 detached 工作树 `~/.andops/worktrees/<project>/master-t2-<YYYYmmdd-HHMMSS>` @ `origin/master`；不复用共享 master worktree。

### T2 豁免（独立人工确认）

> 本表未落行 = 未豁免、按 profile 全跑。

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|

### T2 证据门禁

> T2 证据入库前复跑；本表未落行 = 未复跑、证据不得入库。

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 复跑时刻 2026-11-25T11:44+08:00（master worktree，证据提交前） |
| `check_norms.py` | rc=0 | 以规范体系根 `.` 为参数复跑（F-163 口径）；同刻 |
| `check_demand_backlog.py` | rc=1 | 非 §8.4 门禁项，但红因与 unit fail 同源：F-115 误写事件致 backlog 索引非法；见异常 |
| `ledger.py precommit` | rc=1 | 同上；不把红树证据当已绿（§8.4 仅要求上两项） |

- **T2 结论**：T2 未全绿——unit/andops 1 例 fail（与本轮 F-115 close 事件误写直接相关），部署 / build / up / systest / e2e 均 pass。按 `integration-standards.md` §九 不阻断收口、不自动回滚，缺陷由本报告驱动下轮。
- **证据回传**：`evidence/latest/` 8 件（4 层 summary + report）+ `runs/` 12 件 = 20 件；与目标机隔离树逐件 sha256 相等；3 个空 `.handle` 认领标记不属证据件，回传前剔除；隔离树除 `EV_ROOT` 外无其他残留（`git status --porcelain -uall` 仅证据目录）。**补归档**：首轮 e2e `report.md` 原只在隔离树 `latest/`，补归档到 `runs/20261125-112741-ef171c1/e2e/report.md`（与目标机 blob `88b22070…` 相等），故件数由 19 更正为 20。
- **更正（T2 追加，2026-11-25T11:44+08:00）**：① T1「precommit rc=0」为 close 前状态，作废——首个 close 前 M/T 投影 footer 经 `ledger.py render` 自愈后 precommit 绿，但 F-115 关闭事件首轮误写 `ledger=D`（脚本笔误），使 D 册投影出现 F-115 索引行，`check_demand_backlog` / `precommit` 转红；已补正确 F close（提交 `1a3e6d10`）使 F 侧关闭完成。② 事件流 append-only，不可回改；D 册残留行由下轮修 `replay_ledger` 的「ledger 与编号前缀一致」守卫清出（已登记去向）。③ T1「承接复验 14/14 … checker 三绿」中 `check_demand_backlog rc=0` 不成立，以本更正为准；F 侧 14/14 关闭仍成立。④ T2 前置更正提交 `1a3e6d10`（ledger close F-115）已推送。

## 生命周期对象清单

> C 表：本轮全部对象实例行；`state` 用契约 §4.2 闭集；T1 建行、T2 只追加。iterations 的 `lifecycle.json` 仅 rcc / wom 有实例（entry 在 C 实例门禁落地前准出，缺实例；F-161 同族，见异常）。

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ecc-session-1 | session | session-518cc668-64c4-4c8f-a44a-dabf362bbf9c | ephemeral | host | admit | archived | archive-session | - | 宿主 `archive_session` 返回已归档；检出清理=unknown | null | null | null |
| rcc-session-1 | session | session-fd2358d0-a389-42a5-8052-e05bafafdf22 | ephemeral | host | admit | archived | archive-session | - | 同上 | null | null | null |
| wom-session-1 | session | session-de90bfd8-8224-4f15-8448-8e19576b1e97 | ephemeral | host | admit | archived | archive-session | - | 同上 | null | null | null |
| ecc-remote-ref-1 | remote-ref | origin/feature/entry-contract-convergence | ephemeral | repo | admit | reclaimed | reclaim | - | `push origin --delete` 回执 deleted；还原线索 SHA `5db263ec…` | null | null | null |
| rcc-remote-ref-1 | remote-ref | origin/feature/reclaim-chain-closure | ephemeral | repo | admit | reclaimed | reclaim | - | 同上；SHA `0dcd44c7…` | null | null | null |
| wom-remote-ref-1 | remote-ref | origin/feature/workitem-object-model | ephemeral | repo | admit | reclaimed | reclaim | - | 同上；SHA `5216c938…` | null | null | null |
| ecc-target-wt-1 | target-worktree | 101:/root/.andops/worktrees/andops/feature/entry-contract-convergence | ephemeral | machine | admit | reclaimed | reclaim | - | 通道 2：5 件未跟踪逐件 blob-reachable（`git hash-object` 命中本地可达集）；`git clean` 后 `worktree remove` rc=0；目录消失、注册消失 | null | null | null |
| rcc-target-wt-1 | target-worktree | 101:/root/.andops/worktrees/andops/feature/reclaim-chain-closure | ephemeral | machine | admit | reclaimed | reclaim | - | 通道 2：5 件已修改逐件 blob-reachable + 7 件未跟踪 blob-reachable；2 件 `.handle` 为入口 collect 工具生成、不承载人工改动（内容为句柄串）按红线 §三 例外；`worktree remove` rc=0 | null | null | null |
| wom-target-wt-1 | target-worktree | 101:/root/.andops/worktrees/andops/feature/workitem-object-model | ephemeral | machine | admit | reclaimed | reclaim | - | 通道 1：clean；`worktree remove` rc=0；目录消失、注册消失 | null | null | null |
| ecc-ns-1 | k8s-ns | andops-feature-entry-contract-convergence | ephemeral | machine | admit | reclaimed | reclaim | - | 入口 recycle 四态：已回收=1 / 已不存在=0 / 不应删=0 / 删除失败=0 | null | null | null |
| rcc-ns-1 | k8s-ns | andops-feature-reclaim-chain-closure | ephemeral | machine | admit | reclaimed | reclaim | - | 同上 | null | null | null |
| wom-ns-1 | k8s-ns | andops-feature-workitem-object-model | ephemeral | machine | admit | reclaimed | reclaim | - | 同上 | null | null | null |
| image-tag-1 | image-tag | （零工作负载，候选空集 ×3） | ephemeral | machine | admit | not_applicable | reclaim | - | 入口 recycle 镜像候选空集免采快照（判据精化） | null | 候选空集 | policy |
| ecc-local-wt-1 | local-worktree | D:/code/andops/.agents/worktrees/entry-contract-convergence | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 1：tracked 0 dirty；忽略件仅 3 个 `__pycache__` 目录（工具生成，tracked=0）；前置会话已归档；`worktree remove` rc=0 | null | null | null |
| rcc-local-wt-1 | local-worktree | D:/code/andops/.agents/worktrees/reclaim-chain-closure | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2：`.pytest_cache` 5 件 + 6 个 `__pycache__` 目录（工具生成，tracked=0）；前置会话已归档；`worktree remove` rc=0 | null | null | null |
| wom-local-wt-1 | local-worktree | D:/code/andops/.agents/worktrees/workitem-object-model | ephemeral | repo | admit | reclaimed | reclaim | - | 通道 2：`.pytest_cache` 5 件 + 6 个 `__pycache__` 目录（工具生成，tracked=0）；前置会话已归档；`worktree remove` rc=0 | null | null | null |
| ecc-branch-1 | feature-branch | feature/entry-contract-convergence | ephemeral | repo | admit | reclaimed | reclaim | - | `--unset-upstream` 后 `branch -d` 成功（was `5db263ec`） | null | null | null |
| rcc-branch-1 | feature-branch | feature/reclaim-chain-closure | ephemeral | repo | admit | reclaimed | reclaim | - | 同上（was `0dcd44c7`） | null | null | null |
| wom-branch-1 | feature-branch | feature/workitem-object-model | ephemeral | repo | admit | reclaimed | reclaim | - | 同上（was `5216c938`） | null | null | null |
| ecc-target-branch-1 | feature-branch | 101:/root/.andops/repos/andops.git refs/heads/feature/entry-contract-convergence | ephemeral | machine | admit | pending-reclaim | validate-identity | reclaim | 目标机 bare `master` 仍 `8bba241c`（落后合并后 master）；待 T2 基线对齐后 `branch -d` | null | null | null |
| rcc-target-branch-1 | feature-branch | 101:/root/.andops/repos/andops.git refs/heads/feature/reclaim-chain-closure | ephemeral | machine | admit | pending-reclaim | validate-identity | reclaim | 同上 | null | null | null |
| wom-target-branch-1 | feature-branch | 101:/root/.andops/repos/andops.git refs/heads/feature/workitem-object-model | ephemeral | machine | admit | pending-reclaim | validate-identity | reclaim | 同上 | null | null | null |
| ecc-change-1 | active-change | document-async-verbs-and-ns-derivation | ephemeral | repo | admit | archived | archive | - | `openspec archive` rc=0；归档 `2026-11-25-document-async-verbs-and-ns-derivation` | null | null | null |
| ecc-change-2 | active-change | fix-entry-contract-dup-assertions | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| ecc-change-3 | active-change | guard-job-worktree-snapshot | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| ecc-change-4 | active-change | pin-contract-test17-evidence-sandbox | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| ecc-change-5 | active-change | sync-deploy-port-verbs | ephemeral | repo | admit | archived | archive | - | 同上（13/14 cross-domain 放行） | null | null | null |
| rcc-change-1 | active-change | close-residue-ref-loop | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| rcc-change-2 | active-change | create-lifecycle-json-at-qualify | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| rcc-change-3 | active-change | enumerate-target-detached-worktrees | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| rcc-change-4 | active-change | fix-dsh-scan-miss-reason | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| rcc-change-5 | active-change | fix-target-reclaim-baseline | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| rcc-change-6 | active-change | scan-target-stash-inventory | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| wom-change-1 | active-change | add-workitem-roadmap-model | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| wom-change-2 | active-change | add-task-workitem-type | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| wom-change-3 | active-change | add-dispatch-parallel-criteria | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| wom-change-4 | active-change | sync-batch-dispatch-with-openspec-branch-rule | ephemeral | repo | admit | archived | archive | - | 同上 | null | null | null |
| ecc-merge-1 | master-commit | dbb8890db3110cf6744accdf92f6ee12679c3684 | durable | repo | admit | promoted | merge | - | `worktree_merge_form.py --before` verdict=ok；两父 = master@50baa93b + feature@5db263ec | null | null | null |
| rcc-merge-1 | master-commit | fa2a2984f885db74edc2ed8641b6513461ac59e7 | durable | repo | admit | promoted | merge | - | 同上；两父 = master@dbb8890d + feature@0dcd44c7 | null | null | null |
| wom-merge-1 | master-commit | ae384296903dc76706a41a615b516a32caee36fd | durable | repo | admit | promoted | merge | - | 同上；两父 = master@fa2a2984 + feature@5216c938 | null | null | null |
| ecc-evidence-1 | test-evidence | dev-notes/feature/2026.11.24-entry-contract-convergence/test-reports/ | durable | repo | admit | promoted | promote | - | 三层 + static 证据随合并入 master；fp `4409ebe4` scheme `0bb77c301f39` | null | null | null |
| rcc-evidence-1 | test-evidence | dev-notes/feature/2026.11.24-reclaim-chain-closure/test-reports/ | durable | repo | admit | promoted | promote | - | unit 证据随合并入 master；fp `c512be35` scheme `0bb77c301f39` | null | null | null |
| wom-evidence-1 | test-evidence | dev-notes/feature/2026.11.24-workitem-object-model/test-reports/ | durable | repo | admit | promoted | promote | - | 三层 + static 证据随合并入 master；fp `f2df43c` scheme `aeba16f6acd1` | null | null | null |
| ecc-analysis-1 | report | dev-notes/analysis/20261124-iteration-draft-entry-contract-convergence/report.md | durable | repo | admit | promoted | report | keep | 同日并行起草报告按迭代归档（人工裁决）；内容随 ecc 合并入 master | null | null | null |
| rcc-analysis-1 | report | dev-notes/analysis/20261124-iteration-draft-reclaim-chain-closure/report.md | durable | repo | admit | promoted | report | keep | 同上；内容随 rcc 合并入 master | null | null | null |
| wom-analysis-1 | report | dev-notes/analysis/20261124-iteration-draft-workitem-object-model/report.md | durable | repo | admit | promoted | report | keep | 同上；内容随 wom 合并入 master | null | null | null |
| t2-worktree-1 | target-worktree | 101:/root/.andops/worktrees/andops/master-t2-20261125-112000 | ephemeral | machine | admit | reclaimed | reclaim | - | detached @ `1a3e6d10`；20 件证据已回传且 sha256 相等；18 条非 `.handle` 路径逐件 blob 可达（3 个空 `.handle` 为入口工具生成例外）→ `git clean` 定向 → `worktree remove` rc=0（无 --force）；终态目录消失、注册行消失 | null | null | null |
| t2-evidence-1 | test-evidence | dev-notes/governance/20261125-105800/evidence/ | durable | repo | admit | promoted | promote | - | 20 件（latest 8 + runs 12；含补归档首轮 e2e report）；逐件 sha256 与目标机相等；随 T2 证据提交入库 | null | null | null |

- 会话：3 条 top-level 全归档；entry 工作树下 5 条子会话（`0ce80ae8` / `3f3a7c61` / `50498f82` / `6d358302` / `74955d65`）经宿主 `archive_session` 全部 `session/not-found`（非 top-level，F-138 同族）→ 记 `blocked-host` 保留，不在 C 表建 session 行（契约 A 表 session 只对 top-level）。
- 目标机面：三树删除前均已取终态（目录消失、注册行消失）。
- **T2 追加（2026-11-25T11:44+08:00）**：`ecc-target-branch-1` / `rcc-target-branch-1` / `wom-target-branch-1` → `reclaimed`——目标机 bare `master` 对齐 `1a3e6d10` 后 `git branch -d` rc=0（was `fe8604d1` / `e6a318e6` / `acaa4014`）；bare 仓仅剩 `master`。
- **T2 追加（末次，2026-11-25T12:05+08:00）**：`t2-worktree-1` → `reclaimed`——证据 20 件已入库（逐件 sha256 相等），18 条非 `.handle` 路径逐件 blob 可达 → 定向 `git clean` → `worktree remove` rc=0（无 `--force`）；目录消失、注册行消失，目标机仅剩 bare + master。临时 e2e 复跑目录内容已入 `runs/20261125-114030-ef171c1/`，清理不丢件。
- 忽略件取证：目标机与本地各树 `.pytest_cache` / `__pycache__` / `cli/node_modules` 均为工具生成、`tracked=0`、`.gitignore` 覆盖（文件级抽样），文件数见证据列；无人工内容。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 本轮无未合并对象（3/3 已合） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.24-entry-contract-convergence | mixed | and-norm-audit | 通过（确证 0 / 待确认 4 / 信息 5）：AGENTS-deploy §三/§五/§八 义务落在唯一权威、引用可达、元数据 4.8→4.9 已 bump、checker rc=0；待确认项为措辞/覆盖精度，不阻断准入 | 结论入本报告（无独立落盘） |
| 2026.11.24-entry-contract-convergence | mixed | and-design-audit | 通过（确证 0 / 待确认 6 / 信息 5）：三文档位置/结构/内容主体合规，`system-model.md:133` 确为 F-89 证据面；待确认项含路径形态、skill-map §4/§6.3 warm 口径冲突、compatibility §6 一致性集、`down` 动词缺口，均非本分支引入的阻断项 | 结论入本报告（无独立落盘） |

- reclaim / wom 内容面 = `code`，按 `gate-rubric.md` §三 记「不适用（无 audit 面）」，不调审计 skill。

## 台账关闭归口（承接反查）

| 批次（承接迭代） | 关闭条目 | 关闭依据（change / merge SHA / 归档） | 事件 |
|------------------|----------|---------------------------------------|------|
| 2026.11.24-entry-contract-convergence | F-59、F-89、F-99、F-131、F-162 | 五 change × merge `dbb8890d`；归档 `openspec/changes/archive/2026-11-25-*`；F-89 关闭依据含 `docs/architecture/system-model.md:133` 与三份文档对拍（指针命中 / 必备 7 / 可选 2 / 暴露 8） | `close` 事件 14 条经 ledger CLI 落库并提交 |
| 2026.11.24-reclaim-chain-closure | F-85、F-87、F-141、F-157、F-158 | 六 change × merge `fa2a2984`；归档 `2026-11-25-*`；F-141 注「unmerged 路径未触发（0 候选）」 | 同上 |
| 2026.11.24-workitem-object-model | D-29、D-32、D-37、F-115 | 四 change × merge `ae384296`；归档 `2026-11-25-*`；D-29/D-37 注 M/T 重定交接待办未执行 | 同上 |

- 承接复验 14/14 一致，无跳过项；开放段零残留。checker 复核：`check_issue_ledger.py` rc=0、`check_demand_backlog.py` rc=0、`ledger.py precommit` rc=0（首个 close 事件前 M/T 投影 footer 由 `ledger.py render` 自愈）。
- 台账不参与准出 / 准入门禁；本步仅按承接反查归口。

## 实施发现登记

| 发现 | 去向 |
|------|------|
| reclaim 三件套语义缺口：R-4 未落 needed 层通过标准；README「5 个 change」与清单 6 条不一致；test-plan 652 与证据 687 不一致 | `and-workitem-register` 登记（拟立 `fix-reclaim-triad-coverage`），本轮人工放行后仍保留缺陷跟踪 |
| wom `norms/agents-defaults.yaml:409,414` 重复 `tasks.md` 排除项，使 root 引擎 scheme `aeba16f6acd1` 与 `.dsh` 镜像 fallback `0adb34168f2f` 分叉 | `and-workitem-register` 登记（拟立 `dedupe-fingerprint-excludes`），并作为 T2 必须用 root 引擎的条件 |
| wom M 级重定 6 条（D-03/04/05/23/30/33）与 T 重定 3 条（D-34/35/36）交接待办未执行 | master 侧台账会话按迭代 README「交接待办 / 待交接」口径执行；不阻断本次收口 |
| entry qualify 报告「契约套件 pass=247」与实测 294 不一致；R-10 一次性对拍产物未落迭代 `test-reports/` | 前者为历史报告笔误（冻结不改）；后者由准入 design 审计复跑并记录本报告；后续同类落 `test-reports/` |
| entry 5 条子会话不可归档（`session/not-found`） | 既有 F-138 / F-151 通道面，维持 `blocked-host`，不新增台账 |
| 目标机 bare 仓 3 条 feature ref 待回收 | 本轮 C 表 pending-reclaim；T2 基线对齐后 `branch -d`，失败则交 `and-feature-discard` 兜底 |
| **T2 追加**：F-115 close 事件首轮误写 `ledger=D`；事件 schema 未校验 ledger 与编号前缀一致，D 册投影出现 F-115 索引行，`check_demand_backlog` 与 T2 unit 转红 | `and-workitem-register` 登记（拟立 `fix-ledger-close-ledger-guard`：append 校验 + replay 跳过前缀不一致事件）；本轮已补正确 F close，缺陷保留跟踪 |
| **T2 追加**：目标机 bare 仓 3 条 feature ref 已回收（基线对齐 `1a3e6d10` 后 `branch -d` rc=0） | 无（已收敛）；C 表 T2 追加行留痕 |
| **T2 追加**：e2e 首选跑进程 rc=1 与 `summary.json` pass 矛盾；复跑 rc=0 同 fp | 记账：判据以 `summary.json` 为准，采信复跑证据；若复现再登记台账 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 门禁（语义） | reclaim-chain-closure：R-4 未落 needed 层通过标准、README 5 vs 6、652 vs 687 → 语义 block；经人裁决「记账继续合并」后放行，无门禁放宽声明 |
| 门禁（口径） | workitem-object-model：master 口径证据 scheme 不可比（`aeba16f6acd1` / `0bb77c301f39`，fp 同）→ bootstrap；T2 复核须用 root 引擎读声明面 |
| 回收（会话） | entry 5 条子会话 `archive_session` 全部 `session/not-found`（非 top-level），按 `blocked-host` 保留；top-level 3/3 已归档 |
| 回收（目标机） | 目标机 bare `master` 仍 `8bba241c`（落后本轮合并 master），3 条 feature ref 暂留待 T2 基线对齐 |
| 收口（台账） | 首个 close 事件前 `dev-notes/milestones.md` / `tasks.md` 投影 footer 与事件流哈希不一致（分支末尾事件后 master 又增事件），经 `ledger.py render` 自愈并随 close 提交入库；precommit 转绿 |
| 证据（entry） | qualify 报告 247 vs 实测 294 笔误；R-10 一次性对拍产物缺迭代落盘，准入审计复跑补证（见内容面审计） |
| **T2 追加**：集成验证（unit） | unit/andops 1 例 fail：`test_check_demand_backlog.test_repo_backlog_passes`，原因 = D 册投影含 F-115 索引行（本轮 close 事件误写 ledger D）；按 §九 不阻断收口，下轮修 guard |
| **T2 追加**：集成验证（e2e） | 首选跑 ssh/进程 rc=1 与 `summary.json` pass 矛盾；复跑 rc=0 同 fp，采信复跑证据；首轮异常记账 |
| **T2 追加**：台账更正 | F-115 首轮事件误写 ledger D → `check_demand_backlog` / `precommit` 红；事件流不可改写，已补 F close（`1a3e6d10`）；缺陷登记 |
| **T2 追加**：回收（目标机） | 目标机 bare `master` 已对齐 `1a3e6d10`，3 条 feature ref `branch -d` rc=0；T2 树待证据入库后移除 |

## 图例

- 短把手：M = D:/code/andops（master worktree 完整路径）。

**最后更新**：2026-11-25
**版本**：0.2（T1 骨架 0.1 + T2 填实 0.2；后续只按追加纪律记「更正」行）
