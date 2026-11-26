# 集成收口报告 20261126-142045

- 时间：2026-11-26 14:20:45
- 应用：andops
- 执行入口：M（D:/code/andops，master worktree）
- 受众面：人读面 = 要点+动作小节+节尾说明段；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 集成标准版本：integration-standards.md v3.2
- 执行入口指纹（entry_fingerprint）：G1 手工核验通过；branch = `master`；worktree = `D:/code/andops`；host = 本机；session = `session-3fe7b3a3-fd87-4e6a-9c1c-99b7f3834def`（调用方点名，回收阶段归档）
- 本轮性质：**单分支准入**——`feature/align-norm-four-layers` 承载 1 条 change 合并归档；本轮改动命中门禁规则文件集（`worktree_merge_check.py` / `gate-rubric.md` / `evidence-contract.md`），走 bootstrap 口径自指通道
- 快照说明：门禁判定于合并前 feature worktree（HEAD `d386300e`）；合并 `--no-ff` 产生 `65d095c2`；本报告骨架落于其后

## 要点（先看这里）

- 本轮合并：1 个分支（align-norm-four-layers，1 条 change）；未合并：0
- 归档：1 个 change（`2026-11-26-align-norm-four-layers`）；收口提交 / 发布：T1 结构 + 骨架，已推送
- 需要你处理 / 异常：assess 三条 warn（F-1 qualify 侧计数写反已勘误、F-2 systest 层证据对应断裂、F-3 e2e 层内容错位）已登记实施发现并给去向；`feature/closeout-gate-consistency` 未推送（git 状态类），回 `and-feature-qualify` 固化；`evidence-reclaim-chain` 为在途批次载体（8 条台账承接），本轮不回收
- **T2 追加**：集成验证全绿（部署 `check` = pass；unit 723 / cli 119、systest 29、e2e 1）；T2 证据回传入库；回收全链终态达成

## 合并门禁与合并

| 分支 | 迭代 | change | 计划表态 | 三件套（`docs_triad`） | 门禁结果 | 合并结果 | 推送 |
|------|------|--------|---------|----------------------|---------|---------|------|
| feature/align-norm-four-layers | 2026.11.26-align-norm-four-layers | align-norm-four-layers | unit/systest/e2e 均 needed | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | 过（bootstrap 通道；机械 `allowed=true`；语义 `recommended_disposition=allow_with_notes`） | 已合并(--no-ff, `65d095c2`，形态 ok) | 成功（随 T1 发布） |

- 门禁读面：`worktree_merge_check.py --dir <feature worktree> --branch feature/align-norm-four-layers --ref feature/align-norm-four-layers --iteration 2026.11.26-align-norm-four-layers --change align-norm-four-layers`（`--dir` 显式指向待判 feature worktree）；合并前形态 `verdict=pending`，合并后 `--before` 复核 `verdict=ok`（双亲 `fd9ee3af` + `d386300e`）。
- 判据顺序：三件套齐备（`docs_triad` 全 ok）→ 迭代↔change 双向一致（`iteration_binding` ok，携带集与声明双向一致、无孤儿）→ task 完整性（33/33 全勾，报数通过）→ G3 证据兑现（三层全 pass）。`evidence_source` 逐层命中本迭代，无回落面。
- 计划表态与证据：三层 needed、无 `not_needed`。实测计数（以 `summary.json` 为准）：unit/andops 723 pass、unit/cli 119（117 pass + 2 skip）、systest/andops 29 pass、e2e 1 pass；static `shell-syntax` rc=0。全族证据同代码指纹 `4f3ca432…`、口径 `aeba16f6acd1`。
- **bootstrap 通道三项留痕**（`gate-rubric.md` §五）：
  - ① 按分支口径判一次：`allowed=true`，分支口径 fp `4f3ca432…`（scheme `aeba16f6acd1`）；
  - ② 双指纹留痕：分支 fp `4f3ca432…` / master 合并后 fp `4f3ca432…`（同 scheme，二者完全一致——合并未引入树内容差异）；
  - ③ 合并后 master 侧复核：在合并提交 `65d095c2` 的树上复算，master 口径 fp = `4f3ca432…`（与分支一致）；部署与全层验证由 T2 在推送后的 master 上执行。
  - 引擎改动专项复核（assess F-5）：`gate-rubric.md` / `evidence-contract.md` 仅快照源哈希更新与元数据补齐，`worktree_merge_check.py` 仅 `_DEFAULTS_REL` 取值路径对齐四层归位（兜底 excludes 同值、parity 有测试守卫），无门禁放宽、无规避之嫌。
- 机器取值声明面信号（`machine_pinning`，advisory，非阻断）：items=[] / exempted_changes=[]，无阻断项。
- 任务完整性（只报数）：`align-norm-four-layers` 33/33 全勾，无跨阶段任务，无需人判。

## 三件套语义对齐（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.26-align-norm-four-layers | 覆盖带 3 条 warn：R 链整体对齐（R-1…R-8 ↔ 决策 ↔ 三层判据）；F-2 systest 层证据内容与计划通过标准错位（六检查器 exit 0 落 apply 期 closeout-assertions，未绑最终指纹）；F-3 e2e 层执行内容与计划表态双向错位（迁移演练 vs 部署演练） | 对齐（带注记） | `and-feature-assess` 八项 findings：无 blocker，`recommended_disposition=allow_with_notes`；实质覆盖由最终 fp 的 723 条共享 pytest（内含检查器行为回归）与 cli 迁移单测、119 用例承载；三条 warn 转实施发现登记（见「实施发现去向」） |

- 语义面判据来源：`_shared/references/gate-rubric.md` §三–§五；机械面直接取引擎输出，未另造一套。
- F-1 勘误（qualify 侧报告转写错误）：`qualify-report.md` 与迭代 `lifecycle.json` 证据行把 unit/systest 计数正好写反（称 unit 29 / systest 723）；证据面 `summary.json` 实测 unit/andops=723、systest/andops=29，本轮报告与 lifecycle.json 均按实测勘误留痕，证据文件本身无错。

## 变更归档

| change | 合并门禁(计划表态) | 归档结果 | spec 合并 | 随 master 提交入库 |
|--------|------------------|----------|-----------|--------------------|
| align-norm-four-layers | 过（三层 needed；33/33） | 已归档（`2026-11-26-align-norm-four-layers`） | 项目不设 specs（`.gitkeep`） | 是（T1 结构提交） |

- 归档资格在合并**之后**重新求值：分支已并入 master（`65d095c2`）、change 任务 33/33 全勾，均满足；`openspec archive --yes` rc=0，`openspec validate --all` rc=0（归档后无 items）作第二道防线。
- 归档先于收口提交执行；归档产物随 T1 结构提交（**仅本次产物路径**）入库。

## master 收口提交与发布

| 目录 | commit message | 推送 | 备注 |
|------|----------------|------|------|
| M | `integrate: align-norm-four-layers master 收口` | 成功（随 T1 发布） | T1 结构提交：归档产物 + `lifecycle.json` admit 更新；hash 由 git log 提供，不写入报告 |
| M | `docs(admit): 集成收口报告骨架 20261126-142045` | 成功（随 T1 发布） | T1 报告骨架提交：本报告随此提交入库，T2 只追加 |

- 收口判定：提交仅限**本次运行产物**（归档产物 + lifecycle 更新 + 报告骨架）；HEAD 领先 `origin/master` 时发布；台账无本迭代承接行，关闭归口步骤跳过（不阻断）。

## master 集成验证结果

| 项 | 状态 | 结果 |
|----|------|------|
| 部署（`--branch`=master） | 未执行(待 T2) | <原因位> |
| unit | 未执行(待 T2) | <原因位> |
| integration（系统内） | 未执行(待 T2) | <原因位> |
| e2e | 未执行(待 T2) | <原因位> |

- 集成验证在合并 / 归档 / 收口提交与发布**之后**执行，`delivery` 全层；失败**不阻断收口**，仅出报告驱动新迭代。

### T2 豁免（独立人工确认）

| 层 | 理由 | 确认人 | 时间 |
|----|------|--------|------|
| — | 无（按 `delivery` 全层执行，不继承计划表态） | — | — |

### T2 证据门禁

| checker | 结果 | 备注 |
|---------|------|------|
| `check_issue_ledger.py` | 待 T2 | <红因 / -> |
| `check_norms.py` | 待 T2 | <红因 / -> |
| `check_core_snapshot.py` | 待 T2 | <红因 / -> |

## 生命周期对象清单

> **C 表**（唯一运行清单；权威 = `../../skills/_shared/references/lifecycle-object-contract.md` §四）：本轮全部对象的实例行；同源落 `dev-notes/feature/2026.11.26-align-norm-four-layers/lifecycle.json`

| object_id | object_type | identity_value | lifetime | owner | stage | state | last_action | next_action | evidence | blocked | skip_reason | skip_authority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fb-align-norm-four-layers | feature-branch | feature/align-norm-four-layers | ephemeral | repo | admit | pending-reclaim | merge | reclaim | merge --no-ff `65d095c2` 形态 ok；pending 本地分支回收 | null | null | null |
| merge-align-norm-four-layers | commit | 65d095c2 | ephemeral | repo | admit | promoted | merge | -> | 双亲 `fd9ee3af` + `d386300e`；bootstrap master 口径 fp=4f3ca432 与分支一致 | null | null | null |
| commit-1456433e | commit | 1456433e | ephemeral | repo | admit | promoted | merge | -> | 验证产物提交随 merge `65d095c2` 入 master | null | null | null |
| remote-ref-align-norm-four-layers | remote-ref | origin/feature/align-norm-four-layers | ephemeral | repo | admit | pending-reclaim | merge | reclaim | 尖端 `d386300e`；pending push --delete（SHA 还原线索入报告） | null | null | null |
| local-wt-align-norm-four-layers | local-worktree | D:/code/andops/.agents/worktrees/align-norm-four-layers | ephemeral | repo | admit | pending-reclaim | merge | reclaim | pending 会话归档 + 内容可还原判定后 remove | null | null | null |
| target-wt-align-norm-four-layers | target-worktree | 101:/root/.andops/worktrees/andops/align-norm-four-layers | ephemeral | machine | admit | pending-reclaim | merge | reclaim | @ `c945ea6a`；pending 基线对齐后 remove | null | null | null |
| target-branch-align-norm-four-layers | feature-branch | 101:/root/.andops/repos/andops.git refs/heads/feature/align-norm-four-layers | ephemeral | machine | admit | pending-reclaim | merge | reclaim | pending 基线对齐后 branch -d（upstream 探测先行） | null | null | null |
| ns-align-norm-four-layers | k8s-ns | andops-feature-align-norm-four-layers | ephemeral | machine | admit | pending-reclaim | merge | reclaim | pending 入口 recycle --env test --branch feature/align-norm-four-layers | null | null | null |
| image-tag-align-norm-four-layers | image-tag | （零工作负载，候选空集） | ephemeral | machine | admit | not_applicable | reclaim | -> | 零工作负载项目，构建镜像清单空；候选空集免采快照 | 候选空集 | null | policy |
| chg-align-norm-four-layers | active-change | align-norm-four-layers | ephemeral | repo | admit | archived | archive | -> | openspec archive rc=0 → `archive/2026-11-26-align-norm-four-layers`；validate rc=0 | null | null | null |
| ev-align-norm-four-layers | test-evidence | dev-notes/feature/2026.11.26-align-norm-four-layers/test-reports | durable | repo | admit | pending-promote | gate | promote | G3 全层 pass（fp=4f3ca432）；计数勘误见 F-1（summary.json 为准） | null | null | null |
| docs-iter-2026.11.26 | iteration-docs | dev-notes/feature/2026.11.26-align-norm-four-layers | durable | repo | admit | promoted | archive | -> | 三件套 + 报告随 T1 入库；change 已归档 | null | null | null |

## 未合并（原因）

| 分支 | 迭代 | change | 计划表态 | 未合并原因 |
|------|------|--------|----------|-----------|
| （无——本轮无门禁拦下对象） | | | | |

- `feature/closeout-gate-consistency` 未进入门禁判定：其领先 master 8 提交但**未推送**（无 upstream），不满足「已准出、已推送」准入前置；属 git 状态类，由固化链自愈，[禁止] 列为未合并质量类原因——去向：回 `and-feature-qualify` 补固化（提交推送 + 三件套齐备）后再准入。
- `feature/evidence-reclaim-chain` 与 master 同尖端（无领先提交）：为 2026.11.25 批次派发的**在途载体**（台账 F-61/71/74/75/80/84/86/100 承接 `2026.11.25-evidence-reclaim-chain`），有归属、非残留，本轮不动（本地 worktree 与分支保留）。

## 内容面审计

| 迭代 | 内容面 | 审计 skill | 结论 | 报告路径 |
|------|--------|-----------|------|----------|
| 2026.11.26-align-norm-four-layers | code | 不适用（无 audit 面） | 按 `gate-rubric.md` §三 code 面口径：本轮机器判定按「不适用（无 audit 面）」记 | — |

## 实施发现去向

> 收口中发现的本批之外的既有缺口，逐条带去向（交 `and-workitem-register` 登记）。

| 编号 | 发现 | 去向 |
|------|------|------|
| F-1（本轮 assess） | qualify 侧报告计数写反（unit/systest 对调；qualify-report.md 与迭代 lifecycle.json 同源） | 交 `and-workitem-register` 登记报告转写校验缺口 |
| F-2（本轮 assess） | systest 层证据内容与计划通过标准错位：六检查器 exit 0 落 apply 期 closeout-assertions（未绑最终指纹），systest 层证据为正交 shell 套件；共享套件计数 692→723 漂移 | 交 `and-workitem-register` 登记「检查器行为回归纳入对应层证据根」 |
| F-3（本轮 assess） | e2e 层执行内容与计划表态双向错位：计划为迁移演练、执行为部署域全动词演练；迁移幂等证明由 apply 期断言与 cli 迁移单测承载，e2e summary 无 timing 与原始日志 | 交 `and-workitem-register` 登记「e2e 证据原始件完整性与计划-执行对齐」 |
| F-8（本轮 assess，info） | `norms_resolver.py:68-70` docstring 旧层名滞后（逻辑已迁移） | 交 `and-workitem-register` 登记（低代价注释修正） |

## 异常

| 停止点 | 原因 |
|--------|------|
| （无） | |

## 图例

- 短把手：M = D:/code/andops（完整路径只在图例出现一次）。

---

**最后更新**：2026-11-26
**版本**：0.1（T1 骨架；T2 只追加）
