# 运营环观测面 V0 基线（2026-12-05 窗口）

- 定位：change `derive-loop-ops-metrics`（台账 D-46）的只读派生基线；观测对象是 AINDops 在本仓的闭环运行事实（skill 命中 / 迭代载体 / change / 台账吞吐），不建运营环、不改产品行为。
- 机器可读快照：[`baseline-20261205.json`](baseline-20261205.json)（本 README 全部数字由该 JSON 派生）。
- 口径版本：`caliber_version = v0.1`；`schema = loop-ops-metrics/v1`。
- 计划锚 2026-12-05；实际首跑 2026-12-07（`meta.as_of = 2026-12-05T22:51:06+08:00` 是数据最大事件时间，不是运行时刻），目录名沿用任务固定的 `20261205-loop-ops-metrics-v0`（偏差见 §八）。
- 数据来源边界：全部只读；不写仓库、不调用宿主 CLI、不写会话正文或 token 字段。skill 面解码只经 `skills/_shared/dsh_session_log.py`（D-44），本目录不含任何正文。

## 一、口径（caliber）

### 1.1 窗口、时区与 as_of

- 固定窗口：`--since 2026-08-01 --until 2026-12-05`（含端点），按事件时间截断：会话帧 `time`（毫秒纪元）、台账事件 `ts`、change 目录的 `created` / 归档目录名日期。
- 时区：Asia/Shanghai 日桶。本机 Python 无 `tzdata`，实现退化为固定 `UTC+08:00`（上海无夏令时，日界等价）；JSON `meta.timezone` 记实际口径。
- `meta.as_of = 2026-12-05T22:51:06+08:00`：全部源中最大事件时间（当前为会话帧时间），不是运行时刻，重跑可复现。
- 台账日序列起点不由 `--since` 决定：迁移批次（2026-11-20）之后第一天为 `2026-11-21`，窗口更早也从此起。

### 1.2 四段口径

| 段 | 计数单元 | 锚 / 去重 | 降级记法 |
|---|---|---|---|
| `skill_hits` | DSH 会话目录（`session-*` 顶层会话；裸 id 子代理只报数量） | 事件 `type=user/message` 且 `data.source.kind=skill-invocation`；同一会话内按 `row_identity` 去重；按该会话**最后一条** `session/end-seed` 的帧下标去重，只计其后的命中；无边界且无有效 user/message 按空会话排除；日归属按帧 `time` 转上海日期 | 缺读取器记 `reader-unavailable`、缺 zstd 记 `zstd-unavailable`、缺会话根记 `no-session-root`，`raw` / `counted` 置 `null` 而非 0 |
| `carriers` | 非 master 的 git worktree ∪ `feature/*` 中 `merged_to_master=false` 的分支，按分支名去重 | 新开日：同一 `change` 最早 `dispatch` 事件 `ts`，无则回退 `.openspec.yaml` 的 `created`（`anchor=change-created`），两者都无记 `unobserved`；在途时长 = 快照日 − 锚日 | 盘点不可用退化为 `.agents/worktrees/*` 目录存在性并记 `inventory-degraded`；无目录时 `in_flight.total=null` |
| `changes` | `openspec/changes/` 活动目录 ∪ `archive/` 全量 | 新开日 = `.openspec.yaml` 的 `created`；归档日 = 归档目录名 `YYYY-MM-DD` 前缀；周期 = `created→archived` 日历天差（同日 0，不伪装小时粒度） | 缺 yaml / 缺 `created` / 归档名不可解析逐条记因；无 changes 目录记 `no-openspec-changes` |
| `ledger` | `dev-notes/ledger/events/*.jsonl` append-only 事件流 | 活动日按事件 `ts`；close 关闭日取 payload `关闭日` 优先、`日期` 回退、缺失记 `close-date-fallback`；迁移批次（`actor=ledger-migrate`）单列且**不入日序列**；开放存量按日净变反推（register − close − reject，retype 按源册 −1 / 目标册 +1），负值 clamp 记 `negative-stock-guard` | 无事件流 `status=unavailable`、`daily=null`；坏事件行记 `bad-event-line` 不中断 |

- lead time 只配对「register 非迁移批次 + close 有效关闭日」，报 `pairs_usable / closes_total`、中位数 / p90 / 最大值；p90 取**最近秩**（升序第 `ceil(0.9n)` 个），不插值。
- `grade_events` 与 `register_with_score` 并列报，不把登记内联评分伪造成 grade 日序列。

## 二、四类数字

<!-- baseline-numbers:begin -->
```json
{
  "skill_hits": {
    "raw": 205,
    "raw_top_level": 132,
    "counted": 24,
    "sessions_total": 103,
    "coverage_denominator": 27,
    "coverage_numerator": 20,
    "excluded_empty_session": 2,
    "excluded_no_seed_boundary": 5
  },
  "carriers": {
    "new_total_in_window": 426,
    "anchors_dispatch": 101,
    "anchors_change_created": 326,
    "anchors_total": 427,
    "in_flight_total": 3,
    "in_flight_anchored": 0,
    "in_flight_unanchored": 3
  },
  "changes": {
    "active_total": 15,
    "archived_total": 389,
    "created_parsed": 404,
    "new_total_in_window": 403,
    "archived_in_window": 389,
    "cycle_pairs": 389,
    "cycle_median": 0,
    "cycle_p90": 2,
    "cycle_max": 28,
    "cycle_same_day": 197
  },
  "ledger": {
    "series_days": 15,
    "register": 89,
    "grade": 1,
    "dispatch": 111,
    "close": 116,
    "reject": 0,
    "net": -27,
    "open_total": 75,
    "lead_pairs_usable": 45,
    "lead_closes_total": 161,
    "lead_median_days": 3,
    "lead_p90_days": 6,
    "lead_max_days": 8,
    "grade_events": 1,
    "register_with_score": 191,
    "migration_events": 147,
    "migration_register": 102,
    "migration_close": 43,
    "migration_reject": 2
  }
}
```
<!-- baseline-numbers:end -->

### 2.1 skill 命中面（原始与去重双报）

- 会话目录 18 个、会话文件 103 个（顶层 29 + 子代理 74 + 父会话目录 0）；原始命中 `raw = 205`（含子代理种子重放），顶层原始 `raw_top_level = 132`，按最后 `session/end-seed` 去重后 `counted = 24`。
- 会话覆盖：分母 27（有有效 user/message 的顶层会话），分子 20（有 ≥1 条去重后命中），覆盖 74.1%。
- `form` 分布：{'instructions': 24}（当前日志全为 `instructions`，无点名 / 自动触发可分列字段，V0 不伪造分列）。
- 去重后命中按 skill：

| skill | 命中 |
|---|---|
| `aind-env-tidy` | 1 |
| `aind-feature-discard` | 1 |
| `aind-workitem-dispatch` | 1 |
| `openspec-apply-change` | 14 |
| `openspec-explore` | 4 |
| `openspec-propose` | 3 |

- `zero_hit`（当前 `skills/aind-*` 目录名减命中名，25 个）：`aind-article-validate`、`aind-design-audit`、`aind-env-diagnose`、`aind-env-fix`、`aind-env-inspect`、`aind-env-warm`、`aind-feature-admit`、`aind-feature-assess`、`aind-feature-inspect`、`aind-feature-qualify`、`aind-implementation-audit`、`aind-iteration-draft`、`aind-localenv-clean`、`aind-localenv-migrate`、`aind-machine-observe`、`aind-machine-provision`、`aind-machine-repair`、`aind-machine-retire`、`aind-norm-audit`、`aind-requirement-harvest`、`aind-upstream-audit`、`aind-workitem-close`、`aind-workitem-grade`、`aind-workitem-register`、`aind-worktree-audit`。
- `legacy_names`：无（V0 不自动映射历史 `and-*` 名）。
- 排除计数：{'empty-session': 2, 'no-seed-boundary': 5}；逐源读取状态：{'ok': 103}。
- 父子链（`session_chain`）：103 个会话，status ok 41 / parent-unknown 62；parentUnknown 62（父日志不在样本集，典型为父会话已删 / 跨项目），成环 0。

### 2.2 迭代载体面（新开序列 + 当前在途快照）

- 新开：锚表覆盖 427 个 change（dispatch 101 + created 回退 326 + unobserved 0）；窗口内新开 426 个 = change 面 created 403 + 仅出现在 dispatch payload 的 23 个 change 名（当前 change 目录无对应目录）；1 个 created 落在窗口外：`relocate-runs-volume`，created 2026-12-06。
- 当前在途：`in_flight.total = 3`（`snapshot_only: true`，快照日 2026-12-07），其中 anchored 0 / unanchored 3；`merged_present = 1`（已合并但工作树仍在，按「非 master worktree」定义计入）。

| 分支 | 工作树 | merged_to_master | 锚 | 在途时长（天） |
|---|---|---|---|---|
| `feature/converge-inventory-engine` | `D:/code/andops/.agents/worktrees/converge-inventory-engine` | 否 | unobserved | — |
| `feature/converge-ledger-delivery-chain` | `D:/code/andops/.agents/worktrees/converge-ledger-delivery-chain` | 否 | unobserved | — |
| `feature/converge-session-lifecycle` | `D:/code/andops/.agents/worktrees/converge-session-lifecycle` | 是 | unobserved | — |

- V0 的载体锚是 **change 粒度**，三个在途工作树是「一个批次多 change」形态（分支名 `feature/<批次名>` 不对应任何 change 目录或 dispatch payload），因此全部 `unobserved`；这是口径边界，不是缺数据。

### 2.3 change 面

- 活动 change 15 个 / 归档 389 个（共 404 个 `created` 可解析、缺失 0）。
- 窗口内新开 403 个（= 全部 404 个中 created 落在窗口内者；1 个 created 2026-12-06 在窗口外）；窗口内归档 389 个（归档目录名 389/389 可解析，0 缺失）。
- `created→archived` 周期：可用配对 389 个，中位数 0 天、p90 2 天、最大 28 天、最小 0 天、同日完成 197 个；负值 0。

### 2.4 台账吞吐面

- 日序列 15 天（2026-11-21..2026-12-05）；totals：register 89 / grade 1 / dispatch 111 / close 116 / reject 0 / retype 0；净变 -27。
- 开放存量：当前 75（F 53 / D 22 / M 0 / T 0），窗口末日 75。
- lead time：可用 45 / close+reject 161（不可用 116：no-register 45；register-migration 71）；中位 3 天、p90 6 天、最大 8 天、最小 0 天。
- grade：显式 grade 事件 1 条；register 携带评分 191 条（并列报，不造日序列）。
- 迁移批次：147 条（register 102 / close 43 / reject 2），`ts` 统一 2026-11-20，整体不入日序列。

| 日期 | register | grade | dispatch | close | reject | net | 日末开放 |
|---|---|---|---|---|---|---|---|
| 2026-11-21 | 23 | 0 | 6 | 21 | 0 | +2 | 104 |
| 2026-11-22 | 17 | 1 | 12 | 12 | 0 | +5 | 109 |
| 2026-11-23 | 9 | 0 | 17 | 1 | 0 | +8 | 117 |
| 2026-11-24 | 5 | 0 | 14 | 13 | 0 | -8 | 109 |
| 2026-11-25 | 3 | 0 | 25 | 24 | 0 | -21 | 88 |
| 2026-11-26 | 17 | 0 | 0 | 8 | 0 | +9 | 97 |
| 2026-11-27 | 3 | 0 | 16 | 9 | 0 | -6 | 91 |
| 2026-11-28 | 1 | 0 | 0 | 17 | 0 | -16 | 75 |
| 2026-11-29 | 2 | 0 | 11 | 10 | 0 | -8 | 67 |
| 2026-11-30 | 4 | 0 | 1 | 1 | 0 | +3 | 70 |
| 2026-12-01 | 1 | 0 | 0 | 0 | 0 | +1 | 71 |
| 2026-12-02 | 2 | 0 | 0 | 0 | 0 | +2 | 73 |
| 2026-12-03 | 2 | 0 | 0 | 0 | 0 | +2 | 75 |
| 2026-12-04 | 0 | 0 | 0 | 0 | 0 | +0 | 75 |
| 2026-12-05 | 0 | 0 | 9 | 0 | 0 | +0 | 75 |

## 三、来源与复算命令

### 3.1 来源

| 段 | 来源 | 消费方式 |
|---|---|---|
| skill_hits | DSH 会话日志 `~/.dsh/sessions/<mangled>/session.v4.jsonl.zstd` | `skills/_shared/dsh_session_log.py` 全帧流式（多帧 zstd）+ `row_identity` / `session_chain` + `dsh_source.project_session_dirs` 目录发现；归档态取 `dsh_sessions.workspace_archive_ids` |
| carriers | `worktree_inventory.py --json` 全量（本 change 不消费摘要层） | 只取 `git_worktrees` + `feature_branches`；锚取 `ledger_timeseries` 同源事件流的 dispatch 最早 `ts` 与 change `created` |
| changes | `openspec/changes/` 目录与 `.openspec.yaml` | 纯文件读取（活动 + 归档） |
| ledger | `dev-notes/ledger/events/*.jsonl` | `skills/_shared/scripts/ledger/ledger.py` 的 `ledger_timeseries`（口径单源，不复制 JSONL 解析） |

- 运行环境：Python 3.12.10，zstandard 0.25.0，解码后端 `zstandard`；台账事件 482 条、会话文件 103 个、change 目录 404 个。
- 从 feature worktree 运行时，会话目录与盘点以 `git rev-parse --git-common-dir` 解析出的**主工作树**（`meta.project_root`）为项目锚；change / 台账读 `--repo` 指向的当前检出（`meta.repo`）。

### 3.2 复算命令

```bash
python skills/_shared/loop_ops_metrics.py --repo . --since 2026-08-01 --until 2026-12-05 --json
```

- 台账面单项复算（应与本 JSON `ledger` 段的 `daily` / `lead_time` / `grade` / `migration_batch` 等值）：

```bash
python skills/_shared/scripts/ledger/ledger.py stats --root . --daily --since 2026-11-21 --until 2026-12-05
```

- 归档数与周期复核：`python skills/_shared/iteration_metrics.py --repo . --json`（默认窗口不同，只作归档日期口径旁证）。

## 四、数字与 JSON 对拍

README 的 §二 数字块（`baseline-numbers`）与 `baseline-20261205.json` 逐项相等。复核：

```bash
python - <<'PY'
import json, re
from pathlib import Path

base_dir = Path('dev-notes/analysis/20261205-loop-ops-metrics-v0')
data = json.loads((base_dir / 'baseline-20261205.json').read_text(encoding='utf-8'))
readme = (base_dir / 'README.md').read_text(encoding='utf-8')
block = re.search(r'<!-- baseline-numbers:begin -->\n```json\n(.*?)\n```\n<!-- baseline-numbers:end -->', readme, re.S).group(1)
numbers = json.loads(block)
skill, carriers, changes, ledger = data['skill_hits'], data['carriers'], data['changes'], data['ledger']
lead = ledger['lead_time']
expected = {
    'skill_hits': {
        'raw': skill['raw'], 'raw_top_level': skill['raw_top_level'],
        'counted': skill['counted'], 'sessions_total': skill['sessions_total'],
        'coverage_denominator': skill['session_coverage']['denominator'],
        'coverage_numerator': skill['session_coverage']['numerator'],
        'excluded_empty_session': skill['excluded'].get('empty-session', 0),
        'excluded_no_seed_boundary': skill['excluded'].get('no-seed-boundary', 0),
    },
    'carriers': {
        'new_total_in_window': carriers['new_total_in_window'],
        'anchors_dispatch': carriers['anchors']['dispatch'],
        'anchors_change_created': carriers['anchors']['change-created'],
        'anchors_total': carriers['anchors']['changes_total'],
        'in_flight_total': carriers['in_flight']['total'],
        'in_flight_anchored': carriers['in_flight']['anchored'],
        'in_flight_unanchored': carriers['in_flight']['unanchored'],
    },
    'changes': {
        'active_total': changes['active_total'], 'archived_total': changes['archived_total'],
        'created_parsed': changes['created_parsed'],
        'new_total_in_window': changes['new_total_in_window'],
        'archived_in_window': changes['archived_in_window'],
        'cycle_pairs': changes['cycle_days']['pairs'],
        'cycle_median': changes['cycle_days']['median'],
        'cycle_p90': changes['cycle_days']['p90'],
        'cycle_max': changes['cycle_days']['max'],
        'cycle_same_day': changes['cycle_days']['same_day'],
    },
    'ledger': {
        'series_days': ledger['coverage']['series_days'],
        'register': ledger['totals']['register'], 'grade': ledger['totals']['grade'],
        'dispatch': ledger['totals']['dispatch'], 'close': ledger['totals']['close'],
        'reject': ledger['totals']['reject'], 'net': ledger['totals']['net'],
        'open_total': ledger['backlog']['open_total_current'],
        'lead_pairs_usable': lead['pairs_usable'], 'lead_closes_total': lead['closes_total'],
        'lead_median_days': lead['median_days'], 'lead_p90_days': lead['p90_days'],
        'lead_max_days': lead['max_days'],
        'grade_events': ledger['grade']['grade_events'],
        'register_with_score': ledger['grade']['register_with_score'],
        'migration_events': ledger['migration_batch']['events'],
        'migration_register': ledger['migration_batch']['register'],
        'migration_close': ledger['migration_batch']['close'],
        'migration_reject': ledger['migration_batch']['reject'],
    },
}
assert numbers == expected, 'README 数字与 baseline JSON 不一致'
print('README 数字与 baseline JSON：0 差异')
PY
```

PowerShell 等价写法：`@' ... '@ | python -`（把上面 heredoc 内容作为 here-string）。

## 五、排除原因与不可用面

| 面 | 排除 / 不可用项 | 原因 |
|---|---|---|
| skill_hits | 子代理会话 74 个 | 裸 id 目录的 `user/message` 流会重放父会话种子；只报数量，不参与命中分母 |
| skill_hits | 空会话 2 个 | 无有效 `user/message` 且无命中，按空会话排除 |
| skill_hits | 无 seed 边界会话 5 个 | 有 `user/message` 但无 `session/end-seed`，不猜边界，整会话不计命中 |
| skill_hits | 归档会话 0 个 | `workspace.json` 归档态口径；子代理随父判定 |
| carriers | 在途 unanchored 3 个 | 批次工作树名不对应 change；无 dispatch / created 锚 |
| changes | created 在窗口外 1 个（`relocate-runs-volume` 2026-12-06） | 固定窗口截断；不计入窗口新开，但计入目录总数 |
| ledger | 迁移批次 147 条 | `ts` 是迁移写入时点（2026-11-20），非业务日；不入日序列 |
| ledger | lead time 不可用 116 条 | `no-register` 45（迁移索引行从未开放）+ `register-migration` 71（登记属迁移批次）；不外推、不插补 |
| ledger | 坏事件行 0 条 | 当前事件流全部可解析 |
| 全局 | `meta.reasons` 空（无降级） | 本次运行四段均可用 |

## 六、快照漂移

- **稳定键**（固定窗口内重算应与本 JSON 等值）：`skill_hits`（raw / counted / by_skill / session_coverage / excluded；截断到 `--until`）、`changes`（new_per_day / archived_per_day / cycle_days）、`ledger.daily` / `ledger.lead_time` / `ledger.grade` / `ledger.migration_batch`。这些键只由窗口内事件派生。
- **快照键**（允许随现场变化，差异只记录、不改基线）：`carriers.*`（`snapshot_only: true`，在途存量 / 锚 / 时长随工作树与分支增减）、`ledger.backlog.open_current`（当前开放数，窗口后新事件会改）、`meta.repo` / `meta.argv` / `meta.home`（运行环境）。
- **口径边界导致的数字偏离设计抽样**：design D1 在 2026-12-05 抽查 `--D-code-andops--` 得「77 个会话目录 / 原始 79 / 去重 6」；本次 V0 为「103 个会话文件 / 原始 205 / 去重 24」。原因：① 本脚本按 `dsh_source.project_session_dirs` 取**项目全部会话目录**（master ∪ 现存 worktree ∪ 前缀归属孤儿，含 `bench/*` 运行目录），不止 master 单目录；② `raw` 含子代理种子重放；③ 自 12-05 起新增会话与 `session/end-seed` 封口，窗口内可计命中变化。口径一致，数字随现场。
- **漂移记录表**（首跑：空）：后续重跑按 `<日期 | 键 | 旧值 → 新值 | 原因>` 追加，不改已发布数字与 JSON。

| 日期 | 键 | 旧值 → 新值 | 原因 |
|---|---|---|---|
| — | — | 首跑，无漂移 | — |

## 七、复核结果（本次首跑）

| 复核项 | 命令 | 结果 |
|---|---|---|
| 同一命令连跑两次逐字节一致 | `loop_ops_metrics.py ... --json` ×2 | 一致（sha256 前缀 `5ea679279bc625e1`，31,524 字节） |
| 台账面等值 | `ledger.py stats --daily --since 2026-11-21 --until 2026-12-05` | `daily` / `lead_time` / `grade` / `migration_batch` 全等 |
| iteration_metrics 行为等价 | 抽取 `archive_entries` 前后 `--json` | 全等（归档数 76） |
| 目标测试 | `pytest test_loop_ops_metrics.py test_ledger_timeseries.py` | 31 passed |

## 八、已知偏差（相对 design）

1. **目录名固定为计划锚**：design D6 允许实施日晚于 20261205 时改用实际首跑日；本 change 的 tasks 4.1 固定路径，故目录名仍为 `20261205-loop-ops-metrics-v0`，README 记录实际首跑 2026-12-07（数据 `as_of` 为窗口内最大事件时间 2026-12-05T22:51:06+08:00）。
2. **项目锚解析**：从 feature worktree 以 `--repo .` 运行时，会话 / 盘点面以 `git rev-parse --git-common-dir` 解析主工作树（`meta.project_root`），change / 台账面仍读 `--repo` 当前检出；否则会话面会误报 `no-session-root`、盘点会把 master 误判为在途。
3. **skill 命中面范围**：取项目全部会话目录（含 `bench/*` 与孤儿目录），而非 design 抽查的单目录 `--D-code-andops--`；`raw` 含子代理种子重放，`counted` 仅顶层会话最后 `end-seed` 之后。
4. **载体锚的批次边界**：锚以 change 为准；一个 worktree 承载多 change 的批次名不对应 change，记 `unobserved`（本快照 3/3 在途均为该形态）。
5. **p90 定义**：最近秩（升序第 `ceil(0.9n)` 个），不插值；design 未规定插值口径。
6. **时区**：`zoneinfo` 无 `tzdata` 时退化为固定 `UTC+08:00`；上海无夏令时，日桶等价。

**最后更新**：2026-12-07
**版本**：`caliber_version v0.1`（基线 V0）
