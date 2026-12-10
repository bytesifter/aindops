<!-- andops:snapshot from norms/core/classify-contract.md @ 9a95d79f9607 -->
﻿# 处置判定引擎契约（worktree_classify.py）
> 类型：**契约**

本文件是 `worktree_classify.py` 的处置判定口径契约，供 AI 引用核对，不内嵌默认常量。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 双信号模型

- **代码对象**（分支/worktree）由 git 状态驱动：已合并 master + 工作区干净 = 代码终端态
- **会话对象**（对话内容对 git 不可见）由会话闲置时间驱动：`time_updated` 距今 > `session_idle_days` = 会话过期
- 固化无条件：有可固化内容（未提交/游离未入主干提交）即固化，不等会话过期或 change 状态

## 处置类型

| 处置 | 判定 | 动作（skill 执行） |
|------|------|------|
| `solidify` | 有未提交工作，或游离态有未入主干提交（无条件，每次治理）；**或 master 工作区脏**（`owner="aind-feature-admit"`；in-progress change 不门控） | 固化链：提交 → 游离态落分支 → 合并 master→feature 同步 → 推送；**master 分支的收口动作见 `aind-feature-admit/references/integration-standards.md`（本引擎只出状态与归属，不复述动作）** |
| `cleanup` | 代码终端态：分支已合并+干净+change 非 in-progress（或孤儿已合并）；游离纯残留（干净+HEAD 已入 master + 会话过期/无会话） | 删 worktree + 删分支（+ 会话） |
| `recycle` | 未合并干净分支 + 会话过期/无会话；**或已合并+干净但 change in-progress 且会话过期/无会话**（复合判定，见「判定顺序」5）；**或纯会话对象**（master 非当前会话 / 游离会话）闲置超阈值 | 删 worktree+会话（保留分支）；**纯会话回收仅删会话**（豁免先固化后回收，见「纯会话对象」） |
| `keep` | 执行入口自保护 / 当前会话（会话 id 级） / change in-progress 分支（会话活跃）/ 未合并干净+会话活跃 / 非 feature 分支 / 游离纯残留+会话活跃 / 纯会话对象活跃 | 保留，报告原因 |
| `stuck` | 合并冲突未解决（dirty + in_merge） | 卡死，不处置，需人工介入 |
| `pending_merge` | 未合并干净分支（keep/recycle 的标注位），且携带的 changes 全为 `complete` | 待合并门禁判定；门禁通过后治理自动执行 feature→master 合并，未通过原因记入 `reasons` |

判定依据：spec「双信号驱动模型」「change 状态门控处置」「固化逻辑（无条件）」「代码对象终端态清理」「会话闲置回收」「未合并对象处置」「合并边界」。

## 判定规则

- **判定顺序**（每 worktree）：
  1. 执行入口（is_master）→ 干净 `keep`；**脏 → `solidify` + `owner="aind-feature-admit"`（收口动作见 aind-feature-admit 标准；in-progress change 不门控）**
  2. 合并冲突（dirty + in_merge）→ `stuck`
  3. **固化层（无条件）**：未提交工作或游离未入主干 → `solidify`
  4. **代码终端态层（git 驱动，不等会话）**：游离纯残留（会话过期/无）→ `cleanup`；分支已合并+干净+非 in-progress（或孤儿已合并）→ `cleanup`
  5. **change 门控（复合）**：分支**携带的任一 change** 为 in-progress → 并入会话信号：**已合并 master + 干净 + 会话过期/无会话 → `recycle`（保留分支）**；否则 `keep`（不 pending_merge）
  6. **未合并干净分支**：携带的 changes 全为 complete（或无携带）→ 会话活跃 `keep` + pending_merge；会话过期/无 `recycle` + pending_merge
- **纯会话对象**（第三类对象，`object_type="session"`）：worktree 与 feature 分支循环之后单独判定，仅 `keep`/`recycle` 两态——
  1. 当前会话（`gate.current_session` 会话 id 级）→ `keep`（无条件保护，即使闲置超阈值）
  2. master 目录非当前会话（`category="master"`）→ 闲置判定
  3. 游离会话（`category="orphan"` 或 directory 空 / 不属于任何 git worktree）→ 闲置判定
  - 非 master worktree 会话（`category="attached"`）不重复成行，由 worktree 对象处置
  - 闲置超阈值 → `recycle`（**纯会话回收**：仅 `opencode session delete`，不删 worktree/分支，豁免「先固化后回收」前提）；活跃 → `keep`
  - master worktree 对象保持 `keep` 且不再挂接会话（master 会话独立成行，解除 first-wins）
- **会话活跃判定**：`session_active(session)` = time_updated 距今 < `session_idle_days`（毫秒>10^12 自动转秒）；缺失/异常时间戳视为过期
- **孤儿分支**（无 change）：已合并 → 代码终端态 cleanup；未合并 → keep/recycle + pending_merge
- **游离态**：视为 feature 前置状态（落分支核心动作）；有提交未入主干 → solidify（落分支保提交）
- **change 归档判定**（第四类对象，`archives` 字段，供 `aind-feature-admit` 归档执行）：
  - 仅 `inventory.changes` 中 `status=complete` 的 change 进入归档判定；in-progress 等非 complete 不标
  - 关联分支（`correlations.change_to_branch` 的 branch）已合并 master（复用 `feature_branches[].merged_to_master`，缺失回退 git `merged_into_master`）或无关联分支 → `archive_ready: true`（可归档）
  - 关联分支未合并 master → `archive_ready: false` + `pending_merge: true`（待合并门禁判定，门禁通过后由 `aind-feature-admit` 合并，归档等待分支合入）
  - 判定数据复用 inventory 已有字段，不新增数据源

## 数据面三态与拒判（2026-11-16，change `fix-governance-dataplane-failopen`）

[必须] 处置前先读盘点 `data_plane`（字段语义见 `./inventory-contract.md`）；**依赖源非 `ok`** 时 [禁止] 出清理方向结论：

| 处置 | 依赖源 | 源非 ok 时 |
|---|---|---|
| `cleanup`（分支/worktree 代码终端态） | `changes`（in-progress 门控） | 降 `keep` + `undecidable: true` |
| `cleanup`（游离纯残留）/ `recycle` | `sessions` + `attribution`（涉及 change 门控时并 `changes`） | 降 `keep` + `undecidable: true` |
| `purge`（孤儿记录） | `sessions`（活跃落点阻断） | 降 `keep` + `undecidable: true` |
| `solidify` / `stuck` / `keep` / `pending_merge` | 无（git 状态驱动） | 不变 |

- `attribution=partial:<n>` 视同降级；旧输入缺 `data_plane` 按 `degraded:legacy-input`（默认拒判）。
- 拒判对象 `reason` 前缀「数据面退化（<源>=<三态>）→ 未可判（原判 <处置>：<原 reason>）」，`disposal` 闭集不变。
- 门禁（`worktree_gate.py`）与 change 三态判定（`worktree_branch_changes.py`）共用原因码 `changes_undecidable:<status>`（单一常量，[禁止] 各处自拼）。

## git 命令约束

全部 git 命令显式 `git -C <目录>` 锁定：分支已合并判定用 `-C <master_dir>`，游离 HEAD 祖先判定用 `-C <worktree_dir>`。

## 输入输出

- 输入：项目盘点 JSON（inventory 输出，含 `git_worktrees[].dirty/in_merge/is_master/merged_to_master`、`sessions[].time_updated`、`correlations.change_to_branch`）
- `--idle-days`：会话闲置阈值（**必传**；解析链见 aind-env-tidy skill：本次输入 > 项目 `<声明面根>/aindops.yaml` 的 `skills.aind-env-tidy.idle_days` > 兜底 2；本模块不内嵌常量）

```
{
  objects: [
    {
      object_type: "worktree" | "branch" | "session",
      directory, branch, detached, dirty, in_merge,
      is_master, active_session, session_id,
      is_current_session,         # 是否当前会话所在（R7 游离态切分依据）
      change, change_status,      # 主 change 及状态（首个；孤儿为 null）
      changes: [{change, status}], # 携带的 changes 列表（命名匹配 ∪ diff；支持一分支多 change）
      orphan: bool,
      merged_to_master,           # None 未判定 / bool
      disposal: "solidify"|"cleanup"|"recycle"|"keep"|"stuck",
      reason: string,
      pending_merge: bool,         # 待合并（门禁判定）
      reasons: [],                 # 未合并原因（默认空=待合并门禁判定回填；由 worktree_merge_check 判定结果填充）
      owner: string|null           # 归属 skill（master 工作区脏 → "aind-feature-admit"；其余 None）
      undecidable: bool            # 数据面退化拒判标记（默认 false；见「数据面三态与拒判」）
    }
  ],
  archives: [                      # change 归档判定（第四类对象，供 `aind-feature-admit`）
    {
      change: string,              # change 名
      status: "complete",          # 仅 complete 进入（in-progress 不标）
      branch: "feature/<change>" | null,   # 关联分支（无则 null）
      merged_to_master: bool | null,       # 分支合并状态（无分支为 null）
      archive_ready: bool,         # true=可归档；false=分支未合并不归档
      pending_merge: bool,         # 分支未合并标注（待合并门禁判定）
      reasons: [],                 # 未合并原因（默认空；由合并门禁判定结果填充）
      reason: string
    }
  ]
}
```

- `object_type="session"`：纯会话对象（master 非当前会话 / 游离会话），`is_master=false`、`branch=""`、`merged_to_master=null`；`orphan=true` 表示游离会话；仅 `keep`/`recycle` 两态。
- `archives`：独立于 `objects` 返回（不混入 worktree/branch/session 处置），change 归档判定数据复用 inventory 已有字段（changes / change_to_branch / feature_branches.merged_to_master），不新增数据源。

## 版本记录

- 2026-09-27：初版（五类分组 + 时间维度超龄）
- 2026-09-28：治理化改造（处置判定 solidify/cleanup/keep/stuck，去除年龄阈值）
- 2026-09-28：项目锚点改造（对象状态机、change 门控、pending_merge、孤儿标注）
- 2026-09-29：双信号模型改造（会话闲置判定、固化无条件、代码终端态分治、recycle 处置）
- 2026-09-29：纯会话治理（`object_type="session"`、会话 id 级当前会话保护、纯会话回收豁免固化前提、master 对象不吸收会话）
- 2026-09-29：master 工作区提交（is_master 分支脏判定 + 项目级 change 门控 + complete 锚点 → solidify/master_commit）
- 2026-09-29：change 归档执行（archives 字段：complete + 分支已合并/无分支 → archive_ready；未合并 → pending_merge；in-progress 不标）
- 2026-10-03：合并能力（pending_merge 标注新增 `reasons` 字段默认空，由合并门禁判定回填；归档等待分支合入口径更新）
- 2026-10-05：master 收口解耦（脏即 `master_commit=true`，退役 in-progress / 锚点硬门控；提交与发布分离：脏则 commit、领先则 push）
- 2026-10-05：多 change 门控（`change_by_branch` 单值→列表；分支携带任一 in-progress 即不 pending_merge；对象新增 `changes` 字段）
- 2026-10-06：复合处置（已合并+干净+in-progress+会话闲置 → `recycle`；change 门控并入会话信号；见 change compound-verdict-gates）
- 2026-10-07：master 收口动作移出引擎（`master_commit` → `owner="aind-feature-admit"`；动作归 aind-feature-admit；见 change harden-skill-contract-boundaries）
- 2026-11-16：数据面三态与拒判（`data_plane` 依赖矩阵；对象增 `undecidable`；原因码 `changes_undecidable:<status>`；见 change fix-governance-dataplane-failopen）

**相关文件**：`./base-definition.md`（价值序 / 不变量 / 委托边界）、`./gate-contract.md`（门禁规则）、`./inventory-contract.md`（盘点数据源）、./skills/_shared/worktree_classify.py（实现）

**最后更新**：2026-12-10
**版本**：1.1
