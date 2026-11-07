# Design

## Context

见 `proposal.md`「Why」。设计只需记住三条现状约束：

1. **活数据只在 db 里**。`session_v2`（1213 行）持有 worktree 会话与 `time_idle`；legacy `session` 表停在 2026-09-25。HTTP `/api/session` 读的是后者——不报错，只返回空集。
2. **`opencode db` 是发行版一等子命令**。`opencode db "<SELECT>" --format json` 实测：命中返回对象数组，空集返回 `[]` 且 exit 0，坏 SQL 返回 `exit 1` + 错误消息。**空与失败可区分**，这是换代成立的技术前提。
3. **共享引擎不可单边改语义**。`worktree_inventory.py` 同时供 `and-env-tidy` / `and-worktree-audit` 消费；`classify-contract.md` 的会话闲置判定明确取 `time_updated`。本轮只能在契约上**加字段**，不能改 tidy 的既有判定。

## Goals / Non-Goals

**Goals:**

- 采集层：`opencode db` 成为一审入口，消掉 projectID 解析、会话清单、worktree 注册表三处静默降级。
- 报告层：现场行以**会话标题**为人话索引，change 与进度为行内事实，地址下沉附录；B/C 载体由附表承接，覆盖不丢。
- 判定层：E3 由 `worktree` 表与 `git worktree` 的差集机械判定，不再靠工具通道手工补证。

**Non-Goals:**

- 不改 `and-env-tidy` 的闲置判定口径（`time_updated` 保持），不改 `classify-contract.md`。
- 不改判据本体（在途 = 未完成 × 活跃、14 天政策线、值得/可以双轴、E1/E2/E4、L2.5 四分类）。
- 不改两面报告结构与 `#` 编号回指、受控动作词表、排版禁令、§八 提交义务。
- 不引入 SQLite 直连、不引入新依赖、不做写操作。

## Decisions

### D1 一审入口定为 `opencode db`（SELECT-only）

**取舍**：`opencode db` 优先 → HTTP API → CLI。理由不是"能读 db"，而是**失败可见**：db 路径 schema 漂移会 `exit 1` 且带 `no such column`，API 路径读冻结表却返回合法空集。旧红线的立意（防实现细节漂移）在旧路径上已被更隐蔽地破坏，故改红线而非绕开。

**备选否决**：起 `opencode serve` 探 `/doc` 找服务 `session_v2` 的路由（成本高、仅本机、且解决不了 API 版本契约与数据面表分叉的问题）；保持红线不变、报告标注「会话不可达」（等于承认报告永久缺主键）。

### D2 三条查询就是全部新采集面

| # | SQL | 用途 | 失败语义 |
|---|-----|------|---------|
| Q1 | `select id, worktree from project` | 解析完整 projectID | 非空结果里按归一化 `worktree` 精确匹配；未命中 → `not-found` |
| Q2 | `select id, directory, title, time_created, time_idle, time_updated, project_id, parent_id from session_v2 where project_id = '<id>'` | 标题 + 真实空闲时间 | 空集 = 该项目确无会话（合法）；exit≠0 → `db-failed:<...>` |
| Q3 | `select project_id, directory, strategy, time_created from worktree where project_id = '<id>'` | 已保存 worktree 注册表 | 同上 |

- `<id>` 先经 `is_full_project_id`（40 位十六进制）校验再拼入 SQL；不满足则**不发起查询**并记 `skipped:invalid-projectID`——这是对"引号纪律"的补充：不拼 shell，也不拼任意输入。
- Q1 取全表（162 行）在 Python 侧匹配，避免 SQL 字符串比较受 Windows 路径大小写 / 分隔符影响。
- **`project.worktree` 是唯一 canonical**。`project_directory` 表实测同目录存在 `D:\code\projects\myagent` 与 `D:/code/projects/myagent` 两种写法、`type` 三态（root/main/null），[禁止] 用作解析源。
- Q2 的 `parent_id` 用于会话归组：同目录多会话（实测 `clever-lagoon` 4 条）取**顶层会话中 `time_idle` 最新者**作标题，其余只计条数；[禁止] 把子会话标题升成现场主键。

### D3 三级回退与失败语义

```
db ──ok──> 采用，source = "db"
 │
 └─fail─> HTTP API ──ok──> source = "api"（记 db 失败原因）
             │
             └─fail─> CLI ──ok──> source = "cli"（记 api 失败原因）
                        │
                        └─fail─> 空清单 + 明确 source（db-failed / api+cli-failed:<...>）
```

- **空集不是失败**：`[]` + exit 0 = 合法的「没有对象」；只有非零退出或 JSON 解析失败才算失败。这条必须写进契约，否则又会退回静默空集。
- `run()` 的 JSON 解析统一修 BOM：`json.loads(text.lstrip("\ufeff"))`（CLI 输出实测带 UTF-8 BOM，是旧 `cli-failed:invalid-json` 的直接成因）。
- 回退链只在**同一类数据**内部降级；`opencode db` 整体不可用时，三处一起降级并各自记因，不混用"半 db 半 API"的拼接结果。

### D4 四条护栏（与契约同处落笔）

1. **SELECT 闸**：执行前 `sql.strip().lower().startswith("select")`，否则拒绝执行并抛 `non-select-rejected`。`opencode db` 本身能跑 INSERT，闸在本模块，不依赖上游。
2. **argv 数组**：`run([opencode_bin, "db", sql, "--format", "json"])`，永不 `shell=True`、永不拼字符串——Windows PowerShell 不会吃掉引号。
3. **schema 指纹**：`db_probe` 记录 `opencode --version`、命中表名（`session_v2` / `worktree` / `project`）、单条查询耗时；原值进报告「口径与记因」。
4. **不碰 db 文件**：`[禁止]` 以 sqlite3、`Path.open`、`db path` 返回值等任何方式直接读写 `opencode.db`。

### D5 活跃信号：审计取 `time_idle`，契约加列不加改

- Q2 同时返回 `time_idle` 与 `time_updated`。`sessions[]` 增 `time_idle`（毫秒原值），`time_updated` 原样保留。
- `site_last_activity` 的会话侧改取 `time_idle`（现场型 = max(目录内 `time_idle`, committerdate)）；`time_idle` 不可得时回退 `time_updated` 并记因。
- 明确不动 `classify-contract.md`：tidy 的 `session_active()` 继续用 `time_updated`；tidy 若将来改 `time_idle`，另立 change。**这是有意留的边界**，写进契约版本记录，避免后人误以为漏改。

### D6 报告身份：双层看板 + 三层分工

```
主表（现场行，人读单位）
现场(会话标题) | 在做什么 | change / 进度 | 活跃 | 建议下一步
   |                |             |
   |                |             +-- 事实层：change 名 + done/total + A/B/C
   |                +----------------- 事实层：§5.1 合成（领先提交主题 + proposal Why）
   +---------------------------------- 索引层：会话标题（无会话 -> HEAD 提交主题兜底，标「信号弱」）

附表（无现场在途）
change | 载体形态 B/C | 进度 | 活跃 | 建议下一步

附录（定位层，只在证据附录）
目录 | 分支 | 提交短哈希 | 判据字段投影 | 复跑命令
```

- **标题是索引，不是内容**：§5.1「[禁止] 单独以会话标题充当主要内容」原样保留。标题回答"这是什么事"，change/提交回答"实际做到哪"——陷阱 4（标题与实际不符）由此仍被防住，只是不再因噎废食把主键让给分支。
- **一个现场一行**：同现场携带多个 change（实测 `sandbox-concepts-article` 4 个）时行内并列进度，[禁止] 拆成多行；B/C 载体进附表。
- **字母前缀保留**：`载体A` 是「A 现场承载」的形态缩写，避免与「现场 A」混淆；形态三分定义与判据不变。
- **地址下沉**：结论页 [禁止] 出现目录、分支、提交短哈希（沿用既有限制并明确扩展到现场行）；附录逐现场给出可粘贴的 `git -C <目录>` 命令。

### D7 E2 无会话时以 HEAD 提交主题兜底

`eager-forest` @ `2662315` 这类 detached 现场已有标题；`playful-cactus` / `sunny-eagle` / `eager-canyon` 无任何会话。这类现场的对象列写 `detached HEAD <短哈希> · <HEAD 提交主题>`，并在附录标 `session_source=db` 且「无会话记录」——**不再写「（无会话关联）」后留空**，因为空值本身无法支撑裁决。

### D8 E3 机械化：注册表与 git 的差集

```
worktree 表(Q3) ∖ git worktree list  = 注册表幽灵（记录在、git 无）
git worktree list ∖ worktree 表(Q3)  = 无会话孤儿（git 在、记录无）
两者皆空                              = 正常
```

- 两侧目录先 `normalize`（正斜杠 + 小写比较），[禁止] 用原始字符串直接比。
- 差集只产出**判定**；空壳 / 被引用 / 非空的处置对账仍指针 `../and-env-tidy/references/governance-standards.md`，[禁止] 复述。
- 保留 `orphan_records` 键名与结构，改由 Q3 供数（API 失败才回退），消费方零迁移。

### D9 头部记因由 4 行增为 5 行，组装顺序不变

- 新增第 5 行「口径版本」：`audit-standards <版本> · opencode <版本> · 命中表 <session_v2/worktree>`——回答"这份报告是按哪版口径、读的哪套表出的"，schema 漂移可追。
- 原 4 行（盘点时刻 / master tip / 执行入口 / 数据面计数）不动；解释性记因仍下沉附录「口径与记因」。
- **先附录后结论页**的组装顺序、`#` 编号回指、受控动作词表、排版禁令全部继承 0.5，不重开议题。

## Risks / Trade-offs

- **[db JSON 形状随 opencode 升级漂移]** → D4 护栏 3 留指纹；查询失败 `exit 1` 显式报错，按版本改 SQL 而非改报告口径。
- **[标题会变 / 与实际不符]** → 标题只做索引（D6），事实取 change 与提交；证据附录始终并列 change 名与 `git log` 主题，人被标题误导时可一眼对齐。
- **[db 被 WAL 锁 / 查询变慢]** → `opencode db` 走同一 SQLite 只读语义，实测单查毫秒级；若超时记 `db-failed:timeout` 并回退，不阻塞盘点。
- **[同目录多会话取谁]** → D2 取顶层 + `time_idle` 最新 + 计条数；不猜"哪条是主会话"。
- **[共享引擎回归]** → `worktree_inventory.py` 是三 skill 共用面，改动必须保持既有键与语义；新增键只增不改，tidy 的 `time_updated` 路径不被触碰（D5）。
- **[报告变长]** → 双层看板让现场行从 20+ 降到 17，附表只承载 B/C；同质对象折叠规则沿用 0.5，长度风险反而下降。

## Migration Plan

1. 契约先行：`inventory-contract.md` 补 D2/D3/D4/D5（数据源表、三级回退、护栏、`time_idle` 键）。
2. 脚本落地：`worktree_inventory.py` 新增 `opencode_db()` + `db_probe`，改 `resolve_project_id` / `fetch_sessions` / `fetch_worktrees_api`，`run()` 修 BOM；输出键只增不改。
3. 标准落地：`audit-standards.md` §3.2 / §5.1 / §5.2 / §四 E3 / §六 / §七 与版本记录；`SKILL.md` 红线、义务 L0、Step 5、description。
4. 装配面：跑 `and update`（或按入口同步 `.opencode/skills/and-worktree-audit/`），核验副本与源仓一致。
5. 验收：在 myagent 实跑一轮，按 proposal「验收」四条自查；回滚策略 = 三层代换各自有独立函数边界，单点回退不影响旧键消费方。

## Open Questions

- `and-env-tidy` 是否改用 `time_idle` 作会话闲置信号——本轮明确不做（D5），待其自身迭代时评估；不影响本 change 落地。
- `worktree` 表若在未来版本被重命名，Q3 的指纹会显式报错；届时只改 Q3 表名，报告口径无连带。
