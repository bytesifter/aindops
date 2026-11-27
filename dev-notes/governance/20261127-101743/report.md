# 集成收口报告 20261127-101743

- 时间：2026-11-27 10:17:43
- 应用：andops（projectID `3381949a6a784e6d7ad92b28025c45963eec03d0`）
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.2
- 执行入口指纹（entry_fingerprint）：G1 手工核验通过；branch = `master`；worktree = `D:/code/andops`；host = 本机；session = `session-5883d3ed-d88b-4be4-a944-12543082891d`（本会话）；调用方点名会话 = `session-f0da43df-3106-481b-a5c6-9e1b7e1516bf`（qualify 现场会话，回收阶段归档）
- 本轮性质：**单分支点名准入**——`feature/closeout-gate-consistency`（准出 / 准入门禁与三件套批，6 条 change）合并归档；该分支为 **gate-changing change**（自带 `worktree_merge_check.py` 绑定收窄修复 `05dbe5b3`，即上轮 F-175 的实质修复），走 bootstrap 通道
- 快照说明：门禁判定于合并前 feature worktree（HEAD `6be50d55`，证据 fp `afd3f0c9` 今晨 09:04-09:30 重跑）；合并前 master `before = f393f9b6`（隔夜并发会话台账事件 F-181，与本轮写入面不相交）；合并 `--no-ff` 产生 `536455bf`

## 要点（先看这里）

- 本轮合并：1 个分支（closeout-gate-consistency，6 条 change）；未合并：0
- 归档：6 个 change（`2026-11-27-*` 名册）；台账关闭归口 9 条（承接 8 条：F-63 / 163 / 77 / 102 / 149 / 150 / 78 / 161，另含非承接行 F-175 实质修复关闭）；checker 复绿
- 收口提交 / 发布：T1 结构 + 骨架 + 台账 9 笔，已推送
- 上轮门禁拦栈的收口：该分支昨日被 F-175 绑定回退假阳性拦截（唯一阻断），qualify 侧隔夜在批次内以 `scope-iteration-gates`（`05dbe5b3`）自修复——判定面收窄到当前迭代 + 页脚锚退出判定，今晨重跑三层证据（755 / 117+2skip / 29 / 1 + shell-syntax）后重入准入，本轮放行
- 需要你处理 / 异常：无目标塌事件；unit/cli 历史三轮 flaky（F-170 同族）第三轮 pass，qualify 侧已记账

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/closeout-gate-consistency | 2026.11.25-closeout-gate-consistency | fix-norms-root-arg, wire-triad-producer, define-session-handoff, check-stance-declaration, unify-change-list-separator, scope-iteration-gates（6 条） | unit / systest / e2e 均 needed | 迭代=ok / R=ok / D=ok / T=ok / 互引=ok | 过（分支口径机械 `allowed=true`；语义 `allow`；bootstrap 留痕） | 已合并(--no-ff, `536455bf`，形态 ok) | 成功（随 T1 发布） |

- 门禁读面（**双口径**，bootstrap ①）：
  - **分支口径**：`<feature worktree>/skills/_shared/worktree_merge_check.py --dir <feature worktree> --branch feature/closeout-gate-consistency --iteration 2026.11.25-closeout-gate-consistency --profile delivery` → **`allowed=true`**（绑定收敛到本迭代、无 undeclared；四层证据 pass；reverify=null）；
  - **master 旧引擎对照**：`skills/_shared/worktree_merge_check.py` 同参 → `allowed=false`（同款 F-175 假阳性「声明了没做」×10）——判定面修复**随本分支交付**（`05dbe5b3`，批次内 change `scope-iteration-gates`），旧引擎对含自身修复的分支恒假阻断，正是 bootstrap 通道（gate-changing change）的存在理由。
- 判据顺序：三件套齐备（全 ok）→ 绑定（携带 6 与声明 6 双向一致、无孤儿）→ 任务完整性（**35/35 全勾**，6/6 complete，无需人判）→ G3 证据兑现（四层 + static 全 pass）。`evidence_source` 五个证据单元全部命中本迭代 `test-reports/latest/`。
- 计划表态与证据（以 `summary.json` 为准）：unit/andops **755 pass**（736→755，随 master 合入增量）、unit/cli **117 pass + 2 skip**、systest/andops **29 pass**、e2e **1 pass**、static `shell-syntax` **rc=0**；全族同代码指纹 `afd3f0c9…`、口径 `aeba16f6acd1`，carrier=shared-runner，时间线 09:04→09:30 单调。qualify 记账：unit/cli 首两轮 fail 属 F-170（同指纹失败集漂移，git spawn 链），第三轮 pass——本轮采信第三轮证据（同 fp 三轮，failure 集随机漂移与 F-170 定性一致）。
- **bootstrap 通道三项留痕**（touched：`worktree_merge_check.py` / `gate-rubric.md` / `verify-standards.md`）：
  - ① 按分支口径判一次：`allowed=true`，分支 fp `afd3f0c9…`（scheme `aeba16f6acd1`）；
  - ② 双指纹留痕：分支 fp `afd3f0c9…` / master 合并后 fp `afd3f0c9…`——**完全一致**（`git diff 6be50d55..536455bf` 为空：before `f393f9b6` 已在隔夜被分支的 `68ab6156` 同步合入，合并树逐字节等于分支树）；
  - ③ 合并后 master 侧复核：同一棵树、同一引擎产出同一 fp，自指解除；部署与全层验证由 T2 在推送后的 master 上执行。
- 机器取值声明面信号（`machine_pinning`，advisory，非阻断）：items=2（`define-session-handoff` proposal:7 / design:7 的 `blocked-host` 措辞），`dated` 全 false；exempted_changes=[]。
- AI 门禁层语义检查：证据均入口收证派生（timing/carrier/counts 齐备）；755 例 unit 含新引擎 parity 用例（引擎自身修复被回归面覆盖）；evidence-shape 无手写嫌疑、无形状矛盾。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.25-closeout-gate-consistency | 全覆盖：R-1..R-7 ↔ D1..D9 技术决策 ↔ 三层通过标准（含 binding 收窄断言与 C 表过滤） | 对齐 | 准入时刻重判：三件套互引可检、链覆盖无缺口；本批 6 change 交付面（命令口径 / 生产者接线 / 会话口径 / 表态核对 / 分隔符 / 判定面收窄）与 R 链一一对应 |

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| fix-norms-root-arg | 过（任务 6/6） | 已归档（`2026-11-27-fix-norms-root-arg`） | 项目不设 specs | 是（T1 结构提交） |
| wire-triad-producer | 过（5/5） | 已归档（`2026-11-27-wire-triad-producer`） | 同上 | 是 |
| define-session-handoff | 过（4/4） | 已归档（`2026-11-27-define-session-handoff`） | 同上 | 是 |
| check-stance-declaration | 过（6/6） | 已归档（`2026-11-27-check-stance-declaration`） | 同上 | 是 |
| unify-change-list-separator | 过（7/7） | 已归档（`2026-11-27-unify-change-list-separator`） | 同上 | 是 |
| scope-iteration-gates | 过（7/7） | 已归档（`2026-11-27-scope-iteration-gates`） | 同上 | 是 |

- 归档资格合并后复判：分支已并入（`536455bf`）、任务 35/35 全勾；`openspec archive --yes` 6/6 rc=0，`openspec validate --all` rc=0（第二道防线）。
- 台账关闭归口：承接反查命中 8 行（F-63 / 163 / 77 / 102 / 149 / 150 / 78 / 161，`承接:` = 本迭代）+ 非承接行 F-175（上轮登记，实质修复随本合并落地）共 **9 条 close**；F-78 / F-161 按「已交付(原 change `ceb1eb74` / `e6a318e6`)」关闭（迭代 README 弃用注记）；`check_issue_ledger` / `check_demand_backlog` 复核 rc=0。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: closeout-gate-consistency master 收口` | 成功（随 T1 发布） | T1 结构提交：归档产物（6 目录迁入 + changes/ 移除）；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261127-101743` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**；台账 9 笔由 ledger CLI 独立落库（F-176 记录在案：append 不推送），随本轮发布一并推送；HEAD 领先 `origin/master` → 发布。
- 工作区存留非本轮产物（不纳入提交）：`.dsh/.andops-manifest.json` 改动 + `.dsh/tmp-*` 5 项未跟踪件（上一 dispatch 会话滞留物，交 `and-env-tidy` 清理审计，同域 F-171）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 已执行 | `check --json` overall=pass；`build` 零清单幂等；`up --env test --branch master` 确保 ns `andops-master`；隔离树 detached @ `18abdd44`（origin/master），未复用共享 master worktree |
| unit | 已执行 | andops **755 pass**（755/755）；cli 首轮 **fail（2 例）→ 补跑第 1 轮 pass**（F-170 同款 spawn 链漂移，失败集随机）；全层 fp `14e69dce`，carrier=shared-runner |
| integration（系统内） | 已执行 | andops **29 pass**；同 fp `14e69dce` |
| e2e | 已执行 | 整包 **1 pass**（build → up → check → smoke → recycle ×2 → 入口契约；同步执行）；同 fp `14e69dce` |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，`delivery` 全层（env=auto）；失败不阻断收口。

- **T2 追加（口径）**：环境隔离 = 入口未暴露 `down` → 记「竞争环境」，本轮耗时不可作基线；`warm` 未暴露 → 不适用。`test` 提交与收证按缺省派生 ns `andops-detached-<fp 前 7>` 同口径配对（`--branch master` 仅用于 `up` 部署面）。
- **T2 追加（unit/cli 三轮记账）**：首轮 fail（115/117，2 例失败）、补跑第 1 轮即 pass——与 F-170（在册，shared-runner 并发下 Node spawn 链间歇失败、失败集随机漂移）定性一致；两轮证据全部入库（runs/ 逐目录），供复算。
- **T2 追加（收证回传验收三项）**：闭集 24=24；逐件 md5 相等 24/24；目标隔离树 `git status --porcelain -uall` 除本轮证据面外 **0 改动**。一次性域 `14e69dce` 用后即清。
- **T2 追加（回收终态）**：feat1 派生对象全收敛——目标机工作树通道 2（45 件逐件取证：44 EQ + 4 `.handle` 工具生成物（句柄值在 C 表 durable 行）+ `__pycache__` 白名单 tracked=0）restore + 白名单 clean 后 status 0、remove rc=0；bare 分支 ref 基线对齐（`48e662fd`→`18abdd44`，ff-only）后 `branch -d` rc=0（was `68ab6156`）；本地 `--unset-upstream` 后 `branch -d` rc=0（was `6be50d55`）、git 注册移除；本地空壳目录节点被占用删不掉（`blocked-shell`，内容 0 件——`worktree_shell_clean.py` 首次真实调用即崩溃，登记 F-182；手工退避 3 次失败）→ 交 `and-feature-discard` 兜底；会话 `f0da43df` 调用方点名 `archive_session` 已归档（检出清理 unknown，分支始终保留）。终态详见 C 表追加行与 `lifecycle.json`（30 行全终态）。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| （空——按 `delivery` 全层执行，不继承计划表态） | | | |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | rc=0 | 2026-11-27 10:55（T2 证据入库前复跑，含本轮 9 close + F-182 register 后） |
| `check_norms.py`（`.`） | rc=0 | 仓库根口径；2026-11-27 10:55 |
| `check_core_snapshot.py` | rc=0 | OK（权威对拍；快照 19 件，10:55） |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `lifecycle-object-contract.md` §四）；同源落 `dev-notes/feature/2026.11.25-closeout-gate-consistency/lifecycle.json`（qualify 27 行，本表收录 admit 视角主干行，终态在 T2 追加块回写）

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fb-closeout-gate-consistency | feature-branch | feature/closeout-gate-consistency | ephemeral | repo | admit | pending-reclaim | merge | reclaim | 远端已删（[deleted]，还原线索 `6be50d55`）；本地分支待删 | null | null | null |
| merge-536455bf | commit | 536455bf | ephemeral | repo | admit | promoted | merge | -> | 双亲 `f393f9b6` + `6be50d55`；形态 ok；合并树=分支树（diff 空），双指纹同值 `afd3f0c9` | null | null | null |
| session-qualify-f0da43df | session | session-f0da43df-3106-481b-a5c6-9e1b7e1516bf | ephemeral | host | admit | pending-archive | gate | archive-session | 调用方点名；回收阶段 archive_session 直驱 | null | null | null |
| twt-closeout-gate-consistency | target-worktree | 101:/root/.andops/worktrees/andops/closeout-gate-consistency | ephemeral | machine | admit | pending-reclaim | gate | reclaim | 基线对齐后 remove（HEAD 05dbe5b3，落后分支尖端，不影响移除） | null | null | null |
| ns-closeout-gate-consistency | k8s-ns | andops-feature-closeout-gate-consistency | ephemeral | machine | admit | reclaimed | reclaim | -> | e2e 内 recycle ×2 幂等回收，终态消失（qualify 侧已收口） | null | null | null |
| ev-unit-andops | test-evidence | …/test-reports/latest/unit/andops | durable | repo | admit | promoted | promote | -> | 755 pass；fp `afd3f0c9` 随合并入库 | null | null | null |
| ev-unit-cli | test-evidence | …/test-reports/latest/unit/cli | durable | repo | admit | promoted | promote | -> | 117 pass + 2 skip | null | null | null |
| ev-systest-andops | test-evidence | …/test-reports/latest/systest/andops | durable | repo | admit | promoted | promote | -> | 29 pass | null | null | null |
| ev-e2e | test-evidence | …/test-reports/latest/e2e | durable | repo | admit | promoted | promote | -> | 1 pass | null | null | null |
| ev-checks-shell-syntax | test-evidence | …/test-reports/latest/checks/shell-syntax.json | durable | repo | admit | promoted | promote | -> | rc=0 | null | null | null |
| chg-fix-norms-root-arg 等 6 行 | active-change | 6 条（见归档表） | ephemeral | repo | admit | archived | archive | -> | archive 6/6 rc=0；validate rc=0 | null | null | null |
| docs-iter-2026.11.25-closeout-gate-consistency | iteration-docs | dev-notes/feature/2026.11.25-closeout-gate-consistency | durable | repo | admit | promoted | archive | -> | 三件套 + 证据 + 报告随 T1 入库 | null | null | null |
| image-tag-zero-workload | image-tag | （零工作负载，候选空集） | ephemeral | machine | admit | not_applicable | reclaim | -> | 候选空集免采快照 | null | 候选空集 | policy |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无——本轮唯一点名对象已合并） | | | | |

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.25-closeout-gate-consistency | code | 不适用（无 audit 面） | 按 `gate-rubric.md` §三 code 面口径：本轮机器判定按「不适用（无 audit 面）」记 | — |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无停止——本轮无目标塌事件） | |
| 记账项 | unit/cli 三轮 flaky（F-170 同族）：qualify 侧首两轮失败集漂移、第三轮 pass；本轮采信第三轮同 fp 证据，F-170 在册待修 |
| 记账项 | 台账 append 不推送（F-176 在案）：9 笔 docs(ledger) 提交随本轮发布统一推送 |
| 记账项 | 隔夜并发台账写入（F-181，`f393f9b6`）：非本轮 actor；已随分支隔夜同步（`68ab6156`）吸收，合并树与分支树 diff 为空 |
| 记账项 | master 工作区滞留上一 dispatch 会话临时件（`.dsh/tmp-*` 5 项未跟踪 + `.andops-manifest.json` 改动）：非本轮产物不纳入提交，交 `and-env-tidy` 清理审计 |

## 图例

- 短把手：M = D:/code/andops（完整路径只在图例出现一次）。

---

**最后更新**：2026-11-27
**版本**：0.2（T2 追加：集成验证四行填实 + 证据门禁 + 回收终态；T1 判定未改写）
