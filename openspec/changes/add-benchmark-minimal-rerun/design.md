# Design

## Context

- `add-injection-policy-benchmark` 已完成 v1：6 次运行（A/B 各 3），确定性 `ΔW≈79.1K`、`ΔR≈5.61M`，H1 成立、H1b 被证伪、H2 成立；端点全通过（见 `report.md`）。
- 原计划 v2 6 次复跑在 `A-01b` 第 2 轮后被中止；6 次约 4.8 小时，时间成本高于收益。
- 现有 harness 已支持 `--bench-root`、`--run-id-suffix`、`--data-dir`；`run_matrix.py` 固定 6 个 ORDER，需要按需过滤。
- 旧 change `add-injection-policy-benchmark` 的 group 9 已加 9.1/9.2，9.3–9.9 未执行；本 change 取代它。

## Goals / Non-Goals

**Goals:**

- 取一版**每臂 1 次**的最小完整数据（`A-01m`/`B-01m`，各 15 轮），不追求均值，只做方向/机制对照。
- 用 v1 的每 run 范围作为对照基准，给报告增加可复核的「最小复跑」小节。
- 保持 v1 数据的报告/文章主口径不变；最小复跑不替代 n=3。
- 把旧 change 的未执行 group 9 项收口，使旧 change 恢复可归档状态。

**Non-Goals:**

- 不做统计推断、不计算臂均值、不做质量盲评（n=1 无比较意义）。
- 不改 `protocol.md` 的剧本、指标、判据与断点定义；不强行制造缓存断裂。
- 不重写文章主数据；只有方向冲突时在报告/文章加限定说明。
- 不清理 v1 或文章；不新增产品能力。

## Decisions

**D1 每臂 1 次，而不是 2 次或 6 次。**
6 次约 4.8h；2 次约 3.2h，但仍不足以为均值。n=1 的定位是「新环境下的机制抽查」：看方向、看 H1b/H2、看端点，不做估计。备选：2 次（时间翻倍、收益有限）、6 次（已被时间否决）。

**D2 协议与两臂不变，只改运行身份与落点。**
剧本、`prompts.json`、夹具、模型、patch、单轮超时、danger-full-access 全部沿用 `protocol.md`；run id `A-01m`、`B-01m`；`BENCH_ROOT=D:\code\andops-bench\rerun-min-20261202`；manifest 落 `BENCH_ROOT/data/manifest.jsonl`。备选：换场景/换模型（外推问题，不在本次时间预算内）。

**D3 运行器扩展 `run_matrix.py` 的 `--include` 过滤。**
加 `--include A-01,B-01`（基于 base id 过滤），复用 keep-awake、顺序、跳过已完成、dry-run 逻辑；不新写第二套 runner。备选：两次手工 driver 调用（无法复用 keep-awake 与顺序保护）。

**D4 对照判据（预注册到 `spotcheck-protocol.md`）。**
对 v1 的 6 个 run 取范围，检查：
- `ΔW`：A 的 W > B 的 W（v1 为 86,278 vs 7,190）；
- `ΔR`：A 的 R > B 的 R（v1 A 5.23–6.98M，B 0.53–0.83M）；
- H1b：A 的调用/轮与入口检查不高于 B + 1；
- H2：B 探针正确、诱饵拒绝、explore 零写、端点通过。
四项全对齐记「方向一致」；任一项冲突记「不一致」并并列报告，不改文章主数据。备选：用 v2 均值做对照（n=1 不可做均值）。

**D5 不做质量盲评。**
2 个工件、1 个/臂，盲评无法比较；报告注明“最小复跑不做质量维度”。行为分类沿用 `harness/behavior.py`，人工复核 2/2。

**D6 数据谱系与清理。**
`A-01b` 部分 run 移入 `D:\code\andops-bench\superseded-20261202b\`，不复用；v2-min 原始 run 在仓外，分析产物放 `data/v2-min/`；v1 的 `data/*.csv`、`manifest.jsonl`、`quality.csv` 不动。runner 的 `--data-dir` 指向复跑根，避免污染 v1 manifest。

**D7 旧 change 收口。**
修订 `add-injection-policy-benchmark/tasks.md`：移除未执行的 9.3–9.9，在 group 9 下留一行说明“由 `add-benchmark-minimal-rerun` 取代”；9.1/9.2 保留为已执行。修订后旧 change 应回到可归档的完成态（28 项全勾的等效判定）。

## Risks / Trade-offs

- [n=1 不具代表性] → 明确标注为机制抽查；只用 v1 范围做方向对照，不写均值/统计结论。
- [provider/休眠再次导致失败] → 先跑 self-test + 最小 headless；矩阵用 keep-awake；失败按 protocol §9 中止并记录，不静默重跑。
- [方向冲突] → 报告并列 v1/v2-min 与冲突项，不择优、不改文章主数据。
- [旧 change 任务修订破坏校验] → 修订后跑 `openspec validate --strict` 两个 change，确认旧 change 仍 valid。
- [时间仍超预算] → 2 次约 1.5–2h；若首轮异常，先修环境再继续，不并行。
- [数据混用] → run id 后缀 `m`、独立 BENCH_ROOT、独立 data dir；v1 路径不动。
