# Rerun protocol：第二轮完整数据（v2）

- **目标**：同一协议复跑一轮，取一版新的完整数据作为报告/文章主数据；v1（2026-12-02 首轮）保留为第一轮对照。
- **协议不变**：完全沿用 `protocol.md`（H1/H1b/H2、15 轮剧本、A 每轮重打 12 份 / B 仅首轮 1 份、每臂 3 次、前 6 次矩阵顺序）。不修改剧本、指标、判据与断点定义。
- **运行根**：`D:\code\andops-bench\rerun-20261202`（仓外；`BENCH_ROOT` 覆盖）。
- **run id**：`A-01b`、`B-01b`、`B-02b`、`A-02b`、`A-03b`、`B-03b`（`run_matrix.py --run-id-suffix b`）。
- **数据落点**：原始件在 `BENCH_ROOT/runs/<run_id>/`；本轮 manifest 落 `BENCH_ROOT/data/manifest.jsonl`，分析后把 v2 的 CSV/manifest 复制进仓内 `data/`，v1 数据移入 `data/v1/`。
- **前置**：先做环境冒烟（`harness/self_test.py` + 一次最小 headless 调用），通过后再开跑；provider/凭据异常按 `protocol.md` §9 中止并记录。
- **对照判据**：若 v2 与 v1 的 ΔW/ΔR 方向一致、H1b/H2 结论一致，v2 作为主数据并在报告注明两轮；若方向冲突，报告并列两轮、分析原因，不静默择一。
- **质量盲评**：v2 的 6 个 change 工件重新匿名盲评（两名评估者）；v1 `quality.csv` 保留在 `data/v1/`。
- **偏差**：任何与 `protocol.md` 不一致的处置写进 `data/deviations.md`；本轮不预期协议修订。
