# 上下文成本账 V0 基线（20261205 · 台账 D-44）

- **定位**：把 DSH 会话日志派生为可复算的上下文成本账（change `derive-context-cost-ledger`），落 V0 基线、指标口径与复算命令。只读派生，不改产品行为。
- **快照身份**：`schema=context-cost-ledger/v0`，cutoff `2026-12-07T21:15:00.000+08:00`（`untilMs=1796649300000`），digest `64ad33ad1fa76fdde6614647685a8264d199f1cf484a5ffe3de573e9e9695214`。
- **分析假设**：上下文账单可拆成「三列 token + 调用数 + 新注入字节」；按事件身份跨会话去重后，剩余总量才是当前项目的真实成本口径。
- **一句话判决**：V0 口径下 4,581 次唯一调用产生 1,041,232,190 上下文读，98.4524% 是缓存读、全价 miss 仅 1.5476%；新注入 26,621,198 字节。旧 `b04e8bb3` 的 125.2M 快照源已不在宿主，**不可复算**，只能作比例对照。

## 1. 口径与数据源

### 1.1 数据源与 scope

| 项 | 值 |
|---|---|
| 项目根 | `D:/code/andops` |
| 会话目录 | `~/sessions/--D-code-andops--`（`scope.discovery=explicit-sessions-dir`） |
| 源数量 | 80 个 `session.v4.jsonl.zstd`，全部 `status=ok`，`skipped=0` |
| 行数 / 压缩字节 | `rowsIncluded=52541` / `sizeBytes=50759588` |
| 解析器 | `context_cost_ledger.py v1.0`，Python `3.12.10`，解码后端 `zstandard 0.25.0` |
| 生成时刻 | `2026-12-07T21:21:16.244+08:00` |

scope 说明：V0 用 `--sessions-dir` 显式锁定本项目主会话目录，与 design 复核时点「77 个同口径文件」同一口径（现为 80 个源，新增会话已计入）。默认 `project_session_dirs` 还会纳入前缀归属的孤儿目录（bench 沙箱、已删除 dsh 工作树的会话文件）；这些目录不属本 V0 主基线，未静默混入：ledger 的 `scope.sessionsDirs` 只记录一个主目录，复算可据此判断范围。

### 1.2 三列口径

- 三列固定 `output` / `input` / `cacheRead`，直接取 `assistant/message.data.usage` 同名字段。`input` = 全价 miss，`cacheRead` = 缓存读，`output` = 输出。
- `totalTokens` 只作不变量校验（观测值 = 三列之和 + `cacheWriteTokens`），**禁止当计费 token**；本快照 `cacheWriteTokens=0`。
- 上下文读 = `input + cacheRead`；上下文 / 次 = 上下文读 / 唯一调用数；miss 占比 = `input` / 上下文读；全价当量 = `input + output`（展示项，不是金额）。分母为 0 时账本输出 `null`，不伪造 0。

### 1.3 去重与归属

- 身份键：`assistant/message` → `data.message.id`；`user/message` → `data.id`；`tool/call` → `data.callId`；`tool/result` → `data.message.toolCallId`（缺省回退 `data.message.source.callId`）。
- 同一键在多份日志出现即复制，只计一次；归给 `createdAt` 最早的会话（并列按 session id 字典序），其余会话记 `inherited`，不进总量。最早会话已不在时归给现存最早并记 `origin-missing`；同键跨会话且 `createdAt` 并列记 `ambiguous`。
- 子会话按 `parentSession` 成链：子会话 `native` 归自身，根会话另给 `rollup`（根 native + 递归后代 native）；父链缺失记 `parent-unknown`，成环记 `cycle` 并停止上溯。

### 1.4 cutoff 与字节

- 账是**带时点截断的快照**：读到第一条 `time > cutoff` 即早停；若已观测到时间回退则读完并记 `non-monotonic-time`（本快照 0 例）。
- 新注入字节 = `user/message.data` 的 UTF-8 JSON 字节（按 `source.kind` 分桶）+ `tool/result` content 文本字节；均按身份键去重。
- 字节→token：报告如作外推只用 3.25 B/token 的**估算**并显式标注；ledger 只落字节，不含 token 换算，[禁止] 把估算值写成账本基线。
- `system/message`（每会话 system prompt）**不计入 V0 口径**，只记 `aux.systemMessages` / `aux.systemMessageBytes`（v1 候选）。

## 2. 总量基线

### 2.1 调用与三列

| 项 | 数值 |
|---|---:|
| 轮（`turn/start`） | 212 |
| 唯一调用（去重后） | 4,581 |
| `input`（全价 miss） | 16,114,238 |
| `output` | 5,045,383 |
| `cacheRead` | 1,025,117,952 |
| `totalTokens`（观测合计） | 1,046,277,573 |
| 上下文读（`input + cacheRead`） | 1,041,232,190 |
| 上下文 / 次 | 227,293.645492 |
| miss 占比 | 0.015476 |
| cacheRead 占上下文读 | 0.984524（= 1,025,117,952 / 1,041,232,190） |
| 全价当量（`input + output`） | 21,159,621 |
| 工具调用（唯一 `tool/call`） | 6,760 |
| 每轮 / step 行 | 144 / 4,581 |

- 每动作（step）与唯一 assistant 调用近似 1:1（`perStep` 4,581 行），`perTurn` 144 行；`turn/start` 的复制件无身份键，按 design D4 仍计入轮数，属已知残留口径（见 §4）。
- `value` 均为 ledger 中的原始值；百分比只为可读性，可由原始值复算。

### 2.2 新注入字节分桶

| 来源 | 字节 |
|---|---:|
| `skill-catalog` | 3,867,040 |
| `agent-instructions` | 1,338,205 |
| `skill-invocation` | 507,127 |
| `runtime-context` | 339,776 |
| `user` | 296,479 |
| `time-context` | 163,867 |
| `subagent-settled` | 35,445 |
| `compact-checkpoint` | 34,999 |
| `agent-message` | 25,518 |
| `working-directory` | 12,673 |
| `retry` | 2,850 |
| `tool-jobs` | 1,141 |
| `model-selection` | 736 |
| `repeat-tool-reminder` | 433 |
| `user/message` 合计 | 6,626,289 |
| `tool/result` 文本合计 | 19,994,909 |
| **新注入合计** | **26,621,198** |

- `system/message` 未入上表：87 条 / 553,207 字节，单列 `aux`。

### 2.3 复制量与「不去重」放大

| 事件类型 | 出现数 | 唯一数 | 复制数 |
|---|---:|---:|---:|
| `assistant/message` | 6,397 | 4,581 | 1,816 |
| `user/message` | 986 | 750 | 236 |
| `tool/call` | 8,895 | 6,760 | 2,135 |
| `tool/result` | 8,894 | 6,759 | 2,135 |

- 复制量单独留痕（`totals.inherited`）：调用 1,816、`input` 3,990,669、`output` 1,730,003、`cacheRead` 397,784,448、上下文读 401,775,117、用户字节 1,495,864、工具结果字节 4,734,742、字节合计 6,230,606。
- 若按会话计而不去重：调用 6,397（×1.39642）、上下文读 1,443,007,307（×1.385865）、新注入 32,851,804 字节（×1.234047）。
- 其余异常计数：`origin-missing` 1,880、`ambiguous` 0、`parent-unknown` 62、`cycle` 0、`same-session-duplicates` 0。
- 质量告警：`usage-field-absent` 33（`cacheReadTokens` 为 0 时被序列化省略，按 0 处理且 `totalTokens` 校验通过）；`usage-shape-drift` / `identity-missing` / `non-monotonic-time` 均为 0。

## 3. 根会话表

### 3.1 顶层根会话（7 个，按 rollup 上下文读降序）

| session（短） | seeded | rollup 调用 | 上下文读 | miss 占比 | 新注入字节 | 占顶层 rollup |
|---|---|---:|---:|---:|---:|---:|
| `33592190` | 是 | 1,297 | 380,368,965 | 0.010161 | 5,971,513 | 0.601276 |
| `17378c7c` | 是 | 503 | 185,050,340 | 0.010541 | 1,383,652 | 0.292522 |
| `3430066f` | 否 | 317 | 57,370,807 | 0.020627 | 1,053,547 | 0.090690 |
| `3afb36dc` | 否 | 44 | 6,432,798 | 0.034249 | 369,061 | 0.010169 |
| `185b31aa` | 否 | 20 | 2,090,464 | 0.058735 | 322,741 | 0.003305 |
| `00b0cf41` | 否 | 15 | 1,289,840 | 0.082652 | 293,176 | 0.002039 |
| `5164af6f` | 否 | 0 | 0 | `null` | 74,433 | 0 |
| **合计** | — | **2,196** | **632,603,214** | — | — | — |

- 前三个顶层会话占顶层 rollup 上下文读的 0.984488（0.601276 + 0.292522 + 0.090690），成本高度集中。
- `5164af6f` 是仅注入、未产生 assistant 调用的会话（新注入 74,433 字节），保留以便看见「会话创建即有成本」。

### 3.2 父链缺失的子会话根（62 个）

| 范围 | 调用 | 上下文读 | 新注入字节 |
|---|---:|---:|---:|
| 62 个根合计 | 2,385 | 408,628,976 | 17,153,075 |
| `4979ad8f`（最高） | 128 | 60,530,749 | 210,987 |
| `faf6dd38` | 169 | 36,356,987 | 702,242 |
| `a24fb24a` | 166 | 32,431,515 | 530,818 |
| `927cf4c4` | 162 | 30,890,380 | 605,155 |
| `36a01313` | 71 | 30,526,477 | 182,121 |

- 62 个 subagent 会话的 `parentSession` 不在现存源集合内（父日志已删/归档不可见），按 D3 记 `parent-unknown`，各自成为链根；其 native 已计入总量，但 rollup 无法上并到缺失父会话。
- 顶层根 rollup（2,196 调用）与父链缺失根（2,385 调用）合计 4,581，与 `totals.calls` 一致；顶层 + 缺失根不重不漏。

## 4. 判决

1. **口径判决**：当前账单主体仍是缓存读与历史重读。V0 的 1,041,232,190 上下文读中 98.4524% 是 `cacheRead`，全价 miss 仅 1.5476%；全价当量 21,159,621（`input + output`），不能把上下文读当金额。价值在于可见性与防膨胀，不是「省当前 token」的承诺。
2. **成本集中**：7 个顶层根中前 3 个占顶层 rollup 上下文读的 0.984488；最大单会话 rollup 380,368,965。把账落到会话 / 轮 / step 后，优化对象可指认，而不是停在「整体很贵」。
3. **注入结构**：新注入 26,621,198 字节，其中工具结果 19,994,909（0.751090）、用户注入 6,626,289（0.248910）；用户注入里 `skill-catalog` 3,867,040（0.583591）与 `agent-instructions` 1,338,205（0.201954）合计占 0.785545。这回答了「瘦内容」该先看哪一类，但不构成「砍掉就能省 miss」的结论。
4. **复制纪律有效**：1,816 条 assistant 复制若不去重会把调用数与上下文读各放大 1.39642 / 1.385865；身份去重同时保留分叉后新产生的 native 调用，避免「按会话剔除分叉」误删真实成本。

### 4.1 被证伪项

- **旧 `b04e8bb3` 快照不可复算**。该会话已不在宿主（复核：会话根下 0 个 `*b04e8bb3*` 文件），旧报告 §2–§6 的 125.2M / 3.2M / 0.42M 是时点留档，不能再用同一命令复现，也**不得当作本 V0 基线**。本 V0 以 `2026-12-07T21:15:00+08:00` 的 80 源快照为准。
- **「分叉不去重」会放大全价口径**。assistant 复制 1,816 条、上下文读复制 401,775,117；若按出现数直接相加，调用数与上下文读分别虚增 0.396420 / 0.385865，新注入虚增 0.234047。故「一份日志一份账」的朴素读法被证伪。
- **`system/message` 未入 V0 口径**。87 条 / 553,207 字节只落 `aux`，不进新注入；若未来要算「系统提示成本」，须作为 v1 显式口径加入，不能默认混入本账。

### 4.2 残留疑点与已知边界

- `origin-missing=1880`：这些事件的事件时间早于现存最早会话的 `createdAt`，说明原会话日志已不在；归属仍按「现存最早」确定性落账，但**原始归属不可考**。
- `parent-unknown=62`：父链缺失使 62 个 subagent 各自成根，无法把其成本上并到已删父会话；这是样本边界，不是解析失败。
- `turn/start` 无身份键，复制历史中的轮次会重复计数；`turns=212` 与 native 调用按 `data.turn` 的 `perTurn=144` 行不完全同源，属 design D4 的已知口径差。
- 33 条 usage 省略 `cacheReadTokens`（值为 0），按 0 处理；`totalTokens` 不变量全部通过，无 `usage-shape-drift`。
- 活动会话仍在追加：`--verify` 报 `driftSources` 属 append-only 增长，不影响 digest 与结论；快照是时点，不是实时余额。

### 4.3 与旧报告的比例对照

- 旧报告 `dev-notes/analysis/20261130-token-cost-anatomy/README.md`：单会话 `b04e8bb3` 分析时点快照为 cacheRead 占比 97.5%、miss 占比 2.6%。本 V0：cacheRead 占上下文读 98.4524%、miss 占比 1.5476%。两者都在「缓存读约 98%、miss 约 2%」量级，**时点不同、口径已加去重，不可逐数对齐**。
- 只比比例结论：缓存读仍是绝对主体、miss 仍是少数；不能把旧的 125.2M 绝对数搬进本 V0 的 §2。

### 4.4 与 D-46 分工

- 读取器与身份键共用：D-46（`derive-loop-ops-metrics`）复用 `dsh_session_log.py` 的 `iter_rows` / `read_source`、`row_identity`（四个身份键与字段路径）与 `session_chain`（父链 / 根会话 / `parent-unknown` / `cycle`），不另写解码逻辑。
- 指标边界：本 change 持有 usage 三列、miss / 上下文 / 注入字节口径、去重归属与 ledger JSON + verify；D-46 的 skill 命中 / 载体 / change / 台账吞吐指标**不在本 change 实现**。
- 扩展纪律：`dsh_session_log.py` 只允许**加性扩展**（新增函数或返回字段），不得改变既有函数语义；**禁止第二套 zstd 解码**（[禁止] 新增第二个解码器），守卫命令：
  `grep -rn --include="*.py" --exclude-dir=tests "import zstandard" skills/_shared`
  只允许命中 `dsh_source.py` 与 `dsh_session_log.py`。

## 5. 复算命令与退出码

### 5.1 重放同一快照（PowerShell）

```powershell
python skills/_shared/context_cost_ledger.py `
  --repo D:/code/andops `
  --sessions-dir "$HOME/.dsh/sessions/--D-code-andops--" `
  --until 2026-12-07T21:15:00+08:00 `
  --strict --force `
  --out dev-notes/analysis/20261205-context-cost-ledger/ledger.json
```

- 同 `--until` 连跑两次 digest 必须相等；本次 V0 digest 为 `64ad33ad1fa76fdde6614647685a8264d199f1cf484a5ffe3de573e9e9695214`。
- 换 `--until`（提前一分钟）应得到严格更少的 `rowsIncluded` 与不同 digest；这是早停语义，不是结果不稳定。

### 5.2 校验

```powershell
python skills/_shared/context_cost_ledger.py --verify dev-notes/analysis/20261205-context-cost-ledger/ledger.json
```

- 终检结果：`verify=verified`，`recordedDigest == recomputedDigest`；`driftSources` 仅为活动会话 append-only 增长。无 `mismatch` / `unavailable`。
- `--verify` 只读 ledger 的 scope / cutoff / sources 身份重放，不采用本次 CLI 参数；改 totals 的真值会先被 ledger 自身摘要抓住（mismatch），源被删则 `unavailable`。

### 5.3 退出码（写死）

| 码 | 含义 |
|---:|---|
| 0 | 成功 / 校验一致 |
| 1 | 校验不一致（ledger 自身摘要不符，或同 cutoff 重放摘要不符） |
| 2 | 参数用法（含 `--out` 已存在且未加 `--force`） |
| 3 | 严格模式有跳过源或无源 |
| 4 | zstd 解码依赖不可用 |
| 5 | 校验不可重放（ledger 缺失 / 损坏 / scope 内源缺失） |

**最后更新**：2026-12-07
**版本**：0.1
