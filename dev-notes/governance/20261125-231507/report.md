# 集成收口报告 20261125-231507

- 时间：2026-11-25 23:15:07
- 应用：andops
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.2
- 执行入口指纹（entry_fingerprint）：G1 `allowed=true`；branch = `master`；worktree = `D:/code/andops`；host = 本机；session = `session-7f8ec1bc-5171-4649-bd1c-6a8af5abaf9c`
- 本轮性质：**单分支准入**——`feature/norm-tier-and-authority` 承载 6 条 change 合并归档；本轮改动命中门禁规则文件集，走 bootstrap 口径自指通道
- 快照说明：门禁判定于合并前 feature worktree（HEAD `2d3d0080`）；合并 `--no-ff` 产生 `bd1bc6f3`；本报告骨架落于其后

## 要点（先看这里）

- 本轮合并：1 个分支（norm-tier-and-authority，合计 6 条 change）；未合并：0
- 归档：6 个 change（`2026-11-25-*` 六目录）；收口提交 / 发布：T1 结构 + 骨架，已推送
- 需要你处理 / 异常：目标机 bare 仓 feature ref 待 T2 基线对齐后回收；活跃面旧布局路径残留（`.dsh/machines` / `deploy/envs` / `cli/templates` / `docs/reference/contracts` / `openspec/config.yaml` context）已记账并给登记去向；`align-norm-tiers` 24/26 为跨阶段任务，经人判放行
- **T2 追加**：集成验证全绿（部署 `check` = pass、unit 723 / cli 118、systest 29、e2e 1）；T2 证据 18 件已回传入库；目标机 bare feature ref、T2 ns 已回收
- **T2 追加（末次）**：T2 工作树 `master-t2-20261125-231507` 已按通道 2 回收；目标机仅剩 bare + 基准 `master` worktree（`094b4a27`）

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/norm-tier-and-authority | 2026.11.25-norm-tier-and-authority | align-defaults-hosts-readers, record-env-abandon-gap-anchor, relocate-input-note-rule, align-target-write-domains-authority, align-norm-tiers, widen-retired-name-scan | unit/systest/e2e 均 needed | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 过（bootstrap 通道；机械 `allowed=true`；语义 `recommended_disposition=allow`） | 已合并(--no-ff, `bd1bc6f3`，形态 ok) | 成功（随 T1 发布） |

- 门禁读面：`worktree_merge_check.py --dir <feature worktree> --branch feature/norm-tier-and-authority --profile delivery`（`--dir` 显式指向待判 feature worktree，未以 master 侧读计划与证据）；迭代由 README 页脚 `**分支**` 解析为 `2026.11.25-norm-tier-and-authority`，解析状态 `ok`。
- 判据顺序：三件套齐备（`docs_triad`）→ 迭代↔change 双向一致（`iteration_binding`，6/6、无孤儿 / 无声明了没做）→ task 完整性（只报数）→ config 目录结构 / 协议技术栈一致 → G3 证据兑现。`evidence_source` 逐层命中本迭代 `latest/`，无回落面。
- 计划表态与证据：三层 needed、无 `not_needed`。unit andops 723 pass / cli 118（116 pass + 2 skip）；systest andops 29 pass；e2e 1 pass；static `shell-syntax` rc=0。全部证据同代码指纹 `b6657969`、口径 `aeba16f6acd1`，`carrier=shared-runner` 与 `deploy/project.yaml` 一致。
- **bootstrap 通道三项留痕**（`gate-rubric.md` §五）：
  - ① 按分支口径判一次：`allowed=true`，分支口径 fp `b6657969`（scheme `aeba16f6acd1`）；
  - ② 双指纹留痕：分支 fp `b6657969` / master 合并前 fp `74545557`（同 scheme；差异仅合并前树未含 feature 提交）；
  - ③ 合并后 master 侧复核：在合并提交 `bd1bc6f3` 的独立树上复算，master 口径 fp = `b6657969`（与分支一致）；部署与全层验证由 T2 在推送后的 master 上执行。
  - **T2 追加**：T2 树（T1 归档 + lifecycle 更新后）fp `f361a0a3`、scheme 同；与分支 `b6657969` 的差异来自 T1 结构提交而非证据过期——T2 三层证据同 fp `f361a0a3`。
- 机器取值声明面信号（`machine_pinning`，advisory，非阻断）：items=[] / exempted_changes=[]，无阻断项。
- 任务完整性（只报数）：`align-defaults-hosts-readers` 4/4、`record-env-abandon-gap-anchor` 3/3、`relocate-input-note-rule` 4/4、`align-target-write-domains-authority` 3/3、`align-norm-tiers` 24/26、`widen-retired-name-scan` 5/5；`align-norm-tiers` 的 6.3 已由准出补齐、6.4 由本轮归档关闭 D-33，按 archive 阶段放行。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.25-norm-tier-and-authority | 全覆盖：R-1…R-11 ↔ D1–D9 ↔ unit/systest/e2e 三层判据（四套 checker + CLI 用例 / 入口契约套件 / 部署全动词演练） | 对齐 | `and-feature-assess` 五面 findings 全 pass（triad_chain / evidence_shape / task_judgment / content_face / waiver）；每条 R 有可观察判据，needed 层有逐层证据兑现；24/26 的两项为跨阶段任务，按 archive 放行 |

- 语义面判据来源：`_shared/references/gate-rubric.md` §三；机械面直接取引擎输出，未另造一套。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| align-defaults-hosts-readers | 过（三层 needed） | 已归档（`2026-11-25-align-defaults-hosts-readers`） | 项目不设 specs（`.gitkeep`） | 是（T1 结构提交） |
| record-env-abandon-gap-anchor | 过（三层 needed） | 已归档（`2026-11-25-record-env-abandon-gap-anchor`） | 同上 | 是 |
| relocate-input-note-rule | 过（三层 needed） | 已归档（`2026-11-25-relocate-input-note-rule`） | 同上 | 是 |
| align-target-write-domains-authority | 过（三层 needed） | 已归档（`2026-11-25-align-target-write-domains-authority`） | 同上 | 是 |
| align-norm-tiers | 过（三层 needed；24/26 经人判放行） | 已归档（`2026-11-25-align-norm-tiers`） | 同上 | 是 |
| widen-retired-name-scan | 过（三层 needed） | 已归档（`2026-11-25-widen-retired-name-scan`） | 同上 | 是 |

- 归档资格在合并**之后**重新求值：分支已并入 master，6 条 change 均满足；`align-norm-tiers` 的 2 项未完成任务为跨阶段交接，`openspec archive --yes` 归档 rc=0（告警「2 incomplete tasks」已在本报告留痕）。
- 归档先于收口提交执行；归档产物随 T1 结构提交（**仅本次产物路径**）入库。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: norm-tier-and-authority master 收口` | 成功（随 T1 发布） | T1 结构提交：归档产物 + `lifecycle.json` admit 更新；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261125-231507` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + lifecycle 更新 + 报告骨架）；HEAD 领先 `origin/master` 时发布；台账 close 事件由 ledger CLI 独立提交，随同一次发布推送。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass；`build` 零清单幂等；`up --env test --branch master` 确保 ns `andops-master`；隔离树 detached @ `c3fdccce`，未复用共享 master worktree |
| unit | 已执行 | andops 723 pass / cli 118（116 pass + 2 skip）；carrier=shared-runner；同 fp `f361a0a3` |
| integration（系统内） | 已执行 | andops 29 pass；同 fp `f361a0a3` |
| e2e | 已执行 | 整包 1 pass（build → up → check → smoke → recycle ×2 → 入口契约）；同 fp `f361a0a3` |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，三层全跑（`integration-standards.md` §八）；失败**不阻断收口**，仅出报告驱动新迭代。
- **T2 追加**：环境隔离 = 入口未暴露 `down`（`--help` 无该动词）→ 记「竞争环境」，本轮耗时不可作基线；`warm` 未暴露 → 不适用；`static` 非测试层，T2 不选。T2 工作树为 `101:/root/.andops/worktrees/andops/master-t2-20261125-231507`，checkout 于 `origin/master` `c3fdccce`。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| — | 无（按 `delivery` 全层执行，不继承计划表态） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | T2 证据入库前复跑（2026-11-25 23:30） |
| `check_norms.py` | rc=0（仓库根 `.`）/ rc=1（旧口径 `norms`） | 旧口径在四层布局下无 `norms/AGENTS.md`，属命令失效非树红；按当前布局以仓库根跑 rc=0，口径修正见实施发现 |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../skills/_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行；同源落 `dev-notes/feature/2026.11.25-norm-tier-and-authority/lifecycle.json`

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fb-norm-tier-and-authority | feature-branch | feature/norm-tier-and-authority | ephemeral | repo | admit | reclaimed | reclaim | -> | 远端 push origin --delete 回执 deleted；本地 --unset-upstream 后 branch -d（was 2d3d0080）；目标机 bare ref 见 target-branch-1 | null | null | null |
| remote-ref-norm-tier-and-authority | remote-ref | origin/feature/norm-tier-and-authority | ephemeral | repo | admit | reclaimed | reclaim | -> | push origin --delete 回执 deleted；还原线索 SHA 2d3d00801a18a93487db838e95df68f2fc63aece | null | null | null |
| local-wt-norm-tier-and-authority | local-worktree | D:/code/andops/.agents/worktrees/norm-tier-and-authority | ephemeral | repo | admit | reclaimed | reclaim | -> | 通道 1（tracked 0 dirty）；忽略件 .pytest_cache 5 件 / cli/node_modules 254 件 / __pycache__ 86 件（工具生成，tracked=0）；worktree remove rc=0；目录消失、注册消失；前置会话已归档 | null | null | null |
| target-wt-norm-tier-and-authority | target-worktree | 101:/root/.andops/worktrees/andops/norm-tier-and-authority | ephemeral | machine | admit | reclaimed | reclaim | -> | 通道 2：27 件逐件 same-path-equal（master 同路径 blob 相等）；skills/_shared/__pycache__ 5 件（工具生成，tracked=0，gitignore 覆盖，按 safety-redlines §三例外）；git clean 定向 → worktree remove rc=0；目录消失、注册消失 | null | null | null |
| target-branch-norm-tier-and-authority | feature-branch | 101:/root/.andops/repos/andops.git refs/heads/feature/norm-tier-and-authority | ephemeral | machine | admit | reclaimed | reclaim | -> | T2 基线对齐：bare master ff 1a3e6d10→c3fdccce；--unset-upstream 后 branch -d rc=0（was 07e7dc41） | null | null | null |
| ns-norm-tier-and-authority | k8s-ns | andops-feature-norm-tier-and-authority | ephemeral | machine | admit | reclaimed | reclaim | -> | 入口 recycle 四态：已回收=1 / 已不存在=0 / 不应删=0 / 删除失败=0 | null | null | null |
| image-tag-norm-tier-and-authority | image-tag | （零工作负载，候选空集） | ephemeral | machine | admit | not_applicable | reclaim | -> | 零工作负载项目，构建镜像清单空；recycle 镜像候选空集免采快照（判据精化） | null | 候选空集 | policy |
| session-dev-norm-tier-and-authority | session | session-0af75557-21e5-4e56-ab79-1cd7a2297173 | ephemeral | host | admit | archived | archive-session | -> | archive_session 已归档；检出清理 unknown（分支始终保留） | null | null | null |
| session-qualify-norm-tier-and-authority | session | session-f0da43df-3106-481b-a5c6-9e1b7e1516bf | ephemeral | host | admit | archived | archive-session | -> | archive_session 已归档（准出执行会话）；检出清理 unknown（分支始终保留） | null | null | null |
| docs-iter-2026.11.25 | iteration-docs | dev-notes/feature/2026.11.25-norm-tier-and-authority/ | durable | repo | admit | kept | report | -> | dev-notes/feature/2026.11.25-norm-tier-and-authority/ | null | null | null |
| ev-unit-andops | test-evidence | dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/latest/unit/andops/ | durable | repo | admit | promoted | promote | -> | summary.json status=pass（723 用例） | null | null | null |
| ev-unit-cli | test-evidence | dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/latest/unit/cli/ | durable | repo | admit | promoted | promote | -> | summary.json status=pass（118 用例，2 skip） | null | null | null |
| ev-systest-andops | test-evidence | dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/latest/systest/andops/ | durable | repo | admit | promoted | promote | -> | summary.json status=pass（29 用例） | null | null | null |
| ev-e2e | test-evidence | dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/latest/e2e/ | durable | repo | admit | promoted | promote | -> | summary.json status=pass（1 用例） | null | null | null |
| ev-checks-shell-syntax | test-evidence | dev-notes/feature/2026.11.25-norm-tier-and-authority/test-reports/latest/checks/shell-syntax.json | durable | repo | admit | promoted | promote | -> | shell-syntax rc=0 | null | null | null |
| chg-align-defaults-hosts-readers | active-change | align-defaults-hosts-readers | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-align-defaults-hosts-readers | null | null | null |
| chg-record-env-abandon-gap-anchor | active-change | record-env-abandon-gap-anchor | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-record-env-abandon-gap-anchor | null | null | null |
| chg-relocate-input-note-rule | active-change | relocate-input-note-rule | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-relocate-input-note-rule | null | null | null |
| chg-align-target-write-domains-authority | active-change | align-target-write-domains-authority | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-align-target-write-domains-authority | null | null | null |
| chg-align-norm-tiers | active-change | align-norm-tiers | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-align-norm-tiers；align-norm-tiers 24/26 经人判放行 | null | null | null |
| chg-widen-retired-name-scan | active-change | widen-retired-name-scan | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → archive/2026-11-25-widen-retired-name-scan | null | null | null |
| merge-master-norm-tier-and-authority | master-commit | bd1bc6f3ef30a71a5c67837f3bb591c3493b8332 | durable | repo | admit | promoted | merge | -> | worktree_merge_form.py --before verdict=ok；两父 = master@bad442a0 + feature@2d3d0080 | null | null | null |
| report-norm-tier-and-authority | report | dev-notes/governance/20261125-231507/report.md | durable | repo | admit | kept | report | -> | T1 骨架 + T2 填实（只追加） | null | null | null |
| t2-worktree-1 | target-worktree | 101:/root/.andops/worktrees/andops/master-t2-20261125-231507 | ephemeral | machine | admit | reclaimed | reclaim | -> | 18 件逐件 same-path-equal 对 origin/master `094b4a27`；skills/_shared/__pycache__ 5 件工具生成例外（tracked=0）；git clean 定向 → worktree remove rc=0；目录消失、注册消失；目标机仅剩 bare + master | null | null | null |
| t2-evidence-1 | test-evidence | dev-notes/governance/20261125-231507/evidence/ | durable | repo | admit | promoted | promote | -> | 18 件（latest 8 + runs 10）；逐件 sha256 与目标机相等；fp f361a0a3 / scheme aeba16f6acd1；随 T2 证据提交入库 | null | null | null |
| t2-ns-1 | k8s-ns | andops-master | ephemeral | machine | admit | reclaimed | reclaim | -> | e2e 全动词演练第 5 步 recycle ×2；事后 kubectl get ns 无 andops-master（NotFound） | null | null | null |

- 会话：`session-0af75557`（开发会话）与 `session-f0da43df`（准出执行会话）均经宿主 `archive_session` 归档；检出清理 `unknown`（分支始终保留），不当作工作树已删的证据。
- 目标机面：`target-wt` 通道 2 清理后 `worktree remove` rc=0，目录与注册行均消失；`target-branch` 待 T2 基线对齐后 `branch -d`。
- **T2 追加**：`target-branch-1` → `reclaimed`——目标机 bare `master` 由 `1a3e6d10` 快进至 `c3fdccce`，`--unset-upstream` 后 `branch -d` rc=0（was `07e7dc41`）；bare 仓仅剩 `master`。`t2-worktree-1` 处于 `pending-reclaim`（18 件证据已入库，待末次定向清理 + `worktree remove`）。`t2-ns-1` 已由 e2e 第 5 步 `recycle` ×2 回收，事后 `kubectl get ns` 无 `andops-master`。
- **T2 追加（末次）**：`t2-worktree-1` → `reclaimed`——18 件逐件 `same-path-equal` 对 `origin/master` `094b4a27`；`skills/_shared/__pycache__` 5 件工具生成例外（`tracked=0`、gitignore 覆盖）；定向 `git clean` → `worktree remove` rc=0（无 `--force`）；目录消失、注册消失，目标机仅剩 bare + 基准 master worktree。基准 master worktree 同步快进 `c3fdccce` → `094b4a27`。
- 忽略件取证：本地 / 目标机各树 `.pytest_cache` / `__pycache__` / `cli/node_modules` 均为工具生成、`tracked=0`、`.gitignore` 覆盖（文件级抽样），文件数见证据列；无人工内容。

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| — | — | — | — | 本轮无未合并对象（1/1 已合） |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.25-norm-tier-and-authority | code | 不适用（无 audit 面） | 不适用（无 audit 面） | — |

## 台账关闭归口（承接反查）

| 批次（承接迭代） | 关闭条目 | 关闭依据（change / merge SHA / 归档） | 事件 |
|------------------|----------|---------------------------------------|------|
| 2026.11.25-norm-tier-and-authority | F-40、F-47、F-48、F-49、F-62、F-104、F-125、F-130、F-144、D-33 | 六 change × merge `bd1bc6f3`；归档 `openspec/changes/archive/2026-11-25-*`；D-33 依据含根 `AGENTS.md` §二 四层表锚 | `close` 事件 10 条经 ledger CLI 落库并独立提交 |

- 承接复验 10/10 一致，无跳过项；开放段零残留。checker 复核：`check_issue_ledger.py` rc=0、`check_demand_backlog.py` rc=0、`ledger.py precommit` rc=0。
- 台账不参与准出 / 准入门禁；本步仅按承接反查归口 + 变更任务 6.4。

## 实施发现登记

| 发现 | 去向 |
|------|------|
| 活跃面旧布局路径残留：`.dsh/machines/101.env:33`、`.dsh/machines/115.env:35`、`deploy/envs/test.env:1`、`cli/templates/AGENTS.md.template:2`、`cli/templates/andops.yaml.template:2`、`docs/reference/contracts/norm-ownership.md:7` 仍指 `norms/AGENTS-*.md`；`openspec/config.yaml` context 的 norms / AGENTS-docs 行同型 | `and-workitem-register` 登记（拟立 `fix-norm-layout-residual-refs`；活读全仓旧路径并修模板 / 环境注释 / config context） |
| 目标机 bare 仓 `feature/norm-tier-and-authority` ref（尖端 `07e7dc41`） | 本轮 C 表 `pending-reclaim`；T2 基线对齐后 `branch -d`，失败交 `and-feature-discard` 兜底 |
| `integration-standards.md` §8.4 T2 证据门禁命令仍写 `check_norms.py norms`，四层布局下 `norms/` 无 `AGENTS.md` | `and-workitem-register` 并入上一条登记（`fix-norm-layout-residual-refs`；改为仓库根 `.`） |
| `align-norm-tiers` 6.3 / 6.4 为跨阶段任务（准出补三件套 / 准入关闭 D-33） | 已在准出与本轮归档闭环；tasks.md 计数 24/26 已留痕，不改写历史任务 |
| e2e 入口拒绝 `--async`（整项目一份语义） | 按 `closeout-orchestration.md` §二 记「不适用（async）」；e2e 证据同步执行 |

## 异常

| 停止点 | 原因 |
|--------|------|
| 门禁（任务完整性） | `align-norm-tiers` 24/26（6.3 / 6.4 跨阶段）；经人判按 archive 放行，无门禁放宽 |
| 回收（目标机） | 目标机 bare `master` 仍低于合并后 master，feature ref 暂留待 T2 基线对齐 |
| **记账**：活跃面旧路径残留 | 非门禁判定项；已给登记去向，不阻断本轮收口 |
| **T2 追加**：T2 证据门禁口径 | `check_norms.py norms` 在四层布局下 rc=1（根 `norms/` 无 `AGENTS.md`，属旧命令口径失效）；以仓库根 `.` 复跑 rc=0，非树红；修正去向见实施发现 |
| **T2 追加**：回收（目标机） | 已收敛：bare `master` 对齐 `c3fdccce`，feature ref `branch -d` rc=0（was `07e7dc41`）；`t2-ns` 已回收；`t2-worktree` 待末次移除 |
| **T2 追加**：证据回传 | 无异常——18 件逐件 sha256 与目标机相等；隔离树除 `EV_ROOT` 外无残留（`git status --porcelain -uall` 仅证据目录） |
| **T2 追加（末次）**：回收（T2 工作树） | 已收敛：18 件逐件 `same-path-equal` 对 `origin/master` `094b4a27`；`skills/_shared/__pycache__` 5 件工具生成例外；定向 `git clean` → `worktree remove` rc=0；目录 / 注册消失 |

## 图例

- 短把手：M = D:/code/andops（master worktree 完整路径）。

**最后更新**：2026-11-25
**版本**：0.3（T1 骨架 0.1 + T2 填实 0.2 + T2 收尾 0.3）
