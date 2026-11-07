# and-worktree-audit 价值盘点标准（skill 内部唯一权威）

本文件是 `and-worktree-audit` 的判定标准唯一权威：在途定义、看板与双轴判据、非价值对账清单、合成口径（活跃取源映射 + L2.5 证据预消化）、报告三块口径、只读红线。运行时 [必须] 依本文件判定，[禁止] 发明标准外分类。

> 引用基准：AndOps 仓库根。判定依据的事实基础：`openspec/changes/add-worktree-audit-skill/proposal.md`「Why」四个陷阱 + 2026-11-06 手工盘点校准集（7 个在盘现场 + 10 条幽灵注册记录，现场名随判据标注）+ 2026-11-06 正式轮（`dev-notes/analysis/20261106-worktree-audit-full-run.md`）。运行时裁决依 `../../_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）。

## 一、在途与价值定义（唯一口径）

**在途 = 未完成 × 活跃（判据见 §三）；看板头条直接回答「什么还在途」，零在途即可空一行结论。**

- 「未收口」而非「未完成」：已完成未合并的现场（任务全勾、证据齐全）往往是最该先跑的——校准集锚点 `add-runner-go-image`（陷阱 1），对应看板分组「已完成待落地」。
- 「未被 master 取代」：未合并不等于在途，被取代的留档不是在途工作——锚点 `feature/rebind-andops-115-draft`（陷阱 2），对应双轴「值得？」的否决臂。
- 象限与标注是**处置分类**，[禁止] 引入严重度 / 优先级分级（对齐 `../and-norm-audit/` 纪律）。

## 二、判定流水线

```
L0 采集（脚本，_shared/worktree_inventory.py 扩展字段）
L1 状态排除（机械，判据见 §四 E 清单）
L2 master 归档核销（机械，双判据，见 §四 E4 与独立模块）
L2.5 证据预消化（只读机械层，mismatch 四分类，判据见 §5.3；仅真未知上送）
L3 在途看板与价值判定（AI，判据见 §三 / §5.1 / §5.2）
```

- L1/L2/L2.5 优先于 L3：机械可判的排除与分类 [必须] 先行，[禁止] 以 AI 语义覆盖机械结论。
- 存疑纪律：任一判据拿不准 → 入报告「待人工确认区」，[禁止] 静默归类（base-definition 价值序：安全 > 可追溯 > 效率 > 便捷，默认保守）。

## 三、在途判定与看板判据（0.4 换代：行键 = change）

### 3.1 在途定义

**在途 = 未完成 × 活跃。**

- **未完成**（四信号，全机械，就 change 行而言任一信号在其载体上命中即未完成）：
  1. change 未收口：tasks 未全勾（`done < total`）或 change 状态未达收口（`changes[].status` 原值引用，如 `in-progress` / `not-reconciled`）——已全勾未合并的仍属未收口（陷阱 1：最该先跑）；证据：勾选比分 + status 原值；
  2. 载体未合并领先提交且非自死声明：`ahead_master > 0` 且领先提交主题无「被取代」自述；证据：`commit_subjects`；
  3. 载体未提交真实工作：`dirty ∧ mirror 判 not-mirror` 且非 L2.5 残影类；证据：`dirty` / mirror verdict / L2.5 分类；
  4. 探讨型 docs 领先提交：领先提交全部落在 `dev-notes/` / `docs/` / openspec 簿记路径且结论未落能力；证据：`commit_subjects` + 路径。
- **活跃**（取源映射见 §5.2）：`stale_days ≤ 14` 为活跃；`> 14` 标注「疑似弃坑」后落处置侧（人可救回：任一时间源刷新即回板）；14 天为**政策线**（本文件随包参数，可调，改动 [必须] 记版本记录）；`last_activity = null`（活跃不可得）按存疑入待人工确认区，[禁止] 静默判死。
- **登记未提交视为新生**：master 登记型 change 目录无任何提交（`registered-uncommitted`）→ 活跃（新生，`stale_days = 0`），与「活跃不可得宁可误报在看板侧」的保守方向同构。
- 锚点：14 天线取型自 quiet-knight（慢工现场若判死则持续产生伪待确认——「不设时间线」的反例）；pin-host（登记未提交快瞬态——起草时未提交、实施前已归档，天然标本不可依赖，机械覆盖靠单元 fixture）。

### 3.2 看板行结构（行键 = change）

每行 = **change 名 | 进度 done/total | 载体形态 | 会话亲缘 | 活跃 | 值得？ | 可以？ | 建议下一步**。

- 行按 change 立目：change 全集 = openspec `changes[]` ∪ 各载体携带 change 的并集；同名多载体**不并组、不静默去重**，行内 [必须] 标注进度来源（worktree 目录 / master 目录 / 分支读取）。
- **载体形态三分**（机械判定，全部入榜——site 行制下 B/C 从看板消失，是 0.3 的覆盖缺口）：
  - **A 现场承载**：change 关联分支已 checkout 到 worktree；证据：`change_to_branch.branch` ∩ `branch_to_worktree`；
  - **B 分支承载无现场**：分支实有、未 checkout 到任何 worktree；证据：`feature_branches` ∖ `branch_to_worktree`；
  - **C master 登记未开工**：无关联分支且无现场携带；证据：`change_to_branch.branch = null` ∧ 无 `changes_tasks` 命中。
- **进度来源**（载体感知）：A 读现场 `changes_tasks`；B 读 `branch_tasks`（分支侧 tasks.md 勾选，inventory 可选键）；C 读执行入口（master）侧 `changes_tasks`。进度列 [必须] 标注来源；`branch_tasks` 计数 null（分支缺文件 / 读取失败）→ 进度「不可得」按存疑，[禁止] 臆断为「无任务」。
- **会话亲缘**：载体落点目录的关联会话（A = 现场目录会话；B = 无；C = master 目录会话，标注「非定向归因」）；多会话取最近活跃 + 条数；[禁止] 单独以会话标题充当主要内容（陷阱 4）。
- **生命周期三行保留为分组维度**（行分组，不再是档位）：
  - **已完成待落地**：`ahead_master > 0` ∧ 该载体 change 全勾（`done == total > 0`）∧ 活跃——校准锚点 `add-runner-go-image`；
  - **实施中**：change 未收口 ∨ 载体存在真实未提交工作，∧ 活跃；
  - **探讨中**：领先提交全落 docs-dev-notes 且活跃——校准锚点 `audit-qualify-admit-materials` / `clever-comet`。
- 各分组可空；三组皆空即「零在途」（可空头条，见 §七）。

### 3.3 值得 / 可以双轴（2×2，叠加在生命周期分组行上）

- **值得？= 目标仍成立且未被取代**（陷阱 2 机制，命中即否）：
  - 提交信息 / 文档自述被取代；证据：`commit_subjects` / proposal 文本；
  - 口径已被 master 现行声明覆盖；证据：与 master 权威文件比对。
  - 锚点：`feature/rebind-andops-115-draft` 提交 `c8dd097` 自述被取代（陷阱 2 实例）。
- **可以？= 无冲突 ∧ 阻塞解除 ∧ 非滞后镜像**（原 A 档判据 3/4 机械继承）：
  - 无未解决合并冲突：`in_merge = false`；证据：`in_merge`；
  - 已知阻塞已在 master 侧解除（修复类提交已并入 master 或本分支）；证据：`commit_subjects` / master log；
  - 非滞后镜像：L2 reconcile 未作废 ∧ L2.5 分类非「过期副本」；证据：reconcile / mirror verdict + L2.5 分类。
- **四象限处置语义**（导出「建议下一步」列）：

  | 值得？ | 可以？ | 判定 | 建议下一步 |
  |--------|--------|------|-----------|
  | 是 | 是 | 推进 | 继续开发 / 跑收口（A 形态交接 and-feature-qualify 复验 → and-feature-admit） |
  | 是 | 否 | 先修可行 | 解冲突 / 等阻塞解除 / 先消化滞后副本，再推进 |
  | 否 | 是 | 裁决 | 落处置侧：人工裁决保留归档 or and-feature-discard 受控废弃（承接原 C 档语义） |
  | 否 | 否 | 弃坑候选 | 落处置侧（疑似弃坑），人可救回 |

- 象限只决定「谁需要看 / 建议去向」，[禁止] 代为执行：回收 / 固化 / 废弃动作一律交接 and-env-tidy / and-feature-discard（只读红线不变）。
- 双轴判定 [必须] 各附证据指针；拿不准 → 待人工确认区，[禁止] 静默归象限。

## 四、非价值对账清单判据（E1-E4）

E 清单不进在途看板，仅进报告对账节并指向 `../and-env-tidy/`（回收 / 清理执行一律归 tidy，本 skill 只盘点）。

| 编号 | 判据（机械可判） | 校准集锚点 |
|------|------|------|
| E1 | `merged_to_master ∧ ¬dirty ∧ ¬in_merge`（代码终端态） | `rebind-andops-machine-115`（已并入 + 干净） |
| E2 | detached HEAD 且 HEAD 为 master 可达提交且无未提交内容 | `stellar-meadow` @ `21f26f3`（落后一天的收口证据提交） |
| E3 | 注册表幽灵（OpenCode worktree 记录在、git 无）；无会话孤儿（git worktree 在、会话记录无；或双孤儿） | `swift-cabin`（双孤儿）；`add-host-clean-skill` / `stellar-meadow`（无会话孤儿） |
| E4 | dirty 但未提交内容逐文件等于 master blob，或现场 change 经 L2 核销为「master 归档已完成」 | `upgrade-buildkit-and-realign-gc-policy`（worktree 0/23 vs 归档 23/23）；`add-owner-gate-for-environment-destructive-ops`（12/13 vs 13/13） |

- E 判定与在途判定冲突时（如 E4 现场同时像实施中）：[必须] 入待人工确认区，[禁止] 双结论并立。
- E3 的处置对账语义（空壳 / 被引用 / 非空）[必须] 指针引用 `../and-env-tidy/references/governance-standards.md` 对账判据，[禁止] 复述其正文。

## 五、合成口径

### 5.1 主要内容合成（三层信号）

1. **主信号一**：领先提交主题（`git log master..<branch> --oneline`，AI 归并为主题句）。
2. **主信号二**：现场携带 change 的 proposal「Why / What」摘要（读 worktree 内 `openspec/changes/<name>/proposal.md`）。
3. **参考信号**：会话标题——[禁止] 直接当主要内容（校准集反例：`add-runner-go-image` 现场会话标题「and-machine-manage 修复任务」，与现场实际不符，陷阱 4）。

- 输出 1-3 句「该现场在做什么」；[禁止] 空泛套话（如「进行中」）。
- [禁止] 读取会话消息正文（成本高且非必要；会话元数据一律走 inventory 的 opencode API 契约）。
- 无领先提交且无 change 的现场：以会话标题 + 会话元数据（最后活动时间）合成，并标注「信号弱」。

### 5.2 活跃信号合成（载体取源映射）

活跃信号由 inventory 可选键直接取得（口径见 `../../_shared/references/inventory-contract.md`「载体感知活跃字段」），[禁止] 现场另算：

| 载体形态 | 取源 | 证据字段 |
|----------|------|----------|
| A 现场承载 | max(目录内会话 `time_updated` 最大值, 分支 committerdate) | `git_worktrees[].last_activity`（source ∈ session / branch / session+branch）+ `stale_days` |
| B 分支承载无现场 | committerdate（会话亲缘标「无」） | `feature_branches[].last_activity`（source = branch）+ `stale_days` |
| C master 登记未开工 | change 目录在 master 的最后提交时间；登记未提交 = 新生（恒活跃） | `changes_registry[].last_activity`（source ∈ master-registry / registered-uncommitted）+ `stale_days` |

- `last_activity = null`（活跃不可得，如 `session_source = cli-failed`）→ 入待人工确认区（宁可误报在看板侧，不静默判死）。
- `stale_days > 14` → 标注「疑似弃坑」，落处置侧（救回：任一时间源刷新即回板）。

### 5.3 L2.5 证据预消化分类（mismatch 四分类，只读机械层）

对 L1/L2 产出的 mismatch（文件不等 / 状态存疑清单）逐条机械分类，仅「真未知」进待人工确认区：

| 分类 | 机械判据 | 证据指针 |
|------|----------|----------|
| 冲突标记 | `in_merge = true`（MERGE_HEAD 存在 / status `UU`）或文件内容含冲突标记符 | status 输出 / 文件路径 + 行号 |
| 过期副本 | 内容可追至 master 既有 blob 或已归档 change（reconcile `reconciled` / mirror `mirror`） | blob 比对结果 / verdict |
| 死路径残影 | 所在目录在 master 工作树不存在（多为改名前旧 skill 名） | master 路径存在性断言 |
| 真未知 | 以上三类均不命中（兜底） | 原始 mismatch 字段 |

- 锚点：quiet-knight 4 处「master 无此 blob」实为死路径残影（skill 改名遗留）；add-host-clean-skill 卡死合并——两例经分类即定谳可安全废弃，不再以原始计数甩给人类。
- 分类只决定「谁需要看」，[禁止] 触发任何处置动作；残影 / 过期副本类 [必须] 附定谳证据供人工覆核。

## 六、只读红线（替代守护：无动作路径可卡 → 显式禁止 + 报告留痕）

- [禁止] 修改任何现场状态：不 commit / 不 merge / 不删对象 / 不切换他人 worktree / 不写目标机。
- [禁止] 直连 opencode SQLite（`opencode.db`）取数——会话与 worktree 元数据 [必须] 经 `_shared/worktree_inventory.py` 的 API 契约（契约见 `../../_shared/references/inventory-contract.md`）。
- 每条判定 [必须] 附证据指针（文件路径 / 提交号 / API 字段），报告留痕供人工覆核；拿不准入待人工确认区，[禁止] 臆断。
- 全部取数 git 命令 [必须] 显式 `git -C <目录>` 锁定，[禁止] 依赖进程当前目录（inventory-contract 执行入口约束）。

## 七、报告口径

报告三块结构（顺序固定），[必须] 可由 L0-L2.5 脚本 JSON + L3 推理直接组装，无需额外脚本取数（L3 读 worktree 内 `openspec/changes/<name>/proposal.md` 属合成输入，不属取数）。

### 1. 在途看板（可空头条）

- 一行结论格式：`<N> 个在途 change（已完成待落地 <a> / 实施中 <b> / 探讨中 <c>），E 对账 <x> 条，待人工确认 <y> 条`；`N = 0` 时 [必须] 直接写「零在途」——一行结论即头条，[禁止] 以对账条目淹没该语义。
- 尾随记因行 [必须] 含：盘点时刻、master tip 指纹（`git -C <入口> rev-parse master` 输出短哈希）、数据来源记因（`project_id_source` / `session_source` / `changes_source`，原样引用）。
- 看板表（行键 = change，结构见 §3.2）：

| 列 | 来源 |
|----|------|
| change | `changes_registry[].name` ∪ 各载体携带 change 并集 |
| 进度 | done/total（[必须] 标注来源：worktree 目录 / master 目录 / 分支读取） |
| 载体形态 | A 现场承载 / B 分支承载无现场 / C master 登记未开工（§3.2 机械判定） |
| 会话亲缘 | 载体落点目录关联会话（§3.2） |
| 活跃 | last_activity + stale_days（§5.2 取源映射） |
| 值得？ | §3.3 双轴（是 / 否 / 存疑） |
| 可以？ | §3.3 双轴（是 / 否 / 存疑） |
| 建议下一步 | §3.3 四象限映射 |

- 各行 [必须] 附证据指针（`ahead_master` / 勾选比分 / `last_activity` / verdict / L2.5 分类），[禁止] 无指针的判定。

### 2. 非在途残留对账（含疑似弃坑与 L2.5 结论）

| 列 | 来源 |
|----|------|
| 编号 | E1 / E2 / E3 / E4（判据原样见 §四） |
| 对象 | 目录名（E3 幽灵记录为 OpenCode 记录目录） |
| 判据命中 | E1 `merged ∧ ¬dirty ∧ ¬in_merge`；E2 detached；E3 `orphan_records` / `orphans`；E4 reconcile `reconciled` 或 mirror `mirror` |
| L2.5 结论 | §5.3 分类（冲突标记 / 过期副本 / 死路径残影 / 真未知）+ 定谳证据指针 |
| 处置去向 | 只交接不执行：E1/E3 → `and-env-tidy`（对账处置）；E4 → `and-env-tidy` / `and-feature-discard`（经人工确认）；E2 → `and-feature-qualify`（游离态固化）或 tidy |

- **疑似弃坑小节**：未完成 ∧ `stale_days > 14` 的 change 行 [必须] 落本块并标注「疑似弃坑」（判死线见 §3.1；救回：任一时间源刷新即回板）。
- E 判定与在途判定冲突时（如 E4 现场同时像实施中）：[必须] 入待人工确认区，[禁止] 双结论并立。
- E3 的处置对账语义（空壳 / 被引用 / 非空）[必须] 指针引用 `../and-env-tidy/references/governance-standards.md` 对账判据，[禁止] 复述其正文。

### 3. 待人工确认区（仅真未知）

| 列 | 来源 |
|----|------|
| 对象 | L2.5「真未知」/ 活跃不可得（`last_activity = null`）/ 判据冲突（E 与在途并立）/ 双轴存疑未决 |
| 存疑点 | 脚本 reason 原文或判据冲突描述 |
| 双方证据 | 冲突两面的机械字段引用 |
| 建议问法 | 人可原样发问决策的一句话，[禁止] 空泛（如「怎么办」） |

### 纪律

- 象限 / 标注是**处置分类**，[禁止] 引入严重度 / 优先级表达（[禁止] 出现「高风险 / P0 / 优先处理」类排序词）；同一报告内 [禁止] 两套分级体系并立。
- 主要内容 [禁止] 空泛套话（「进行中」「待定」）；[禁止] 单独以会话标题充当主要内容。
- 对账 / 处置条目 [禁止] 给执行动作，只给去向 skill；交接建议 [禁止] 代为执行。
- 报告 [禁止] 引入标准外象限 / 标准外 E 编号（发明分类 = 违反 §一）。
- 头条语义单一句法：在途看板永远第一块，「零在途」语义 [禁止] 被对账计数稀释。

## 八、报告提交义务

（2026-11-06 定稿；家族惯例核对结论与裁决依据如下。）

- **家族惯例对照**：
  - 纯审计 skill（`../and-norm-audit/` / `../and-implementation-audit/`）：报告仅对话内输出，无落盘与提交义务——结论由人即时消费。
  - 治理 / 废弃 skill（`../and-env-tidy/references/governance-standards.md` §八 / `../and-feature-discard/references/discard-standards.md` §六）：报告 [必须] 落盘并显式路径提交推送——其报告是对账基线与后续动作的输入，[必须] 可追溯。
  - 本 skill 介于两者之间：盘点只读，但报告是破坏性处置（tidy / discard）的**判定上游**，证据指针（提交号 / verdict / E 命中）[必须] 可追溯 → 按治理家族口径承担提交义务。
- **落盘**：报告 [必须] 落盘至执行入口侧 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-<主题>.md`（§七四块结构），文件名带日期前缀（对齐该目录既有惯例）。
- **提交**：[必须] 产物必达（`../../_shared/references/base-definition.md` §二.2）——运行末以**显式路径**提交本轮报告（`git -C <master worktree> add dev-notes/analysis/<报告文件>` → commit → HEAD 领先 `origin/master` 时 push）；[禁止] `git add -A`；提交 / 推送失败 → 记账（报告已在盘上），不阻断盘点链收尾（对齐 tidy §八机制）。
- **与只读红线的边界**：红线约束**被盘对象**（被审计现场的状态）；本 skill 自身报告在执行入口侧的落盘与提交属产物必达，不属现场状态变更。admit 的收口提交专权指主干**结构变更**（合并 / 归档 / 收口结构提交），治理报告提交不在此列（tidy 同型先例）。

## 版本记录

- 2026-11-06：初版骨架（价值定义 / 四档判据 / E 清单 / 合成口径 / 只读红线；报告口径与提交义务占位待定稿）
- 2026-11-06：§七 报告口径定稿（四块结构 + 列级来源映射 + 处置分类纪律；报告可由 L0-L2 JSON + L3 推理直接组装）
- 2026-11-06：§八 定稿（报告提交义务：落盘 + 显式路径提交推送、失败记账不阻断；家族惯例对照——纯审计无义务 / 治理家族有义务，本 skill 依「判定上游需可追溯」取后者；红线边界裁定：红线约束被盘对象，自身产物提交属产物必达）
- 2026-11-07：0.4 判据换代（A-D 档位 → 在途看板：在途 = 未完成 × 活跃（14 天政策线、载体三源取活跃、登记未提交视为新生）；看板行键 site → change（载体三分 A/B/C 入榜、进度来源标注、同名双份不并组）；原 C 档（自述被取代）迁处置侧；值得/可以双轴 2×2 替代 A-D 档位；新增 L2.5 证据预消化（mismatch 四分类，仅真未知上送）；报告四块 → 三块（在途看板可空头条 → 非在途残留对账 → 待人工确认仅真未知）；§四 E1-E4 判据 / §六 只读红线 / §八 提交义务原样保留）

**最后更新**：2026-11-07
**版本**：0.4
**相关文件**：`../../_shared/references/inventory-contract.md`（采集契约）、`../../_shared/references/classify-contract.md`（tidy 处置判定，本 skill 不复用其动作语义）、`../../_shared/references/base-definition.md`（运行时裁决基础）、`../and-env-tidy/references/governance-standards.md`（E3 对账判据指针）
