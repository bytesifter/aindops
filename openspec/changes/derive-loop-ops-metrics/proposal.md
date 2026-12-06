# Proposal

## Why

`docs/charter.md:33` 把运营环列为「未建」：需要观测 AINDops 在所有安装处的使用行为，并把反馈送回定义环。闭环运行事实其实已经存在——DSH 会话日志（`user/message.source.kind=skill-invocation`）、台账 append-only 事件流（`dev-notes/ledger/events/*.jsonl`）、`openspec/changes` 目录（归档目录名自带日期）与 `worktree_inventory.py` 的现状盘点；但今天没有单一只读入口把这些事实派生为运营指标，每次观察（如 `20261130-token-cost-anatomy` 的人工全量拼装）都要临时重付一次取数成本。

D-46 要的是运营环观测面 V0：四类指标（skill 命中、迭代载体、change、台账吞吐）+ 口径 + 可复核基线。它与同批 D-44（上下文成本账）分工——D-44 管 token 成本，本 change 管闭环运行指标；两者复用 D-44 交付的同一 `dsh_session_log` 只读读取器（本 change 不另写 zstd 解码），不重复计量、不新引遥测、不改任何产品行为。

## What Changes

- **新增只读派生入口** `skills/_shared/loop_ops_metrics.py`：单命令输出四类指标（skill 命中 / 迭代载体 / change / 台账吞吐）与来源、窗口、跳过原因；`--json` 供基线与复核，默认不写任何对象；skill 命中面经 D-44 的 `dsh_session_log` 全帧读取器，不自建解码。
- **台账读面扩为可选时间序列**：`skills/_shared/scripts/ledger/ledger.py` 的 `stats` 增加 `--daily --since --until`，输出 register / grade / dispatch / close 日计数、开放积压净增与登记→关闭 lead time；默认 `stats` 输出键保持不变。
- **复用而非重写归档日期口径**：`skills/_shared/iteration_metrics.py` 仅把归档目录的日期前缀解析抽成可复用函数，默认窗口（2026-09-25..2026-10-09）与 `--json` 输出不变。
- **产出 V0 基线**：`dev-notes/analysis/20261205-loop-ops-metrics-v0/README.md`（口径、数字、已知偏差、复算命令）与 `baseline-20261205.json`（机器可读快照）。
- **测试与镜像**：新增 `skills/_shared/tests/test_loop_ops_metrics.py`、`test_ledger_timeseries.py`，并同步 `.dsh/skills/_shared` 副本。
- **不改**：任何 skill / 入口 / 台账写链 / 部署行为；不重建 telemetry，不写 `openspec/specs/`。

## Capabilities

无 spec 变更（skip_specs: true）。本 change 只新增只读派生工具、台账只读时间序列读面与基线文档，不改变任何产品行为，因此不建立能力规格；`.openspec.yaml` 已设 `skip_specs: true`。

行为落点：

- `skills/_shared/loop_ops_metrics.py`：四类指标的只读派生入口（新增；会话面消费 D-44 的 `dsh_session_log.py`）。
- `skills/_shared/scripts/ledger/ledger.py`：`stats` 的可选日序列读面（默认输出向后兼容）。
- `skills/_shared/iteration_metrics.py`：归档日期解析的可复用小函数（行为等价重构）。
- `dev-notes/analysis/20261205-loop-ops-metrics-v0/`：V0 基线落点（规划，实施时生成）。

## Impact

- 新增：`skills/_shared/loop_ops_metrics.py`、两个测试文件、V0 基线目录。
- 修改：`skills/_shared/scripts/ledger/ledger.py`、`skills/_shared/iteration_metrics.py`、`.dsh/skills/_shared/` 镜像。
- 依赖：`skills/_shared/dsh_session_log.py`（D-44 先行交付的只读读取器）+ 可选 `zstandard`；缺失时按原因降级，不新增运行时依赖。
- 前置：D-44 先合入读取器；未合入时本 change 不实施 skill 段，也不自建解码器。
- 无 API、无数据迁移、无产品行为变更；基线为只读分析产物。
