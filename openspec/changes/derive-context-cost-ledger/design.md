# Design

## Context

动机见 `proposal.md`；本设计只讨论「怎么派生、怎么复算、与 D-46 怎么分工」。

现状与约束（2026-12-05 复核）：

- `skills/_shared/iteration_metrics.py`：136 行、纯标准库、`argparse` + `--json`、只读，服务于迭代效率报告（提交 / 耐久源 / 归档变更计数）；不被任何 `aind-*` skill 引用，也无对应单测。它是「分析用只读脚本」的既有范式，不是通用度量框架。本变更**不修改**它（见 D7）。
- 读取面已有两块：`dsh_source.py` 负责会话目录发现与首帧读取（`read_first_frame`，stdlib `compression.zstd` 优先、`zstandard` 兜底）；`dsh_sessions.py` 只读投影、首帧与归档态。两者都不做全量事件解析。
- 日志形态：`~/.dsh/sessions/<mangled-cwd>/<session-id>/session.v4.jsonl.zstd`，多 zstd 帧、逐行 JSON。首帧是 `session`，含 `id / createdAt / cwd / parentSession / origin / isSeeded / delegationDepth`。
- 关键字段：`assistant/message.data.usage`（`inputTokens` / `outputTokens` / `cacheReadTokens` / `totalTokens`；复核时点全部带 usage，`totalTokens == 三列之和`，`cacheWriteTokens` 零出现）；`turn/start`；`user/message.data.source.kind` + `data.id`；`assistant/message.data.message.id`；`tool/call.data.callId`；`tool/result.data.message.toolCallId`；`request/context`（本变更不用）。
- 复核时点本仓会话：77 个日志文件（7 个 top-level + 70 个子会话），约 36MB 压缩 / 160MB 解压，单文件最大解压 8.5MB；`assistant/message` 约 4.8 千条，其中复制调用固定为 1,816 条（约占复核时点 37%，随新会话唯一调用增长而摊薄）；同一 message id 跨会话重复 609 例、会话内重复 0 例；`user/message` 792 条 / 唯一 556 条，`tool/result` 6,696 条 / 唯一 4,561 条。日志在复核过程中仍在追加（15 分钟内总行数 38,469 → 39,181），因此账必须是**带时点截断的快照**，不能把「跑一次」当成「当前全量」。
- 既有分析 `dev-notes/analysis/20261130-token-cost-anatomy/README.md` 给了 V0 口径与快照数字，但其主会话 `b04e8bb3` 已不在宿主（2026-12-05 复核无该 id），旧数字不可复算，只能作引用对照。
- `zstandard` 0.25.0 在宿主 Python 3.12 可用；3.14 stdlib `compression.zstd` 路径保留。`ZstdDecompressionReader` 的 `readline` / 迭代直接调用会抛 `io.UnsupportedOperation`，需 `io.BufferedReader` 包装；多帧必须 `read_across_frames=True`（已实测）。

## Goals / Non-Goals

**Goals:**

- 一条命令从项目会话目录派生可复算的成本账：每轮 / 每动作（step）/ 每会话的 `output` / `input` / `cacheRead` 三列、调用数、上下文 / 次、miss 占比、新注入字节。
- 账是**快照**：以事件时间 cutoff 冻结，落 canonical JSON + 摘要，`--verify` 可判定「同 cutoff 复算是否一致」与「源是否漂移」。
- 与 D-46 共用一套日志读取器与事件身份键，避免第二套 zstd 解码和分叉去重口径。
- 落一版 V0 基线与指标口径，明确旧 125.2M 快照不可复算。

**Non-Goals:**

- 不估算货币成本（无单价表）；不输出 `totalTokens` 当账单；不做「省 token」承诺。
- 不做抽样统计、不推算总体、不做趋势/显著性判断。
- 不做实时采集、不调度、不新增遥测、不写宿主会话日志。
- 不改任何 skill 的 `SKILL.md` / `references/`、CLI、部署面与运行时裁决。
- 不实现 D-46 的 skill 命中 / 载体 / change / 台账吞吐指标；不重写 `iteration_metrics.py`。

## Decisions

### D1 日志读取面：按 cutoff 全量流式，不做抽样

- **全量而非抽样**：V0 账要的是可复算总量，抽样会让总量不可复核且没有可证的估计量；逐会话抽样只用于将来的性能分析，不进本变更。性能靠流式与早停，不靠抽样。
- **流式解码**：读压缩字节（单文件最大约 1.6MB）→ `sha256` → `io.BufferedReader(ZstdDecompressor().stream_reader(BytesIO(raw), read_across_frames=True))` 逐行 JSON。不整段解压后 `.read().split("\n")`（既有分析脚本的写法只适合单会话手算）。
- **cutoff 早停**：`--until` 取事件时间上界（epoch ms；默认 = 运行时刻，可用 ISO 8601 传入，落盘同时记 ms 与带时区 ISO）。读到第一条 `time > cutoff` 即停，避免触碰活动会话未写完的尾帧；若出现时间回退（复制历史插在中段等），改为读完并记 `non-monotonic-time` 警告。等于 cutoff 的行计入。
- **失败不静默**：逐源状态 `ok / tail-incomplete / decode-error / format-unknown / empty` 全部入 `skipped[]`（含 reason 与已解行数）；`--strict` 下非 `ok` 即退出 3（V0 基线与校验用 `--strict`）。
- 备选：① 整文件 `.read()`（内存与尾帧问题；弃）；② 随机抽样 N 会话（总量不可复核；弃）；③ 按文件 mtime 只读「静默」会话（会系统性漏掉最近最贵的会话；弃）。

### D2 三列口径：固定 `output` / `input` / `cacheRead`，不造第四列

- 三列直接取 `assistant/message.data.usage` 的同名字段。`input` = 全价 miss，`cacheRead` = 缓存读，`output` = 输出；`totalTokens` 只作不变量校验（观察值恒等于三列之和），[禁止] 当计费 token 直接乘单价。
- `cacheWriteTokens` 若出现：记入 `aux.cacheWriteTokens` 并参与 `totalTokens` 校验，但不进三列、不进 miss 占比与上下文读；它当前为零，无法从观测确认其计费语义，不臆断。
- 每一源做三项不变量检查并记 `warnings`：`totalTokens` 与列和一致、`usage` 存在、三列均非负整数。任一破裂只报 `usage-shape-drift`，不改写数值、不静默归零。
- 派生口径对齐既有分析 §7：调用数 = 唯一 `assistant/message` 条数；上下文 / 次 = (`input` + `cacheRead`) / 调用数；miss 占比 = `input` / (`input` + `cacheRead`)；全价当量 = `input` + `output`（展示项，不是金额）；读放大用 3.25 B/token **估算**并显式标注。
- 备选：把 `cacheRead` 并入 input 报「总输入」（会掩盖 miss，弃）；只报 `totalTokens`（无法判断缓存命中，弃）。

### D3 去重与归属：按事件身份去重，分叉与子会话都不重复计

- **身份键**（同一套供 D-46 复用）：`assistant/message` → `data.message.id`；`user/message` → `data.id`；`tool/call` → `data.callId`；`tool/result` → `data.message.toolCallId`（缺省回退 `data.message.source.callId`）。同一键在多份日志出现即复制，只计一次。
- **归属规则**：复制事件归给 `createdAt` 最早的会话（并列时按 session id 字典序），其余会话记 `inherited` 计数；若最早会话已不在（文件被删），归给现存最早并记 `origin-missing`。同键在不同会话出现且 `createdAt` 并列记 `ambiguous`（复核时点 0 例）。
- **分叉识别**：不依赖单一字段。top-level 的 `isSeeded: true` 是「带历史的新会话」标记（复核时 2 例），但最终以事件身份去重为准；`parentSession` 给子会话父子链。实测同一 message id 跨会话（含分叉副本与同父子会话）重复 609 例，会话内重复 0 例——身份去重有效。
- **子会话归属**：子会话的 `inherited` 不重复入账，`native` 归子会话自身；根会话行另给 `rollup`（根 native + 递归后代 native）。父链缺失记 `parent-unknown`，成环记 `cycle` 并停止上溯，不无限递归。
- **字节去重**：新注入字节同样按上述身份去重；否则分叉/种子副本会把一次性注入放大数倍（复核时 `user/message` 复制 236/792、`tool/result` 复制 2,135/6,696）。
- 备选：按会话级剔除「疑似分叉」（会误删分叉后新产生的真实调用）；按时间窗口聚合（无法精确到事件，弃）。

### D4 粒度与指标映射：轮 / 动作 / 会话三层，动作 = step

- 「每轮」：`turn/start` 计数；token 与调用按 `assistant/message.data.turn` 聚合；`turn` 缺失记 `turn-unknown`。
- 「每动作」：动作定义为 `(turn, step)`（`assistant/message.data.step`；复核时 step 与 assistant/message 近似 1:1，一个 step 可含多个 `tool/call`）。按 `(会话, turn, step)` 输出 `calls / input / output / cacheRead / toolCalls`。
- 「每会话」：按会话文件输出 `native` 行；根会话另出 `rollup` 行；`inherited` 单独计数，不进总量。
- 新注入字节：`user/message.data` 的 UTF-8 JSON 字节（按 `source.kind` 分桶）+ `tool/result` content 文本字节；`system/message`（每会话一条 system prompt）**不计入 V0 口径**，避免与 `agent-instructions` 来源重复，报告显式注明为 v1 候选。
- 除零保护：`calls = 0` 时上下文 / 次、miss 占比输出 `null` 并记 `no-calls`，不伪造 0。

### D5 账落盘与可复算性：快照 + canonical 摘要 + verify 三态

- **落点**：`dev-notes/analysis/20261205-context-cost-ledger/` 下 `report.md`（人读基线，符合 `dev-notes/analysis/<YYYYMMDD>-<主题>/report.md` 规范）与 `ledger.json`（机读账）。CLI 不隐式选路径：`--out <file>` 必填才写盘；无 `--out` 时只向 stdout 打印 JSON。父目录不存在则创建；写盘先临时文件再原子 rename，已存在则拒绝，`--force` 才覆盖。
- **ledger JSON（`schema: context-cost-ledger/v0`）**：`scope`（项目根、会话目录、`--session` 过滤、口径版本）、`cutoff`（`untilMs` + ISO）、`parser`（脚本版本、解码后端及版本、Python 版本）、`sources[]`（`sessionId / parentSession / origin / isSeeded / createdAt / version / sizeBytes / mtimeNs / sha256 / rowsIncluded / status`）、`skipped[]`、`totals`、`dedupe`（唯一数、复制数、`origin-missing` / `ambiguous`）、`perSession`、`perTurn`、`perStep`、`digest`。
- **摘要**：对 `schemaVersion + scope（不含绝对 home）+ cutoffMs + sources 的身份集合（sessionId/version/rowsIncluded，不含 size/hash/mtime）+ totals + dedupe + perSession/perTurn/perStep` 做规范 JSON（sorted keys、紧凑分隔符）`sha256`。`generatedAt`、路径、耗时、源 size/hash/mtime 不进摘要——它们会因日志追加而变化。
- **`--verify <ledger.json>`**：只读 ledger 的 scope/cutoff 重放（不采用本次 CLI 参数），三态：
  - `verified`（0）：摘要一致；若部分源 size/hash 变化（append-only 增长）另报 `driftSources`，不影响结论；
  - `mismatch`（1）：同 cutoff 摘要不一致——解析器版本变化、日志被重写或格式漂移；
  - `unavailable`（5）：scope 内源缺失，无法重放（旧会话已删属此态，不是重算为 0）。
- 退出码：0 成功 / 1 校验不一致 / 2 参数用法（argparse 默认）/ 3 严格模式有跳过源或无源 / 4 解码依赖不可用 / 5 校验不可重放。脚本 docstring 与报告复算节写死。
- 备选：只比对源文件 sha256（活动日志一追加就永远失败，弃）；把原始日志复制进仓（隐私与体积不可接受，弃）。

### D6 与 D-46 的共用边界：一个读取器，两套指标

- 新模块 `skills/_shared/dsh_session_log.py` 只做**读取面**：目录发现（复用 `dsh_source.project_session_dirs` / `session_dirs`，不重复实现）、首帧元数据、流式逐行、源身份（`size/mtime/sha256`）、`row_identity(row)`（D3 的四个身份键）、`session_chain`（父链 / 根会话）。它**不含** usage 解析、注入字节口径、指标名、去重归属策略与任何输出格式。
- 本变更（D-44）持有：`context_cost_ledger.py` 中的 usage 三列、miss / 上下文 / 注入字节口径、去重归属（最早 `createdAt`）、ledger JSON + verify。
- D-46（`derive-loop-ops-metrics`）复用 `dsh_session_log` 的读取器 / 身份键 / 父链，自己实现 skill 命中、载体、change、台账吞吐指标；[禁止] 新增第二个 zstd 解码器或另立一套去重口径。若 D-46 需要读取器未暴露的字段，只允许**加性扩展**（新增函数或返回字段），不得改变既有函数语义。
- 守卫：`grep -rn --include="*.py" --exclude-dir=tests "import zstandard" skills/_shared` 只允许命中 `dsh_source.py` 与 `dsh_session_log.py`；新增测试固定 `row_identity` 的键名与字段路径，作为 D-46 的契约样例。该边界同时写进 V0 报告的「分工」小节，作为两 change 的交接面。
- 现状偏差（2026-12-05 并行草稿）：D-46 的 design 目前只写复用 `dsh_source` / `dsh_sessions` 并自建会话面，尚未引用本读取器；两 change 合并前须对齐到本节，否则就是第二套 zstd 解码。该项列为本批的协调事项，不在本 change 内改 D-46 的工件。

### D7 路径集调整：新增脚本，不改 `iteration_metrics.py`

- 派发时登记的触碰路径集只有 `skills/_shared/iteration_metrics.py` + `.dsh` 镜像。本设计**主动调整**为：新增 `dsh_session_log.py`、`context_cost_ledger.py` 及 `tests/`，`iteration_metrics.py` 零改动。
- 理由：`iteration_metrics.py` 回答的是「迭代效率」（commit / 耐久源 / 归档数），成本账回答的是「会话 token 结构」；合并会让两个单一职责的分析脚本都变差，还会把 D-46 的复用面绑在一个语义不相关的模块上。调整只增不改，`iteration_metrics.py` 的既有复现口径不受影响。
- 代价：`_shared` 多两个只读脚本与两组测试；可接受，二者都不进 skill 行为路径。

### D8 V0 基线：新快照为准，旧快照只作对照

- V0 = 实现时点的一次 `--strict` 全量快照（本仓会话目录，默认含 master / 现存 worktree / 孤儿目录），落 ledger + `report.md`。
- 报告结构按分析报告规范「假设 → 数据 → 判决」：① 口径与数据源；② 总量基线（调用 / 三列 / 上下文读 / miss 占比 / 上下文 / 次 / 新注入字节分桶 / 复制占比）；③ 根会话表；④ 判决（含**被证伪项**：旧 125.2M 不可复算；分叉若不去重会放大全价 token；`system/message` 未入 V0 口径）与残留疑点；⑤ 复算命令（含 `--verify` 与退出码）。
- 旧数字对照只写比例结论（cacheRead 占比高、miss 占比低量级）并标注「时点不同、口径已加去重，不可逐数对齐」；不把 61130 的绝对数写成 V0 基线。

## Risks / Trade-offs

- [日志格式漂移：v4 字段改名、`session.v5` 出现、usage 语义变化] → 未知版本逐源 `format-unknown` 跳过；三列与 `totalTokens` 不变量逐源告警；`--strict` 失败；报告列明 `parser` 版本与 `skipped[]`。D-46 共用读取器时同受此约束，格式变更只改读取器一处。
- [隐私面：日志含完整对话 / 工具输出 / 会话标题] → ledger 只落计数、字节、会话 id、`~` 相对路径与哈希；不落消息文本、工具输出正文、标题；`report.md` 不摘录内容；[禁止] 把原始日志复制进仓。账本入仓前人工过目。
- [去重误判：message id 碰撞、最早会话已删、时间并列] → 确定性并列规则 + `origin-missing` / `ambiguous` 计数入账；会话内重复与并列复核为 0；合成 fixture 覆盖父子、分叉、缺父、成环。
- [活动日志追加导致「同一次运行两次结果不同」] → cutoff 早停 + 摘要排除易变字段 + `--verify` 只按记录 cutoff 重放；源 hash 变化单列 `driftSources`，不误判为解析错误。
- [尾帧未写完 / 解码失败] → 读到 cutoff 即停，通常不触碰尾帧；仍在 cutoff 内失败时记 `tail-incomplete` 并按已解行入账，`--strict` 拒绝该源并提示换 cutoff 重跑。
- [zstandard 缺失或 stdlib 接口差异] → 显式依赖错误（退出 4），不静默返回空账；两后端用同一 fixture 对拍（3.14 环境可用时）。
- [D-46 并行时复制读取逻辑] → D6 固定接口与守卫命令；若 D-46 先行，也只允许按本设计接口消费，合并时由 review 检查无第二套 `zstandard` 导入。

## Migration Plan

1. 新增 `skills/_shared/dsh_session_log.py` 与 `skills/_shared/context_cost_ledger.py`，先落测试（`skills/_shared/tests/`）再实现；不改既有脚本与 skill 行为路径。
2. `python skills/_shared/local_copy_sync.py` 生成 `.dsh/skills/_shared/` 镜像；`check_skill_copy_sync.py` 报 0 不一致。
3. 以 `--strict` 跑一次 V0 快照：`ledger.json` + `report.md` 落 `dev-notes/analysis/20261205-context-cost-ledger/`；立即跑 `--verify` 留痕。
4. 全量回归：新增两组 pytest + `pytest skills/_shared/tests -q` + `check_norms.py` / `check_skill_contracts.py` / `check_skill_copy_sync.py` 全绿；`git diff --stat` 确认 `iteration_metrics.py` 未被改。
5. D-46 交接：以 D6 的接口与守卫为边界；本变更不合入任何 D-46 指标。若 D-46 需要扩展读取器，另开任务，不在本变更内加。
6. 回滚：删除两个新脚本、两组测试、镜像副本与 `dev-notes/analysis/20261205-context-cost-ledger/`；无 schema、无部署、无 skill 引用，回滚不影响任何运行时行为（分析报告中的旧数字与引用仍在历史）。
