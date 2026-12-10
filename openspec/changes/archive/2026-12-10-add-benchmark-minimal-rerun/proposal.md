# Proposal

## Why

`add-injection-policy-benchmark` 已产出 v1 的 6 次完整数据（每臂 3 次）。原计划的 v2 6 次复跑在 `A-01b` 第 2 轮后被中止：6 次约 4.8 小时，时间成本过高。改为**每臂 1 次的最小复跑**：不追求均值或统计，只取一版新的最小完整数据，检查 `ΔW/ΔR` 方向、H1b、H2 与端点是否与 v1 一致。

## What Changes

- 中止并清理 v2 6 次复跑：`D:\code\andops-bench\rerun-20261202\runs\A-01b`（仅部分轮次）移入 `D:\code\andops-bench\superseded-20261202b\`，不复用。
- 新增最小复跑：`A-01m`、`B-01m` 各 15 轮；`BENCH_ROOT=D:\code\andops-bench\rerun-min-20261202`；协议、剧本、夹具、模型、断点定义全部沿用 `protocol.md`。
- 新增 `spotcheck-protocol.md`：n=1 的预注册与判据（方向一致/不一致的定义；不做均值、不做统计、不做质量盲评）。
- 数据落点：原始 run 在仓外；分析产物放 `data/v2-min/`；v1 的 `data/*.csv` 与 `data/manifest.jsonl` 保持不动，仍是报告/文章主数据。
- 报告增加「最小复跑」小节：把 `A-01m`/`B-01m` 与 v1 每 run 的 W/R 范围、行为、端点对照；若方向冲突，并列并说明。
- 修订旧 change：`add-injection-policy-benchmark` 的 group 9（6 次 v2 复跑）由本 change 取代，移除/标注未执行项，恢复旧 change 可归档状态。

## Capabilities

### New Capabilities

- 无。本 change 不改产品行为；`.openspec.yaml` 已声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 新增 `dev-notes/analysis/20261201-skill-injection-benchmark/spotcheck-protocol.md`、`data/v2-min/` 与报告小节。
- 仓外新增 `D:\code\andops-bench\rerun-min-20261202\`；中止的 v2 证据移入 `superseded-20261202b`。
- 不改 `articles/skill-invocation-discipline.md` 的主数据口径（v1 仍是 n=3）；除非最小复跑出现方向冲突，才在报告/文章加限定说明。
- 不改 `norms/`、`skills/`、`cli/`、`deploy/` 与产品接口。
