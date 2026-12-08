# Design

## Context

本 change 的动机见 `proposal.md`。设计只需回答四类指标如何从既有事实源只读派生、口径如何固定、V0 基线如何复核。现状约束（2026-12-05 在 `feature/converge-inventory-engine` worktree 核实）：

- **运营环未建**：`docs/charter.md:33` 记运营环「未建」，`:107-109` 只列已有碎片；本 change 不建环，只补观测面。
- **DSH 会话日志**：`~/.dsh/sessions/<mangled-cwd>/session.v4.jsonl.zstd` 可解码；`dsh_source.py` 只读首帧，`dsh_sessions.py` 只枚举投影 / 归档态，二者都不提供全帧扫描。全帧读取器由同批 D-44 的 `skills/_shared/dsh_session_log.py` 提供，本 change 只消费，不另写 zstd 解码。抽查 `--D-code-andops--` 下 77 个会话目录（7 个顶层 + 70 个子代理），原始 `skill-invocation` 79 条，按种子边界去重后 6 条。
- **台账事件流**：`dev-notes/ledger/events/*.jsonl` 共 482 条（register 191 / close 159 / dispatch 111 / update 18 / reject 2 / grade 1）；`ledger.py stats` 只给当前开放数、按月 register 与派发链，无时间序列；其中 102 条 register 与 43 条 close 是 `ledger-migrate` 迁移批次，`ts` 统一为 2026-11-20，不是业务日。
- **change 目录**：`openspec/changes/` 有 12 个活动 change、`archive/` 有 389 个归档；两边都能读到 `.openspec.yaml` 的 `created`，归档目录名 389/389 带 `YYYY-MM-DD` 前缀。
- **载体盘点**：`worktree_inventory.py` 的 `git worktree list --porcelain`（`:398-424`）只有 path / HEAD / branch，`for-each-ref`（`:441-460`）的 `committerdate` 是最后提交时间；都没有 worktree / 分支创建时间。
- **既有分析脚本**：`iteration_metrics.py` 是 `dev-notes/analysis/iteration-efficiency` 报告 §八 的固定窗口复现脚本（默认 2026-09-25..2026-10-09），只碰 git 与归档目录名，无会话 / 台账逻辑。

## Goals / Non-Goals

**Goals:**

- 单一只读入口派生四类指标：skill 命中面、迭代载体面、change 面、台账吞吐面。
- 固定每类指标的时点锚、去重规则、降级记因与覆盖率，使 V0 基线可复核。
- 产出 V0 基线（README + JSON）与重跑命令；不改变任何产品行为。

**Non-Goals:**

- 不建运营环、不做事故 / 反馈闭环、不做遥测 / 埋点 / 仪表盘。
- 不重复 D-44 的 token 成本账；不把会话正文或 token 字段写入基线。
- 不回溯重建「历史某日的在途存量」；不补迁移前的登记日。
- 不挂定时任务 / CI，不以本 change 修改 `openspec/specs/`。

## Decisions

**D1 skill 命中面：只计顶层会话、按 seed 边界去重、原始与去重双报。**

- 计数单元：目录名为 `session-*` 且 `parent_id=None` 的顶层会话；裸 id 的子代理会话不计入命中，单独报 `subagent_sessions` 数量（其 `user/message` 流会重放父会话种子）。
- 事件：`type=user/message` 且 `data.source.kind=skill-invocation`，名称取 `data.source.name`。
- 去重：取该会话**最后一条** `session/end-seed` 的帧下标，只统计其后的命中；之前的命中属于继承前缀（分叉 / 子代理种子重放），不计。抽查结果：79 条原始命中中 73 条在种子边界之前，去重后 6 条且全部落在顶层会话；不设边界会把约 13 倍放大写进基线。
- 边界缺失：无 `session/end-seed` 的会话，若同时无有效 user/message，按空会话排除；否则记 `no-seed-boundary` 并从命中数排除，单列计数，不猜。
- 会话覆盖：分母 = 至少有 1 条有效 user/message 的顶层会话；分子 = 有 ≥1 条去重后命中的顶层会话。零命中清单 = 当前 `skills/aind-*` 目录名减去去重后命中名；历史 `and-*` 名原样留在 `legacy_names`，V0 不自动映射。
- 点名 / 自动触发：当前日志 `source.form` 79/79 全为 `instructions`，没有可分列字段；V0 只报 `form` 分布，不伪造分列。
- 日归属：按会话帧 `time`（毫秒纪元）转 Asia/Shanghai 日期；原始时间戳保留在输出中。

备选：扫描全部会话目录（会把种子副本计成真实命中）；按内容哈希全局去重（会把同一会话内合法的重复注入折叠掉）；只按顶层会话计且完全排除子代理（会漏掉「子代理真实调用」这一当前尚无可见样本的形态）。V0 取边界法，子代理只报数量、不参与命中分母。

**D2 迭代载体面：新开以 dispatch 时点为锚，在途存量只做当前快照。**

- 每日新开 worktree / 迭代：按台账事件流中同一 `change` 的**最早 dispatch 事件 `ts`** 计一次并归日；无 dispatch 时回退 `openspec/changes/<change>/.openspec.yaml` 的 `created`（记 `anchor=change-created`）；两者都无记 `unobserved`，不臆断。
- 为何不用分支创建时间：`git worktree list --porcelain` 没有创建时间，`for-each-ref` 的 `committerdate` 是最后提交时间；台账 `dispatch` 是唯一稳定且可回溯的「开树 / 派发」时点，payload 的「承接:」三段可交叉核对。
- 在途存量 / 在途时长：只做**当前快照**。以 `worktree_inventory.py` 的只读盘点为源，在途对象 = 非 master 的 git worktree ∪ `feature/*` 中 `merged_to_master=false` 的分支，按分支名去重（同一分支既有 worktree 又有分支记录只计一次）；在途时长 = 快照日 − 锚日（dispatch 优先、`created` 回退），无锚记 `unanchored`；输出显式标 `snapshot_only: true`，不产出历史存量序列。
- 降级：`worktree_inventory` 不可读 / 宿主无注册表时，退化为 `.agents/worktrees/*` 目录存在性并记因，不把降级读成 0。

备选：用 `git log` 首提交或目录 mtime 当开树时点（rebase / 克隆 / 检出都会改写）；按 dispatch 事件数计「新开树」（同一 change 多次派发会重复计数，故取最早一次）。

**D3 change 面：`created` 与归档目录名两个日期锚，天粒度闭环。**

- 每日新开：遍历 `openspec/changes/` 的活动目录与 `archive/` 全量，读 `.openspec.yaml` 的 `created` 日期；归档 change 的 `created` 同样在归档目录内。当前 12 个活动 + 389 个归档全部有 `created`。
- 每日归档：取 `openspec/changes/archive/<YYYY-MM-DD>-...` 目录名的日期前缀；当前 389/389 可解析，且没有「归档日早于 created」的负值样本。
- `proposal→archive` 周期：以 `created` 到归档目录日期计算日历天差；`proposal.md` 生成时点没有独立稳定锚，`created` 与 proposal 通常同日，V0 明示指标实际口径为 `created→archived`。同日完成记 0 天，不把天粒度伪装成小时粒度。

备选：用 `proposal.md` 的 git 首次提交日期（受重命名 / 移动 / 分支合并影响，且需逐文件 `git log`）；用文件 mtime（克隆 / 检出会重置）。

**D4 台账吞吐面：`stats` 扩可选日序列，迁移批次单列，不补历史登记日。**

- 读面：`ledger.py` 新增只读 `ledger_timeseries(root, since, until)`，`stats --daily` 输出 `timeseries`；默认 `stats` 的键保持不变。
- 活动日：按事件 `ts` 的日期归日（append 时点）；`close` 另取 payload `关闭日` / `日期` 作为 lead time 的关闭日，缺失时回退 `ts` 并记 `close-date-fallback`。
- 迁移批次：`actor=ledger-migrate` 的 102 条 register 与 43 条 close 的 `ts` 统一为 2026-11-20，是迁移写入时点而非业务日；V0 整体记 `migration_batch`，**不进入日序列**。日序列起点取迁移批次后第一天（当前 2026-11-21）。
- 开放积压：以当前 `ledger_stats` 的 `open` 为终点，按日净变（register − close − reject；retype 按源册 −1 / 目标册 +1 同日）反推日末存量；避免把迁移事件按业务日重排造成负存量。
- lead time：只对「register 非迁移批次 + close 有效关闭日」配对计算 `关闭日 − register ts 日`，报 `pairs_usable / closes_total`、中位数 / p90 / 最大值；当前抽查 161 条 close/reject 中仅 45 对可用，其余记 `unavailable`，不插补。
- grade：当前显式 `grade` 事件仅 1 条，`register` 携带评分 191/191；V0 并列报 `grade_events` 与 `register_with_score`，不把「登记内联评分」伪造成 grade 日序列。
- 兼容：`registers_by_month` 等旧键保留；`--daily` 追加 `timeseries`，所有新字段带 `coverage` / `reasons`。

备选：在脚本侧另写一套 JSONL 解析（与 ledger schema 二次漂移）；按 payload 业务日全局重排（迁移批次会产生负存量与不可解释的 lead time）。

**D5 派生落点：新增 `loop_ops_metrics.py`，不扩 `iteration_metrics.py` 的 CLI。**

- 新增 `skills/_shared/loop_ops_metrics.py` 为四类指标唯一入口；复用 `dsh_session_log` 的目录发现 / 首帧元数据 / 全帧流式 / `row_identity` / `session_chain`（D-44 交付的只读读取器），复用 `dsh_sessions` 的归档态口径，复用 `ledger.py` 的 `ledger_timeseries`，复用 `worktree_inventory` 的盘点 JSON，复用 `iteration_metrics` 抽出的归档日期函数。
- 实施前置：`skills/_shared/dsh_session_log.py` 由 D-44（`derive-context-cost-ledger`）先合入；未合入时本 change 不实施 skill 段，也不自建解码器（实施顺序见迭代 README）。
- 盘点取数：固定 `worktree_inventory.py --json` 全量（`summarize-engine-output` 合入后默认输出已收为摘要，`--json` 保留现行全量语义）；本 change 不消费摘要层。
- 守卫：`grep -n "import zstandard" skills/_shared/loop_ops_metrics.py` 无命中；全部 zstd 解码只经 `dsh_session_log`，本脚本只做指标派生。
- `iteration_metrics.py` 只做行为等价抽取（`archive_entries(repo)` 返回日期 + 名称，`archived_in_window` 改为消费它），不把 zstd 解码 / 台账重放塞进去：它的契约是「复现 iteration-efficiency 报告 §八 的固定窗口数字」，默认窗口 2026-09-25..2026-10-09；混入会话扫描会把单次分析工具变成通用 CLI，并给它引入可选 zstd 依赖。
- 不扩 `iteration_metrics.py` 为主入口的理由：定位冲突（报告复现 vs 运营观测）、口径冲突（git 提交 / 耐久源 vs 会话事件 / 台账事件）、依赖冲突（纯标准库 vs 可选 `zstandard`）。
- 输出：`meta`（repo / home / 窗口 / as_of / 来源 / 原因）+ `skill_hits` + `carriers` + `changes` + `ledger` 四段；`--json` 排序稳定；`--since/--until` 按事件时间截断；缺 zstd 时报 `zstd-unavailable` 并跳过 skill 段，其他段照常。
- 只读边界：脚本不写仓库、不调用宿主 CLI、不把会话正文写入基线（只取 `source.kind/name/form` 与帧时间）。

备选：把四类指标全塞进 `iteration_metrics.py`（短期少一个文件，长期职责与依赖都混）；另写台账 JSONL 解析器（口径漂移风险高于复用成本）。

**D6 V0 基线：固定窗口、稳定键可复核、快照键明示不可回溯。**

- 落点：`dev-notes/analysis/20261205-loop-ops-metrics-v0/README.md` + `baseline-20261205.json`；实施日若晚于 20261205，目录名改用实际首跑日，README 记计划锚。
- 固定窗口：`--since 2026-08-01 --until 2026-12-05`，按事件时间截断（会话帧 `time`、台账 `ts`、归档目录名不可变）；`meta` 存完整命令、repo、home、Python / zstandard 版本、源文件数量与最大事件时间。
- 稳定键：`skill_hits` / `changes` / `ledger.daily` / `ledger.lead_time` 在固定窗口内重算应 JSON 等值；快照键 `carriers.in_flight` / `carriers.anchors` 标 `snapshot_only`，重跑允许随现场变化，差异只记录、不改基线。
- 复核方式：同一命令重跑，输出到临时文件；用 `python -c` 对上述稳定键做 JSON 等值断言，0 差异记通过；快照键差异逐项写入 README「快照漂移」。
- 刷新节奏：V0 冻结，不挂定时任务、不进 CI；仅当口径变更或需要新基线时显式升版（V0→V1），旧基线保留。

备选：挂治理轮自动刷新（会把现场漂移混进基线，违背「可复核」）；只存 README 数字不存 JSON（无法机械复核）。

## Risks / Trade-offs

- [分叉去重依赖 `session/end-seed` 语义] → 当前 77 个会话中 61 个缺该帧（多为子代理），2 个空顶层会话也缺；全部入 `excluded` 计数。测试覆盖「有边界 / 无边界 / 空会话」三种合成日志，README 记录宿主版本与口径版本，不静默吞掉。
- [口径漂移：skill 改名、归档命名、迁移批次] → 只报原始名，`legacy_names` 不自动映射；`migration_batch` 永久单列；基线带 `caliber_version`，口径变更必须升版并重跑。
- [在途存量不可回溯] → 强制 `snapshot_only: true`；README 只给当前快照与锚覆盖率，不产出历史存量曲线。
- [可选依赖 `zstandard` 缺失] → 记 `zstd-unavailable` 并跳过 skill 段，change / 台账 / 载体三段继续；禁止把缺失读成 0 命中。
- [D-44 读取器未先行交付] → skill 段以 `dsh_session_log` 存在为前置；缺失时记 `reader-unavailable` 并跳过 skill 段，不自写解码、不把缺失读成 0 命中。
- [台账 `stats` 兼容性] → 默认输出键不变，`timeseries` 仅在 `--daily` 出现；新增测试锁定旧键，并覆盖迁移批次、关闭日回退、retype 与负存量防护。
- [时区 / 日界] → 统一 Asia/Shanghai 日桶；所有原始时间戳保留在 JSON，避免跨时区复核差异。
- [样本期短 / 迁移前数据缺失] → lead time 只报可用覆盖（当前 45/161）；不外推、不插补，README 明示「迁移前不可观测」。

## Migration Plan

1. `ledger.py` 加 `ledger_timeseries` 与 `stats --daily`；先跑旧 `stats` 对比默认键不变。
2. 新增 `loop_ops_metrics.py`：先接 change 面、台账面与载体面（无 zstd 也可跑）；skill 段等 D-44 的 `dsh_session_log.py` 合入后接入。
3. `iteration_metrics.py` 做行为等价抽取，跑其默认命令对比 `--json` 输出不变。
4. 跑固定窗口生成 V0 基线与 README；按 D6 复核稳定键。
5. 同步 `.dsh/skills/_shared`，跑 `check_skill_copy_sync.py`、目标测试与 `openspec validate`。

回滚：删除新脚本 / 基线，回退 `stats` 新增参数与 `iteration_metrics` 抽取即可；无数据迁移、无入口变更、无写链影响。
