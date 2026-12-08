# Design

## Context

三引擎现行输出形态（2026-12-05 在本工作树核实）：

| 引擎 | 现行输出路径 | 实测体量 | 既有约束 |
|---|---|---|---|
| `worktree_inventory.py` | `main()` 无 `--output-dir` 时 `print(json.dumps(inv,...))`（`:1980-1983`）；`--output-dir` 时索引摘要（`:1893-1921`） | 全量约 18.1KB/次 | `--json` 全量输出由 `test_worktree_inventory.py:839-845` 逐字节锁定；`--output-dir` + `--json` 只回摘要（`:847-857`） |
| `ledger.py query` | 恒输出 `{"rows": rows, "count": len(rows)}`（`skills/_shared/scripts/ledger/ledger.py:1957-1967`） | 本仓当前开放集约 21.8KB/次 | 无全量 / 摘要开关；`rows` 字段 = `ledger/id/status/domain/priority/total/disposition` |
| `volume_report.py` | 恒输出四计数 `{"sections": {...}, "any_over": ...}`（`:103-107`） | 约 0.8KB/次 | 治理报告模板要求四计数原值逐项引用（`_shared/templates/governance-report.md:122`） |

约束与消费面：

- F-185 台账行引 `worktree_inventory.py:1343-1345` 为旧时点行号；行号已漂移，本轮按现行输出分支核实。
- **派发事件路径记误**：F-185 派发事件的 `触碰路径集` 把台账引擎记为 `skills/_shared/scripts/ledger.py`，实际文件是 `skills/_shared/scripts/ledger/ledger.py`；本 change 以实际路径为准（proposal / design / tasks 均已用实际路径），台账事件流只增不补，实施与合并以 diff 为准。
- `aind-worktree-audit` L0 以 `--json` 取全量四类对象；`worktree_gate.py` / `worktree_classify.py` 消费全量 JSON 文件或 stdin；`aind-env-tidy` / `aind-env-inspect` 自跑盘点。故 `--json` 的现行全量语义不能直接翻转。
- 归档 change `2026-11-21-scope-and-shard-inventory-output` 的 D5 锁定「无 `--output-dir` 维持全量 stdout」；本 change 以显式摘要层取代该默认，但保留 `--json` 全量兼容。
- 下游 D-46（`derive-loop-ops-metrics`）需要逐对象时点与数据面状态，取 `--json` 全量（不消费摘要层）；D-44（`derive-context-cost-ledger`）需要区分旧全量 / 新摘要，并保留体积原值。
- 初始触碰路径集 = 三引擎及 `.dsh` 镜像共 6 个文件；不编辑测试、SKILL.md、契约正文。

## Goals / Non-Goals

**Goals:**

- 三引擎默认输出有界摘要，整包明细不再默认进入上下文。
- 全量与落盘通道显式：`--full` / `--out`（盘点另有既有 `--output-dir`）。
- 摘要键面足以支撑人工阅读与 D-46 / D-44 计数派生，且 `null` / 未观测语义不丢。
- `--json` 旧调用方逐字节兼容；未显式要求全量的调用方按 BREAKING 迁移到 `--full`。

**Non-Goals:**

- 不做 token 计量、归因或预算（D-44 / D-45）。
- 不改 `ledger.py stats` 为时间序列（D-46 后续扩展）。
- 不改消费方 SKILL.md、测试文件；`norms/core/inventory-contract.md` 的输出形态条款按 2026-12-06 裁决同轮更新（见 D7），`norms/core/ledger-contract.md` 不记 `query` 输出，不动。
- 不改数据源取数面、回退链、`filter` 投影与分片文件布局。

## Decisions

### D1 输出层级：默认摘要，`--full` 显式全量，`--json` 保留为全量兼容别名

- **默认（无输出开关）**：stdout 输出摘要 JSON（`indent=2`，有界）。
- **`--full`**：输出全量 JSON（`indent=2`）；`worktree_inventory.py` 的旧 `--json` 与 `--full` 等价，`--json` 不改变层级、只保留历史语义。
- **`--out <file>`**：全量 JSON 原子写入文件，stdout 回摘要 + `detail_path`；`--out` 优先于 `--full` / `--json` 的 stdout 层级。
- **`--output-dir <dir>`（仅盘点）**：既有分片形态不变；与 `--json` 并用仍只回索引摘要（兼容锁）。
- **`--top <n>`**：有界 top-N 行数，默认 10，`0` = 不输出 top 段，负数 rc=2；仅盘点与台账适用，体积报告无 top 段。
- **互斥与优先级**：`--out` 与 `--output-dir` 互斥（rc=2）；`--out` / `--output-dir` 模式下 stdout 恒为摘要，`--full` / `--json` 不改变该模式下的 stdout（文件 / 分片仍写全量，保持 `--output-dir` + `--json` 既有行为）。

否决备选：直接把 `--json` 改为摘要——破 `test_worktree_inventory.py` 的逐字节锁，且 `aind-worktree-audit` / `worktree_gate.py` / `worktree_classify.py` 会静默拿到摘要；否决「默认摘要 + 仅 `--full` 无 `--out`」——D-46 / D-44 需要可落盘的全量复算锚，落盘路径必须显式。

### D2 摘要键面：计数 / 路径 / 状态 / 下游依赖

统一信封（三引擎同构）：

```json
{"schema": "engine-summary/v1", "engine": "<engine>", "as_of": "<ISO8601>",
 "root": "<路径>", "detail_path": "<路径|null>"}
```

- `as_of` = 摘要生成时刻（秒级；盘点明细时点仍以各行 `last_activity` 为准）；`root` = `master_dir`（盘点）/ `--root`（台账）/ 位置参数（体积）。
- 计数与路径：
  - 盘点：`projectID` / `project_id_source` / `master_dir`；`counts.changes`（总数 + `by_status`）、`counts.changes_registry`（总数 + `by_activity_source`）、`counts.sessions`（总数 + `by_category.master/attached/orphan`）、`counts.git_worktrees`（总数 + `master` / `attached` / `detached`）、`counts.feature_branches`（总数 + `merged` / `unmerged` / `undecidable` / `orphan`）、`counts.archived_sessions`、`counts.worktrees_api`、`counts.orphan_records`、`counts.unregistered_worktrees`、`counts.stashes`（总数 + `by_source.local/target`）、`counts.target_branches`（`source` + `summary|null`）、`counts.target_worktrees`（`source` + `summary|null`）。
  - 台账：`count`、`by_ledger`、`by_status`（状态前缀分组，如 `已派发`）、`by_priority`（`P0` / `P1` / `P2` / 未知）、`filters`（回显 `ledger` / `status` / `domain` / `priority` / `min_total` / `ids`）。
  - 体积：`sections` 四段原样（`path` / `bytes` / `files` / `budget_bytes` / `over` / `growth_30d_lines`）+ `any_over`，不四舍五入。
- 状态：
  - 盘点：`data_plane`、`source_reasons`、`project_id_source`、`changes_source` / `session_source` / `worktree_source` / `idle_source` / `target_branches_source` / `target_worktrees_source` / `stashes_source` / `archived_sessions_source`、`filter`（有过滤时）原样透传。
  - 体积：`sections[].over` / `any_over` 原值。
- 下游依赖：
  - D-46 最低键 = `as_of` + `counts.git_worktrees.total` / `counts.feature_branches.total` / `counts.sessions.by_category` / `counts.changes.total` / `counts.target_branches` / `counts.target_worktrees` + `data_plane`；日增 / 在途时长等逐对象时点 [禁止] 由摘要反推，必须走 `--full --out` 或 `--output-dir`。
  - D-44 最低键 = `schema` + `engine` + `as_of`（区分旧全量 / 新摘要基线）；`volume_report` 的 `bytes` / `files` 必须是原值，供复算。
- 有界明细：盘点 `top` = 按 `stale_days` 降序的至多 N 条 `{type: git_worktree|change, key, stale_days, last_activity, branch?}`；台账 `top` = 按 `total` 降序的至多 N 条开放行（含 `disposition`）。`top` 为可选键，`--top 0` 省略。
- **null 纪律**：未观测面计数保持 `null`，不得折成 `0`（F-28 / 契约「未观测 ≠ 空集」）；`0` 只表示已观测的空集。

### D3 三引擎统一语义、各自适配

- **统一**：信封、默认摘要、`--full`、`--out`、`as_of` / `root` / `detail_path`、顶部 `schema` 版本；摘要均由同一内存对象派生（盘点 `inv`、台账 `rows`、体积 `result`），不二次取数。
- **盘点适配**：保留 `--json` 全量别名、`--output-dir` 分片、`--top`；`--out` 写单文件全量。
- **台账适配**：`query` 无历史 `--json`，新增 `--full` 不影响其它子命令；`stats` 输出形态本 change 不动。
- **体积适配**：其输出本质就是四计数摘要，无更深明细可裁；因此**不新增 `--full`**，默认输出即摘要 + 信封，`--out` 仅提供落盘副本。否决「为同构给体积加无意义 `--full`」——会造成「开关存在但输出不变」的空头接口。
- 否决备选：三套各自摘要 schema——D-46 / D-44 要写三组解析；否决「默认人类文本、`--json` 才摘要」——本仓机器消费为主，文本摘要不可复算。

### D4 与 D-46 / D-44 消费面的兼容

- **D-46**：`counts` / `as_of` / `data_plane` 可直接用于「在途存量 / 每日新开」的分母与观测时点；但日增、在途时长需要逐对象时点，[必须] 用 `--full --out` 或 `--output-dir` 取全量后派生，[禁止] 用两次摘要计数差反推（差值无法区分新建 / 回收 / 归档）。D-46 若进程内 import `build_inventory` 则不受本接口影响；若经 CLI 取载体面，同轮改用 `--full --out` 或 `--output-dir`。
- **D-46 台账面**：`ledger.py stats` 的时间序列扩展归 D-46；本 change 的 `query` 摘要只给计数与 top-N，不承诺日序列。D-46 扩 `stats` 时 [推荐] 复用同一 `schema` 信封，但不得把时间序列塞进 `query` 摘要。
- **D-44**：以 `schema` / `engine` / `as_of` 分层统计旧全量 vs 新摘要的引擎输出字节；`volume_report` 的 `bytes` / `files` 原值保证趋势可复算；摘要 [禁止] 改写命令行文本 / 引擎名，否则 callId join 的归因会断。
- **消费方分工**：`aind-worktree-audit` 的 `--json` 仍拿全量，无需改；`worktree_gate.py` / `worktree_classify.py` 的文件入参仍是全量；`aind-env-tidy` / `aind-env-inspect` 若以无 flag 自跑，需改用 `--full`（本 change 只保证接口存在，不改其 SKILL.md）。

### D5 兼容锁、落盘失败语义与镜像同步

- **兼容锁**：`--json` 且无 `--out` / `--output-dir` 时，全量 stdout 与改前逐字节一致（`test_worktree_inventory.py:839-845` 必须保持绿）。不改 `build_inventory` 返回键，`as_of` / `schema` / `engine` 只进摘要信封，避免污染全量输出。
- **落盘**：`--out` 先写同目录临时文件再 `os.replace`；写失败 rc=2、stderr 记因、旧文件不动、stdout 不出半截摘要。父目录不存在时创建。
- **镜像**：`skills/` 源与 `.dsh/skills/` 镜像保持逐字节同内容（`git hash-object` 相等）；镜像不单独演化。

### D7 输出形态契约同步（2026-12-06 人裁决）

- `norms/core/inventory-contract.md` 的「输出 JSON 结构」与「分片输出形态」两处补默认摘要信封、`--json` 全量兼容、`--full`、`--out` 与 `detail_path` 语义；版本按文件尾规则升。
- `skills/_shared/references/inventory-contract.md` 是生成快照，由 `sync_core_snapshot.py` 再生；`.dsh/skills/_shared/references/inventory-contract.md` 由 `local_copy_sync.py` 同步；[禁止] 手改快照 / 镜像。
- `norms/core/ledger-contract.md` 不描述 `query` 输出形态，本轮不动；实现期若发现相关条文，按同一裁决补并记因。
- 备选：只留 change design 不改契约——契约明写「无 `--output-dir` 时维持现行全量 stdout」，与实现相反，否决。

## Risks / Trade-offs

- [摘要与全量计数漂移] → 摘要与全量从同一内存对象派生；验证命令断言 `counts` 与全量数组长度 / 分桶相等。
- [`null` 被折成 0] → 未观测面在 `counts` 中保留 `null`；验证命令覆盖 `target_branches_source=unobserved:*` / `unregistered_worktrees=null`。
- [旧无 flag 调用方收到摘要不足] → 标 BREAKING + 迁移说明；需要全量的调用方改用 `--full` / `--out`；`--json` 调用方不受影响。
- [`--json` 语义歧义] → `--json` 明确为全量兼容别名并在 `--help` 写明；新代码用 `--full`。
- [top-N 截断掩盖关键对象] → `--top 0` 或 `--full` 逃生；top 行带可点名键（目录 / 编号）。
- [D-46 / D-44 误把摘要当明细] → 设计契约写明最低键与「必须走全量」的派生面；`detail_path` 提供可读全量。
- [`--out` 写到一半] → 原子替换 + 失败 rc=2。
- [镜像漂移] → 逐文件哈希对拍；镜像与源同轮提交。

## Migration Plan

1. **先行兼容**：实现摘要层与 `--full` / `--out`；`--json` 全量路径不动，先保证 `aind-worktree-audit` / `worktree_gate.py` / `worktree_classify.py` 零改动可用。
2. **默认切换**：无 flag 的旧调用方收到摘要；在 `--help` 与引擎 docstring 标明「全量走 `--full`」，同轮通知消费方。无 flag 自跑的 `aind-env-tidy` / `aind-env-inspect` 在下一轮改用 `--full`（本 change 不改其文件）。
3. **下游接入**：D-46 / D-44 在本 change 之后立项；按 D2 最低键消费摘要，明细走 `--full --out` / `--output-dir`。
4. **回滚**：回退单提交即可；`--json` 全量路径未被改写，回滚风险低；`--out` 产生的外部文件由调用方清理。

## Open Questions

- **已裁决（2026-12-06）：`inventory-contract.md` 同轮同步**——更新 `norms/core/inventory-contract.md` 输出形态条款 + 生成快照 + `.dsh` 镜像；`ledger-contract.md` 不描述 `query` 输出，不动（见 D7）。
- `--json` 兼容别名是否在后续代际移除：本 change 保留，不设移除时点（避免在无消费方迁移证据前做破坏性决定）。
