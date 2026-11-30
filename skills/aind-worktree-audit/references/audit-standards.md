# aind-worktree-audit 价值盘点标准（skill 内部唯一权威）

本文件是 `aind-worktree-audit` 的判定标准唯一权威：在途定义、看板与双轴判据、非价值对账清单、合成口径（活跃取源映射 + L2.5 证据预消化）、报告口径（结论页 = 人读面 + 证据附录 = 交接面，受众三面见 `norms/core/AGENTS-writing.md` §11.1）、只读红线。运行时 [必须] 依本文件判定，[禁止] 发明标准外分类。

> 引用基准：AINDops 仓库根。判定依据的事实基础：`openspec/changes/add-worktree-audit-skill/proposal.md`「Why」四个陷阱 + 2026-11-06 手工盘点校准集（7 个在盘现场 + 10 条幽灵注册记录，现场名随判据标注）+ 2026-11-06 正式轮（`dev-notes/analysis/20261106-worktree-audit-full-run.md`）。运行时裁决依 `../../_shared/references/base-definition.md`（价值序 / 不变量 / 委托边界）。

## 一、在途与价值定义（唯一口径）

**在途 = 未完成 × 活跃（判据见 §三）；看板头条直接回答「什么还在途」，零在途即可空一行结论。**

- 「未收口」而非「未完成」：已完成未合并的现场（任务全勾、证据齐全）往往是最该先跑的——校准集锚点 `add-runner-go-image`（陷阱 1），对应看板分组「已完成待落地」。
- 「未被 master 取代」：未合并不等于在途，被取代的留档不是在途工作——锚点 `feature/rebind-aindops-115-draft`（陷阱 2），对应双轴「值得？」的否决臂。
- 象限与标注是**处置分类**，[禁止] 引入严重度 / 优先级分级（对齐 `../aind-norm-audit/` 纪律）。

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

### 3.2 看板行结构（0.6 换代：主表行键 = 现场，标题为索引；无现场在途入附表）

**双层看板**：主表按**现场**立目（A 形态载体），无现场在途（B 分支承载 / C master 登记）单列**附表**。两表同一套列语义、同一套判据，[禁止] 另立口径。

**主表行** = `现场(会话标题) | 在做什么 | change / 进度 | 活跃 | 建议下一步`：

- **现场列 = 人话索引**：只写会话标题（按 §5.1 索引口径取主会话；同目录多会话附条数）；无会话时以 HEAD 提交主题兜底并标「信号弱」。目录 / 分支 / 提交哈希 [禁止] 进主表（地址只入证据附录，见 §七.3）。
- **一个现场多 change 行内并列、[禁止] 拆行**：change 与进度在「change / 进度」列逐条并写（`<change> <done>/<total>`），同一现场不因携带多个 change 而重复成行。
- **进度来源**（载体感知）：A 读现场 `changes_tasks`；B 读 `branch_tasks`（分支侧 tasks.md 勾选，inventory 可选键）；C 读执行入口（master）侧 `changes_tasks`。进度 [必须] 标注来源；`branch_tasks` 计数 null（分支缺文件 / 读取失败）→ 进度「不可得」按存疑，[禁止] 臆断为「无任务」。
- **载体字母前缀保留**：主表每行的「change / 进度」列以 `载体A` 起首；附表每行以 `载体B` / `载体C` 起首——形态三分仍是机械判据（见下）。

**载体形态三分**（机械判定，全部入榜；行键 = 现场后由附表承接 B/C，覆盖不丢）：

- **A 现场承载**：change 关联分支已 checkout 到 worktree，或 detached 现场自身携带 change 工作（无分支可 checkout，现场即载体）；证据：`change_to_branch.branch` ∩ `branch_to_worktree`，或 `changes_tasks` 命中 / 未提交未跟踪的 change 目录，detached 现场标 `detached`；现场有真实未提交工作但无 change 时，主表行「change / 进度」列写「无 change（载体未提交或未合并工作）」；
- **B 分支承载无现场**：分支实有、未 checkout 到任何 worktree；证据：`feature_branches` ∖ `branch_to_worktree`；
- **C master 登记未开工**：无关联分支且无现场携带；证据：`change_to_branch.branch = null` ∧ 无 `changes_tasks` 命中。

**附表行** = `change | 在做什么 | 载体 / 进度 | 活跃 | 建议下一步`：一行一 change，只收 B/C（无现场）；「在做什么」同主表口径（§5.1），B 的会话亲缘标「无」。

**会话亲缘**（仅 A 形态主表与 C 形态附表可标）：A = 现场目录会话（取主会话标题 + 条数）；B = 无；C = master 目录会话，标注「非定向归因」。[禁止] 单独以会话标题充当主要内容（陷阱 4）。

**生命周期三行保留为分组维度**（行分组，不再是档位；主表与附表各自按组呈现）：

- **已完成待落地**：`ahead_master > 0` ∧ 该载体 change 全勾（`done == total > 0`）∧ 活跃——校准锚点 `add-runner-go-image`；
- **实施中**：change 未收口 ∨ 载体存在真实未提交工作，∧ 活跃；
- **探讨中**：领先提交全落 docs-dev-notes 且活跃——校准锚点 `audit-qualify-admit-materials` / `clever-comet`。

- 组归属按载体判据机械判定；一现场携带多 change 时，「该载体 change 全勾」取该现场携带**全部** change 是否全勾——任一未全勾即不算已完成待落地，归实施中。
- 各分组可空；两表三组皆空即「零在途」（可空头条，见 §七）。

### 3.3 值得 / 可以双轴（2×2，叠加在生命周期分组行上）

- **值得？= 目标仍成立且未被取代**（陷阱 2 机制，命中即否）：
  - 提交信息 / 文档自述被取代；证据：`commit_subjects` / proposal 文本；
  - 口径已被 master 现行声明覆盖；证据：与 master 权威文件比对。
  - 锚点：`feature/rebind-aindops-115-draft` 提交 `c8dd097` 自述被取代（陷阱 2 实例）。
- **可以？= 无冲突 ∧ 阻塞解除 ∧ 非滞后镜像**（原 A 档判据 3/4 机械继承）：
  - 无未解决合并冲突：`in_merge = false`；证据：`in_merge`；
  - 已知阻塞已在 master 侧解除（修复类提交已并入 master 或本分支）；证据：`commit_subjects` / master log；
  - 非滞后镜像：L2 reconcile 未作废 ∧ L2.5 分类非「过期副本」；证据：reconcile / mirror verdict + L2.5 分类。
- **四象限处置语义**（导出「建议下一步」列）：

  | 值得？ | 可以？ | 判定 | 建议下一步 |
  |--------|--------|------|-----------|
  | 是 | 是 | 推进 | 继续开发 / 跑收口（A 形态交接 aind-feature-qualify 复验 → aind-feature-admit） |
  | 是 | 否 | 先修可行 | 解冲突 / 等阻塞解除 / 先消化滞后副本，再推进 |
  | 否 | 是 | 裁决 | 落处置侧：人工裁决保留归档 or aind-feature-discard 受控废弃（承接原 C 档语义） |
  | 否 | 否 | 弃坑候选 | 落处置侧（疑似弃坑），人可救回 |

- 象限只决定「谁需要看 / 建议去向」，[禁止] 代为执行：回收 / 固化 / 废弃动作一律交接 aind-env-tidy / aind-feature-discard（只读红线不变）。
- 双轴判定 [必须] 各附证据指针；拿不准 → 待人工确认区，[禁止] 静默归象限。

## 四、非价值对账清单判据（E1-E4）

E 清单不进在途看板，仅进报告对账节并指向 `../aind-env-tidy/`（回收 / 清理执行一律归 tidy，本 skill 只盘点）。

| 编号 | 判据（机械可判） | 校准集锚点 |
|------|------|------|
| E1 | `merged_to_master ∧ ¬dirty ∧ ¬in_merge`（代码终端态） | `rebind-aindops-machine-115`（已并入 + 干净） |
| E2 | detached HEAD 且 HEAD 为 master 可达提交且无未提交内容 | `stellar-meadow` @ `21f26f3`（落后一天的收口证据提交） |
| E3 | 表差集（机械）：`worktree` 表 ∖ `git worktree` = 注册表幽灵（记录在、git 无）→ inventory `orphan_records`；`git worktree` ∖ `worktree` 表 = 无会话孤儿（git 在、记录无）→ inventory `unregistered_worktrees`；两侧以 `normalize` + 小写比较。仅 `worktree_source = "db"` 时做双向差集；`worktree_source ∈ api / cli`（注册表为空表）时反方向按存疑；`worktree_source = "git"`（宿主无注册表，如 dsh）时注册表不可得 → **E3 记 `N/A`**（`unregistered_worktrees = null`），[禁止] 以空表当「全量未登记」。双孤儿即两侧皆不在对侧 | `swift-cabin`（双孤儿）；`add-host-clean-skill` / `stellar-meadow`（无会话孤儿） |
| E4 | dirty 但未提交内容逐文件等于 master blob，或现场 change 经 L2 核销为「master 归档已完成」 | `upgrade-buildkit-aind-realign-gc-policy`（worktree 0/23 vs 归档 23/23）；`add-owner-gate-for-environment-destructive-ops`（12/13 vs 13/13） |

- E 判定与在途判定冲突时（如 E4 现场同时像实施中）：[必须] 入待人工确认区，[禁止] 双结论并立。
- E3 的处置对账语义（空壳 / 被引用 / 非空）[必须] 指针引用 `../aind-env-tidy/references/governance-standards.md` 对账判据，[禁止] 复述其正文。

## 五、合成口径

### 5.1 行标识与主要内容合成（三层分工）

**行标识（索引信号）**：会话标题是主表现场行的**人话主键**——同目录多会话按 inventory 选主口径（顶层会话 + `time_idle` 最新）取一条，其余只计条数；无会话现场以 HEAD 提交主题兜底并标「信号弱」。索引信号解决「哪一行是哪个现场」，不解决「在做什么」。

**主要内容**（1-3 句「该现场在做什么」）：

1. **主信号一**：领先提交主题（`git log master..<branch> --oneline`，AI 归并为主题句）。
2. **主信号二**：现场携带 change 的 proposal「Why / What」摘要（读 worktree 内 `openspec/changes/<name>/proposal.md`）。
3. **参考信号**：会话标题——只作检索入口与补充语境，[禁止] 直接当主要内容（校准集反例：`add-runner-go-image` 现场会话标题「aind-machine-provision 修复任务」，与现场实际不符，陷阱 4）。

- 输出 1-3 句「该现场在做什么」；[禁止] 空泛套话（如「进行中」）。
- [禁止] 单独以会话标题充当主要内容：标题是索引，不是内容；内容 [必须] 由信号一 / 信号二供给。
- [禁止] 读取会话消息正文（成本高且非必要；会话元数据一律走 inventory 的宿主源链契约）。
- 无领先提交且无 change 的现场：以 HEAD 提交主题 + 会话元数据（最后活动时间）合成，并标注「信号弱」；HEAD 与标题皆不可得 → 待人工确认区（[禁止] 臆断）。

### 5.2 活跃信号合成（载体取源映射）

活跃信号由 inventory 可选键直接取得（口径见 `../../_shared/references/inventory-contract.md`「载体感知活跃字段」），[禁止] 现场另算：

| 载体形态 | 取源 | 证据字段 |
|----------|------|----------|
| A 现场承载 | max(目录内会话 `time_idle` 最大值（不可得回退 `time_updated`）, 分支 committerdate) | `git_worktrees[].last_activity`（source ∈ session / branch / session+branch；会话侧参与时 `session_clock` ∈ idle / updated 记因）+ `stale_days` |
| B 分支承载无现场 | committerdate（会话亲缘标「无」） | `feature_branches[].last_activity`（source = branch）+ `stale_days` |
| C master 登记未开工 | change 目录在 master 的最后提交时间；登记未提交 = 新生（恒活跃） | `changes_registry[].last_activity`（source ∈ master-registry / registered-uncommitted）+ `stale_days` |

- 审计侧会话活跃取 `time_idle`（真正停手时间）；`time_updated` 会被 TUI / 桌面端浏览抬升，只在 `time_idle` 不可得时兜底并记 `session_clock = updated`。
- `last_activity = null`（活跃不可得，如 `session_source ∈ db-failed / api+cli-failed`）→ 入待人工确认区（宁可误报在看板侧，不静默判死）。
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
- 会话与 worktree 元数据 [必须] 经 `_shared/worktree_inventory.py` 按宿主源链只读取数（opencode：`project` / `session_v2` / `worktree` 三表 SELECT；dsh：`session.v4.jsonl.zstd` 首帧 + 投影 JSON + `workspace.json`），失败按互斥源逐级降级并记因；[禁止] 以 sqlite3、直接文件读取或任何方式绕过引擎打开 / 读写宿主库；[禁止] 执行非只读语句（写 / DDL）。契约见 `../../_shared/references/inventory-contract.md`。
- 每条判定 [必须] 附证据指针（文件路径 / 提交号 / 取数字段），报告留痕供人工覆核；拿不准入待人工确认区，[禁止] 臆断。
- 全部取数 git 命令 [必须] 显式 `git -C <目录>` 锁定，[禁止] 依赖进程当前目录（inventory-contract 执行入口约束）。

## 七、报告口径（规则与词表；结构唯一权威 = `../../_shared/templates/worktree-audit-report.md`）

报告分**结论页**（5 秒扫读层，人读）与**证据附录**（覆核层，机械转录），同一文件落盘（§八），[必须] 可由 L0-L2.5 脚本 JSON + L3 推理直接组装，无需额外脚本取数（L3 读 worktree 内 `openspec/changes/<name>/proposal.md` 属合成输入，不属取数）。**分区结构、各区别语义与组装顺序以模板为唯一权威**（原两面措辞正典化为受众三面：结论页 = 人读面、证据附录 = 交接面，见 `norms/core/AGENTS-writing.md` §11.1），本节不复述分区清单。两面以 `#` 编号为唯一桥：结论页每条判定 [必须] 回指附录同号条目；附录 [禁止] 出现无结论页回指的孤立新判断（机械字段原值除外）。

### 1. 组装顺序（顺序关乎正确）

先转录证据附录（AI [禁止] 改写字段值 / 归并折算）→ 后撰写结论页（[禁止] 引入附录不支持的结论）；先结论后证据会诱发证据合理化，本顺序与 §二「机械结论 AI 不覆盖」同构。

### 2. 结论页（5 秒扫读层）

头部记因 [必须] 5 行封顶：盘点时刻 / master tip 指纹（`git -C <入口> rev-parse master` 短哈希）/ 执行入口 / 数据面一行（会话与 worktree 记录计数）/ 口径与指纹一行（口径版本 + 宿主标识与版本 + 命中数据面：opencode 记表名 `project` / `session_v2` / `worktree`，dsh 记 `session_source=dsh` 与投影 / 目录来源；宿主 CLI 版本或表名不可得记 `N/A`）。其余解释性记因（API 恢复、关联伪影、只读边界细节、`*_source` 原值、`db_probe` 明细、历史轮对照）[必须] 落附录「口径与记因」，[禁止] 占据头部；旧尾随记因行并入头部，[禁止] 两处重复。

结论页正文四块 = 头条计数行 / 只读声明行 / 动词要点 / 残留清单（骨架、句式与列语义见模板；`N = 0` 时头条 [必须] 直书「零在途」，[禁止] 被对账计数稀释）。内容规则：

- **动词要点**：一行一判定，写**调用形式**（人下一步要说的那句话），分组呈现、[禁止] 排序，行尾附 `#` 编号；在途行动词 [必须] 取 §3.3 四象限「建议下一步」去向，行内带进度与生命周期短语，逗号接续（如 `推进 <现场标题>，进度 11/13，实施中，#3`）；残留与弃坑行动词 [必须] 取下表词表。
- **残留清单**：「它是什么」列 [必须] 喂 §5.1 合成口径（领先提交主题 / proposal Why 两信号各取一句；无领先提交用 HEAD 提交主题并标「信号弱」）；同质对象（判据与去向全同，如多条幽灵注册记录）[必须] 折叠为一行并在对象列写总数，附录逐条保留。

**行标识与地址下沉**（约束结论页全文，不只现场行）：在途行 [必须] 以现场会话标题为标识（无会话以 HEAD 提交主题兜底并标「信号弱」，§5.1），[禁止] 出现被盘现场的目录、分支名、提交短哈希——地址（目录 / 分支）与可粘贴复核命令（`git -C <目录> ...`）只入证据附录逐对象「复核」列（§七.3）。

**受控动作词表**（残留「处置」列与动词要点 [禁止] 发明词表外动词）：

| 动作词 | 判定来源 | 交谁 |
|--------|---------|------|
| 可回收 | E1 / E3（§四） | `aind-env-tidy` |
| 需固化 | E2（§四） | `aind-feature-qualify` 或 `aind-env-tidy` |
| 可弃 | E4 经 L2.5 定谳（§5.3） | 人工点头 → `aind-feature-discard` / `aind-env-tidy` |
| 裁决 | 双轴 值得？= 否（§3.3） | 人工裁决 → `aind-feature-discard` / 留档 |
| 待确认 | L2.5 真未知 / 活跃不可得 / 判据冲突（§5.3 / §5.2） | 人工 |

- 「疑似弃坑」（§3.1）与「信号弱」（§5.1）是行尾标准标注，[禁止] 充当处置动词；疑似弃坑行 [必须] 标注（救回：任一时间源刷新即回板）。

**排版禁令**（约束结论页正文＝头条 / 声明 / 要点 / 清单；头部记因行不受限；可 grep 自检）：

1. [禁止] 出现判据逻辑符号（`∧` `¬` `∨` `∖` `∪`）、半角与全角括号、被盘对象的目录 / 分支名 / 提交短哈希——判据原文、证据哈希、地址与嵌套证据只属附录；进度等短语逗号接续（一格一句由此机械保证）；master tip 指纹属时效记因，不在此限（[禁止] 其余地址借时效记因上浮）。
2. 每条判定 [必须] 带 `#` 编号回指附录，无编号判定 = 违规。
3. 零条目节 [禁止] 设节（如待人工确认 0 条），其空由头条计数陈述。
4. 同一格 [禁止] 并列第二判定（分号续判定即违规）；主要内容 [禁止] 空泛套话、[禁止] 单独以会话标题充当（§5.1）。

### 3. 证据附录（覆核层，不限长）

- **逐对象一行**（列骨架见模板）：判据列记 E 编号 / 双轴 / L2.5 分类与「疑似弃坑」等标准标注；「对象」列 [必须] 带地址（目录 / 分支）与主会话标题，作为结论页人话标识的覆核底账。
- **字段投影**：[必须] 只转录 §四 E 判据与 §5.3 实际引用的字段（`merged_to_master` / `dirty` / `in_merge` / `ahead_master` / 勾选比分与进度来源 / `last_activity` + `stale_days` + source（A 形态附 `session_clock`）/ reconcile / mirror verdict / L2.5 分类 / 载体形态 A/B/C / 会话亲缘 / 领先提交主题指针），[禁止] 全量 JSON dump；字段值 [禁止] AI 改写。
- **复核列**：[必须] 给可粘贴复跑命令（`git -C <目录> ...` 或脚本调用）；目录 / 分支 / 提交号 / 文件路径 / 取数字段随命令或字段原值出现（§六证据留痕义务不变）；地址 [禁止] 上浮结论页（§七.2 地址下沉）。
- **待人工确认条目**（真未知 / 活跃不可得 / 判据冲突 / 双轴存疑未决）[必须] 附三列：存疑点（脚本 reason 原文）、双方证据、建议问法（人可原样发问决策的一句，[禁止] 空泛如「怎么办」）。
- **口径与记因节**：API 恢复 / 关联伪影 / 只读边界细节 / `project_id_source` / `session_source` / `worktree_source` / `changes_source` 原值 / `source_reasons` / `db_probe` 明细 / 历史轮对照指针——解释性记因唯一落点。

### 4. 纪律

- 象限 / 标注 / 动作词是**处置分类**，[禁止] 引入严重度 / 优先级表达（[禁止] 出现「高风险 / P0 / 优先处理」类排序词）；动词要点分组不排序；同一报告内 [禁止] 两套分级体系并立。
- [禁止] 发明标准外象限 / 标准外 E 编号 / 词表外动词（发明分类 = 违反 §一）。
- 对账 / 处置条目 [禁止] 给执行动作，只给去向与调用形式；交接建议 [禁止] 代为执行。
- 结论页与附录不一致时 [禁止] 落盘——以附录机械字段为准修正后重校。

## 八、报告提交义务

（2026-11-06 定稿；家族惯例核对结论与裁决依据如下。）

- **家族惯例对照**：
  - 纯审计 skill（`../aind-norm-audit/` / `../aind-implementation-audit/`）：报告仅对话内输出，无落盘与提交义务——结论由人即时消费。
  - 治理 / 废弃 skill（`../aind-env-tidy/references/governance-standards.md` §八 / `../aind-feature-discard/references/discard-standards.md` §六）：报告 [必须] 落盘并显式路径提交推送——其报告是对账基线与后续动作的输入，[必须] 可追溯。
  - 本 skill 介于两者之间：盘点只读，但报告是破坏性处置（tidy / discard）的**判定上游**，证据指针（提交号 / verdict / E 命中）[必须] 可追溯 → 按治理家族口径承担提交义务。
- **落盘**：报告 [必须] 落盘至执行入口侧 `dev-notes/analysis/<YYYYMMDD>-worktree-audit-<主题>/report.md`（§七 报告口径；每次盘点一个日期主题子目录 + 固定文件名 `report.md`，判据 `./norms/core/AGENTS-docs.md` §1.8）。
- **提交**：[必须] 产物必达（`../../_shared/references/base-definition.md` §二.2）——运行末以**显式路径**提交本轮报告（`git -C <master worktree> add dev-notes/analysis/<本轮子目录>/report.md` → commit → HEAD 领先 `origin/master` 时 push）；[禁止] `git add -A`；提交 / 推送失败 → 记账（报告已在盘上），不阻断盘点链收尾（对齐 tidy §八机制）。
- **与只读红线的边界**：红线约束**被盘对象**（被审计现场的状态）；本 skill 自身报告在执行入口侧的落盘与提交属产物必达，不属现场状态变更。admit 的收口提交专权指主干**结构变更**（合并 / 归档 / 收口结构提交），治理报告提交不在此列（tidy 同型先例）。

## 版本记录

- 2026-11-06：初版骨架（价值定义 / 四档判据 / E 清单 / 合成口径 / 只读红线；报告口径与提交义务占位待定稿）
- 2026-11-06：§七 报告口径定稿（四块结构 + 列级来源映射 + 处置分类纪律；报告可由 L0-L2 JSON + L3 推理直接组装）
- 2026-11-06：§八 定稿（报告提交义务：落盘 + 显式路径提交推送、失败记账不阻断；家族惯例对照——纯审计无义务 / 治理家族有义务，本 skill 依「判定上游需可追溯」取后者；红线边界裁定：红线约束被盘对象，自身产物提交属产物必达）
- 2026-11-07：0.4 判据换代（A-D 档位 → 在途看板：在途 = 未完成 × 活跃（14 天政策线、载体三源取活跃、登记未提交视为新生）；看板行键 site → change（载体三分 A/B/C 入榜、进度来源标注、同名双份不并组）；原 C 档（自述被取代）迁处置侧；值得/可以双轴 2×2 替代 A-D 档位；新增 L2.5 证据预消化（mismatch 四分类，仅真未知上送）；报告四块 → 三块（在途看板可空头条 → 非在途残留对账 → 待人工确认仅真未知）；§四 E1-E4 判据 / §六 只读红线 / §八 提交义务原样保留）
- 2026-11-07：0.5 报告口径换代（三块 → 两面：结论页（头条计数 / 只读声明 / 动词要点 / 残留清单含「它是什么」列，喂 §5.1 补落点）+ 证据附录（判据字段投影 + 复跑命令 + 口径与记因，`#` 编号回指为唯一桥）；组装顺序条款（先机械转录附录、后撰写结论页，防结论先行合理化）；受控动作词表 5 词（可回收 / 需固化 / 可弃 / 裁决 / 待确认，映射 §四 / §3.3 / §5.3，[禁止] 词表外动词）；排版禁令 4 条（结论页禁判据逻辑符号 / 括号 / 证据短哈希、`#` 编号强制、零条目节省略、一格一句）；头部记因 4 行封顶（旧 9 条记因块与尾随行合并下沉）；同质对象折叠（结论页折行、附录逐条）；E 判据冲突与 E3 处置指针条款由 §四 继续承载，本节不再重复；判据层 §一 / §三 / §四 / §五 / §六 与提交义务 §八 零改动）
- 2026-11-07：0.6 身份与数据面换代（§3.2 双层看板：主表行键 = 现场、列为「现场(会话标题) | 在做什么 | change / 进度 | 活跃 | 建议下一步」，一个现场多 change 行内并列 [禁止] 拆行，无现场在途 B/C 入附表；载体A/B/C 字母前缀与进度来源标注保留，A 形态含 detached 现场自身携带 change 的情形（标 `detached`），一现场多 change 时「全勾」按全部 change 判定；§5.1 会话标题升级为**行标识 / 索引信号**（无会话以 HEAD 提交主题兜底标「信号弱」），[禁止] 单独以标题充当主要内容，陷阱 4 条款保留；§5.2 现场型活跃会话侧改取 `time_idle`（不可得回退 `time_updated` 并记 `session_clock`）；§四 E3 改机械表差集——`worktree` 表 ∖ `git worktree` = 注册表幽灵、反向 = 无会话孤儿，`unregistered_worktrees` 仅 `worktree_source = "db"` 时可信；§六 只读红线改宿主 SELECT 只读口径（[禁止] sqlite3 / 文件直开 / 非 SELECT，失败按互斥源逐级降级记因）；§七 头部记因 4 行 → 5 行（新增口径版本 + 宿主 CLI 版本 + 命中表名），结论页 [禁止] 目录 / 分支 / 提交短哈希，地址与可粘贴 `git -C` 命令只入附录「复核」列；§一 / §二 / §3.1 / §3.3 / §5.3 / §八 零改动）
- 2026-11-08：0.7 报告结构迁入共享模板根（分区结构 / 列语义 / 组装顺序以 `../../_shared/templates/worktree-audit-report.md` 为唯一权威，§七只留规则与词表）；两面措辞正典化为受众三面（结论页 = 人读面、证据附录 = 交接面，`norms/core/AGENTS-writing.md` §11.1）；判定标准、动作词表、排版禁令、纪律原地保留
- 2026-11-08：§八 落盘路径随 dev-notes 动作分类学改版——`analysis/<YYYYMMDD>-worktree-audit-<主题>.md` 平文件 → `analysis/<YYYYMMDD>-worktree-audit-<主题>/report.md` 日期主题子目录 + 固定文件名（判据 `./norms/core/AGENTS-docs.md` §1.8），提交路径同步
- 2026-11-14：0.8 宿主源链换代——§四 E3 补 `worktree_source=git`（宿主无注册表）→ `N/A` 判据（`unregistered_worktrees=null`，[禁止] 空表差集），并把「仅 db 时可信」细化为 db / api+cli / git 三档；§5.1 会话元数据取数改宿主源链指针；§六 只读红线改「引擎按宿主源链」（opencode 三表 / dsh 首帧 + 投影 + workspace，互斥源逐级降级），绕过引擎与写语句仍禁；§七.2 头部「口径与指纹」行放宽为宿主标识与版本 + 命中数据面（dsh 记 `session_source=dsh` 与投影 / 目录来源，版本 / 表名不可得记 `N/A`）；取值枚举权威统一指向 `inventory-contract.md`

**最后更新**：2026-11-14
**版本**：0.8
**相关文件**：`../../_shared/references/inventory-contract.md`（采集契约）、`../../_shared/references/classify-contract.md`（tidy 处置判定，本 skill 不复用其动作语义）、`../../_shared/references/base-definition.md`（运行时裁决基础）、`../aind-env-tidy/references/governance-standards.md`（E3 对账判据指针）
