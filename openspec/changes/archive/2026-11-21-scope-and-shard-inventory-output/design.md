# Design

## Context

引擎现状（三处触达点，均已核实行号）：

| 触达点 | 位置 | 现行为 |
|--------|------|--------|
| 盘点参数面 | `skills/_shared/worktree_inventory.py:1317-1323` | main() 仅 `--project` / `--master-dir` / `--opencode` / `--json` 四参，无任何范围过滤 |
| 盘点输出 | `:1341-1345` | `build_inventory` 全量结果经 `print(json.dumps(inv, ensure_ascii=False[, indent=2]))` 整包进 stdout，无落盘、无分片 |
| 处置判定入参 | `skills/_shared/worktree_classify.py:481-500` | 仅 `--inventory <file>` / `--stdin` / `--idle-days`，按全量盘点 JSON 判定 |

消费侧被绑死在全量：`and-env-tidy/SKILL.md:58`、`and-env-inspect/SKILL.md:53` 盘点义务委托 `and-worktree-audit`（复用优先、缺失自跑 `worktree_inventory.py` 全量）；`and-worktree-audit/SKILL.md:57` L0 采集命令同样无参全量。

可复用先例：`skills/_shared/scripts/ledger/ledger.py:315` 的 `--item`（`action="append"` 可重复点名）是本仓唯一点名先例；盘点契约（`skills/_shared/references/inventory-contract.md` §输出 JSON 结构）顶层对象清单键共 13 个，对象锚点与载体活跃字段（`last_activity` 三挂点 / `committerdate_unix` / `mtime_unix` / `time_idle`）已在该契约登记；「未观测 / 失败 ≠ 空集」的记因纪律（F-28 / F-69 先例，契约 §回退链）约束本设计的投影口径。

上游缺层标注：本 change 无独立技术方案文档，上游 = 台账行（`dev-notes/backlog.md` D-24）+ 盘点契约现行实现。

## Goals / Non-Goals

**Goals:**

- 引擎增 `--only` / `--item` / `--since` 三个范围过滤参数，收集后投影，遗漏口径（filter 记因面）可复核；
- 输出增「索引落盘 + 摘要 stdout + 按对象读」分片形态，处置单对象读不再整包读全量；
- 向后兼容：既有参数、无参数调用形态逐字节保持，扫描型消费者不破；
- 消费侧口径分工落文：扫描型保持全量发现，处置型可选收窄并记遗漏口径。

**Non-Goals:**

- 不改数据源取数面与回退链（opencode db → API → CLI、DSH 源链、SELECT 闸等契约纪律原样）；
- 不改 norms 正文、不建 specs（`skip_specs: true` 已声明）；
- 不做 token 计量（归 D-25 `budget-and-slim-skill-context`，分工 = 本项管枚举面、彼项管加载面）；
- 不改 and-worktree-audit 报告结构 / 双层看板（其扫描义务保持全量）；
- 不强制处置型 skill 一律收窄（强制条款归同批 `make-skill-inputs-executable` 的必填 / 默认裁决，本 change 只交付能力面与可选口径）；
- 不给 `worktree_classify.py` 加过滤参数（它消费过滤后子集即可，过滤语义单点在盘点引擎）。

## Decisions

**D1 过滤挂点 = 收集后、输出前投影；数据源取数面不动。**
`build_inventory` 全量收集与现行回退链 / 记因面（`*_source` / `source_reasons` / `db_probe` / `data_plane`）保持不变；过滤在收集结果上做投影。被排除对象的「失败 / 未观测」侧信息不丢：`data_plane` 各源 `unobserved:<reason>` 原值保留，计数进 filter 记因面。
备选否决：查询层下推（SQL / API 层截断）——打穿回退链与逐级记因，违反「[禁止] 半 db 半 API 拼接」「未观测 [禁止] 记空集」既有契约；且会话清单需 Q2 全量才能算 `category` 关联，下推反而拿不到正确投影。

**D2 参数形态与互斥约束。**
- `--only <type,...>`：逗号分隔对象类型清单，成员限 D3 闭集；可与其他参数并用；
- `--item <type>:<id>`：可重复（`action="append"`，对照 `ledger.py:315` 先例），以最左 `:` 切分 type 与 id；id 内含 `:` 时归属 id 侧；
- `--since <天数>`：正整数，保留近 N 天有活跃的对象；
- 互斥：同一 type 下 `--only` 与 `--item` 并用即参数错误，rc=2 报错退出（argparse 约定 exit 2）；`--item` 与 `--since` 可并用（点名后仍按活跃门再收）。
备选否决：裸 id 自动识别 type——跨 13 类对象无全局唯一 id 空间（目录 / 分支名 / sha / 会话 id 可能形似），显式 `type:id` 消除歧义，且与 `ledger.py` 裸编号场景（单一台账编号空间）不冲突。

**D3 对象类型闭集与过滤锚点表（契约同源）。**
闭集成员 = 盘点契约 §输出 JSON 结构顶层对象清单键（13 个），每类的对象锚点与 `--since` 活跃锚：

| type | 对象锚点（--item 匹配字段） | --since 活跃锚 |
|------|------------------------------|----------------|
| `changes` | `name` | `changes_registry[].last_activity.unix`（同 name 关联） |
| `sessions` | `id` | `time_idle`（毫秒折算秒） |
| `worktrees_api` | `directory` | 不适用（无活跃字段） |
| `orphan_records` | `directory` | 不适用 |
| `unregistered_worktrees` | `directory` | 不适用 |
| `target_branches` | `name` | `last_activity.unix` |
| `git_worktrees` | `directory` | `last_activity.unix` |
| `feature_branches` | `name` | `committerdate_unix` |
| `stashes` | `ref` | 不适用 |
| `archived_sessions` | `id` | `mtime_unix` |
| `changes_registry` | `name` | `last_activity.unix` |
| `target_branch_summary` | 不适用（投影面，随 `target_branches` 走） | 不适用 |
| `db_probe` | 不适用（诊断面，过滤不触及） | 不适用 |

投影规则：对象型清单键按锚点过滤；投影面（summary）随其源类型走；诊断面（db_probe）过滤不触及；关联面（correlations）随其端点类型收缩，孤儿区重算。闭集成员增删以 `inventory-contract.md` 契约节为唯一权威，实现不得私改名单。活跃锚为 `null` / 缺失的对象（不可得存疑）[禁止] 被 `--since` 排除（保守保留），计入 excluded 计数时单列 `kept-unverifiable`。「待裁决」：闭集成员初名单与「不适用」类型划分按本表定稿，实现前复核契约节是否增删（不影响 approach）。

**D4 filter 记因面：过滤不静默。**
新增顶层可选键 `filter`：`{only:[...], item:[...], since:<N>, faces:{<type>:{kept:<n>, excluded:<n>, kept_unverifiable:<n>}}, source_reasons 原值保留}`。被过滤排除的对象面按契约惯例省略输出（[禁止] 以空集冒充全量事实，F-28 同款纪律），`--since` 排除的仅在计数体现。无过滤参数时 `filter` 键不出现——既有消费者按「无 filter = 全量」判读，向后兼容。

**D5 分片输出形态：显式 `--output-dir <dir>` 触发。**
- 传 `--output-dir` 时：`inventory.json`（全量索引 = 过滤后索引 + filter 面）/ `objects/<type>/<anchor>.json`（逐对象明细）/ `summary` 进 stdout（`--json` 时机器读索引摘要 `{output_dir, object_count, faces, filter}`，否则人类可读摘要行）；
- stdout 明细只留索引摘要，处置单对象读 `objects/<type>/<anchor>.json` 逐文件取——上下文从「整包全量」降到「摘要 + 点名对象」；
- 按对象读通道 = 独立小工具（如 `skills/_shared/read_inventory_slice.py`，命名沿 `snake_case.py` 既有惯例；接口名「待裁决」）：读指定索引目录的单对象文件入 stdout，入参校验后立即退出，[禁止] 发起任何数据源查询（纯文件读取面）；
- 无 `--output-dir` 时维持现行全量 stdout 形态（分片纯增量，opt-in）。
备选否决：默认即分片（扫描型 audit L0 命令形态被破，违反兼容锁定）；索引写 `dev-notes/analysis/`（那是报告落点，引擎原始索引混入会污染「最近一份报告」复用链的目录名排序）。

**D6 兼容面锁定与测试保障。**
- 既有四参行为、无参数调用输出逐字节不变：回归锁用例对现行输出快照断言（同环境同输入）；
- 新增键全部为可选键（沿契约「可选键向后兼容、null = 不可得」惯例）；
- `worktree_classify.py` 全量入参行为不变；对过滤后子集输入：被省略对象面按「未观测」容错记因，[禁止] 当「可信空集」（`data_plane.degraded:legacy-input` 先例同款语义）。

**D7 消费侧分工与遗漏口径记法。**
- 扫描型（and-worktree-audit）：L0 采集 [禁止] 传过滤参数，全量发现能力不变（义务句补一句红线）；
- 处置型自跑方（and-env-tidy / and-env-inspect）：自跑盘点可带过滤收窄，[必须] 在报告记 `inventory_scope`（值 = 索引摘要的 `filter` 面摘要，复用现行 `inventory_source=` 记法惯例并列），收窄盘点的候选 / 处置结论 [禁止] 冒充全量口径；
- 处置型消费方（and-feature-discard）：候选报告带 `inventory_scope` 时 [必须] 沿用其遗漏口径，[禁止] 把收窄候选冒充全量结论；
- `and-env-tidy/SKILL.md:58` 现行「复用优先、缺失自跑」链不破：复用历史报告仍全量口径；只有自跑带过滤时才走 `inventory_scope` 记法。

## Risks / Trade-offs

- [收窄盘点被误当全量消费] → `filter` 键 fail-closed 判读：含 filter = 收窄口径，消费方 [必须] 转 `inventory_scope`；处置红线（逐对象授权）独立存在，收窄不降低删除门槛。
- [索引文件落盘堆积磁盘] → 索引目录在会话可清理面；[推荐] 处置轮收尾清理本轮索引；是否升 [必须] 义务归 tidy / discard 治理标准裁决（Open Questions）。
- [`--item` 拼错 type 或 id → 未命中] → fail-closed：未命中 rc=2 非零退出 + 记因指名（[禁止] 静默空索引）；测试覆盖未命中路径。
- [闭集随盘点契约扩键漂移] → 契约节为唯一权威（D3），扩键 [必须] 同轮改契约并补映射表行；实现侧未知 type 一律参数错误。
- [13 类对象 id 含 `:` 的形态风险] → 现核各锚点（分支名 / 目录路径 / sha / uuid / stash ref）无 `:` 歧义形态；实现按最左 `:` 切分，出现冲突形态记「待裁决」上送，不静默截断。

## Migration Plan

纯引擎脚本行为扩展（可选键 + opt-in 分片），无数据迁移、无派生规则变更；存量消费者（audit L0、tidy / inspect 自跑、classify 全量入参）无参数调用形态不变，无需同步迁移。回滚 = revert 单提交。

## Open Questions（实施后裁决记录，2026-11-21）

- **闭集成员初名单**：定稿 = 契约「范围过滤与分片输出」§对象类型闭集表的 13 类（与 design D3 表逐行一致，行数 13 已机械核对）。`stashes` / `worktrees_api` / `orphan_records` / `unregistered_worktrees` 有对象锚点（可点名）、无活跃锚（`--since` 保守保留并计 `kept_unverifiable`）；`target_branch_summary` / `db_probe` 无锚点（不可点名，前者随源、后者过滤不触及）。
- **索引清理是否升 `[必须]` 收尾义务**：本轮**不升**，契约保持 `[推荐]`；是否升为 tidy / discard 治理标准的收尾义务，留待治理标准侧裁决（不属本 change）。
- **处置型「点名已知 [必须] 收窄」强制立法**：仍归同批 `make-skill-inputs-executable` 的必填 / 缺席行为闭集；本 change 只交付能力面与可选口径（契约 §消费侧分工）。
- **实现期新增裁决**：① `correlations` 收缩口径 = 「行内端点在范围内的须命中；端点面被省略则忽略该端点；整行端点皆在范围外则丢行」（避免视角外悬挂引用，同时不丢弃仍在视角内的关联）；② 广播口径 `--since` 对无活跃锚类型保守保留（不报错），与契约 D3 一致；③ `db_probe` 恒定保留，其余 `*_source` 键随对象面一并省略。
