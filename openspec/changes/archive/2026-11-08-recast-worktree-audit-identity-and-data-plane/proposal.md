# Proposal: recast-worktree-audit-identity-and-data-plane

## Why

2026-11-07 myagent 实跑报告暴露两个缺陷，且同源：**报告用机器坐标认人，数据面又在静默给空答案。**

- **身份不可读**：结论页把现场写成「载体A 现场 `brave-panda`，分支 `feature/windows-nginx-frontdoor`」——分支与路径只能定位，不能回答「这是什么事」。人做取舍时读的应是「它是什么」，而现在这个位置是空的。`sandbox-concepts-article` 一个现场摊成 4 个 change 行，反而丢失了「我有几个现场、各自在干嘛」这个原始问题。
- **「会话标题查不到」是误判**：`session_v2` 活表里有 43 条 worktree 会话标题（`quiet-lagoon` → 「迁移到 31.115」、`kind-lagoon` → 「Active 机器切换到 115」……），一条没进报告。原因是三层静默降级：API 读的是 2026-09-25 起冻结的 legacy `session` 表（worktree 会话 0 条，不报错）；CLI 回退的 JSON 带 UTF-8 BOM，`json.loads` 崩后被记为 `cli-failed:invalid-json`；真身 `session_v2` 无人读。同一轮还并发了 `projectID` 解析回退 `arg`、`worktrees_api` 不可得两处降级。

静默错答案比读实现细节更危险：旧红线「[禁止] 直连 opencode SQLite」在字面上堵死了唯一能读到活表的入口，而「守规矩」的 API 路径给出的是 43 天前的空集。opencode 自带 `db` 子命令（`opencode db "<SELECT>" --format json`）实测直出活表，schema 漂移会显式报错——正合红线立意。故本轮同时换数据面与换身份，不补列。

## What Changes

- **数据面契约换代（一审入口 = `opencode db` 只读 SELECT）**：`worktree_inventory.py` 采集链改为 `opencode db` → HTTP API → CLI，逐级失败 [必须] 记因，[禁止] 吞成空集；三条查询覆盖全部缺口——`project` 表解析完整 projectID、`session_v2` 取会话标题与真实空闲时间、`worktree` 表取已保存 worktree 全量。四条护栏同写入契约：①SQL 以 `select` 开头，非 SELECT 拒绝；②报告留 schema 指纹（opencode 版本 + 命中表名 + 查询耗时）；③显式回退链；④`subprocess` 参数数组传 SQL，不拼 shell 字符串。
- **两处只读红线改写为同一句**（`audit-standards.md` §六 + `SKILL.md` 安全红线）：元数据 [必须] 经 `opencode db` 只读查询（第一优先，失败按回退链记因）；[禁止] 以 sqlite3 或任何方式直接打开 db 文件；[禁止] 非 SELECT 语句。红线作用域与「只读不自动修」纪律不变。
- **报告身份换代——双层看板**：主表按**现场**立目，行 = `会话标题 | 在做什么 | change / 进度 | 活跃 | 建议下一步`；会话标题作**人话索引**（回答「这是什么事」），change 与进度作**行内事实**（回答「实际做到哪」），二者分工不混。无现场在途（B 分支承载 / C master 登记未开工）单独成附表，覆盖不丢。地址 / 分支 / 哈希下沉证据附录，结论页不出现。
- **活跃信号修正**：审计侧改用 `session_v2.time_idle`（真正停手时间），不取 `time_updated`（被 TUI/桌面端浏览抬升，实测同一会话被抬约 5 分钟）；契约新增 `time_idle` 字段而非替换 `time_updated`，`and-env-tidy` 的闲置判定语义本轮不动（见 Impact）。
- **E3 机械化**：`worktree` 表 ∖ `git worktree` = 注册表幽灵；`git worktree` ∖ `worktree` 表 = 无会话孤儿。不再靠工具通道手工补证；处置语义仍指针引用 `and-env-tidy` 对账判据。
- **保留项**（不随本轮推翻）：两面结构与 `#` 编号回指、受控动作词表、排版禁令、组装顺序；载体形态 `A/B/C` 字母前缀（与「载体A 现场」消歧）；E2 无会话时以 HEAD 提交主题兜底；§5.1「[禁止] 单独以会话标题充当主要内容」——标题只做索引，不做事实。
- **作废项**：上一轮 6-hunk 方案（结论页加地址列 / 动词要点加目录 + 分支）整体作废，其前提「会话不可得」已被证伪。

## Capabilities

> 本仓 openspec 不设 specs（AGENTS.md §六.9：能力行为归 `skills/` 随包文件），已设 `skip_specs: true`。

### New Capabilities

- 无（本仓禁止重建能力 spec 目录）。

### Modified Capabilities

- 无（数据面与报告口径变化落 `skills/_shared/` 契约与 `audit-standards.md` / `SKILL.md`，不落 openspec specs）。

## Impact

- `skills/_shared/references/inventory-contract.md`：数据源表补 `opencode db` 三条查询与回退顺序；「CLI 回退」章改为三级回退 + 四条护栏；输出 JSON 增 `time_idle` / `session_source: "db"` 等原值；版本记录补条目。
- `skills/_shared/worktree_inventory.py`：新增 `opencode db` 查询通道（含 SELECT 校验、参数数组、`utf-8-sig` 容错）；`resolve_project_id` 改用 `project.worktree`（不用脏的 `project_directory`）；`fetch_sessions` 读 `session_v2`；`fetch_worktrees_api` 改由 `worktree` 表供数并保留 API 回退；`orphan_records` 判定源同步。纯标准库、命令面零新依赖（`opencode` 已在 `requires.bins`）。
- `skills/and-worktree-audit/references/audit-standards.md`：§3.2 行结构改双层看板（现场行 + 无现场附表）；§5.1 标题升级为索引信号（事实仍取领先提交 + proposal）；§5.2 活跃取源改 `time_idle`；§四 E3 机械化；§六 红线改写；§七 结论页字段与头部记因（增口径版本行）；版本 0.5 → 0.6。
- `skills/and-worktree-audit/SKILL.md`：安全红线同步、义务 L0 与 Step 5 的看板口径更新、description 提及双层看板与人话索引；版本 0.3.0 → 0.4.0。
- `.opencode/skills/and-worktree-audit/`：装配面副本同步（存量副本为 0.1.1，属滞后）。
- **跨 skill 影响（有意留边界）**：`and-env-tidy` 的会话闲置判定经 `classify-contract.md` 取 `time_updated`，本轮只新增字段不改其语义——避免把一次报告改造扩散成 tidy 口径变更；tidy 后续是否改用 `time_idle` 另立 change。`worktree_inventory.py` 是共享引擎，新增查询对其余消费方是纯增益（同样消掉静默空集）。
- 消费方影响：本报告无程序化消费方（`and-feature-discard` 只读 `and-env-tidy` 治理报告），重排不破坏下游契约；§八 落盘与提交义务、只读边界不变。
- 验收：在 myagent（17 现场 / 20 条 worktree 会话）实跑一次，报告须做到——① 每个现场有人话标题，无会话现场标「信号弱」或以 HEAD 主题兜底；② 幽灵 / 无会话孤儿为表差集机械判定；③ 报告头部可追 opencode 版本与命中表名；④ `and update` 后装配面副本与源仓一致。
- 未决记录（不阻塞）：`opencode db` 输出若在版本升级中改变 JSON 形状，会显式报错而非静默降级——按护栏②的指纹可追到断点，届时改查询而非改口径。
