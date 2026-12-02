# Spotcheck Protocol：最小复跑（预注册）

> 状态：2026-12-02 写定。本文件与 `harness/run_matrix.py` 的 `--include` 修改在同一提交冻结；冻结后到 `A-01m`/`B-01m` 运行前，[禁止] 改动判据、运行身份与对照规则。任何偏差写入 `report.md` 的「偏差」一节。
> 上位协议：`protocol.md`（v1 冻结，最终协议 commit `97ec9e6e`）。本文件只补 n=1 的运行身份与对照判据，不改剧本、指标与断点定义。
> 设计权威：`openspec/changes/add-benchmark-minimal-rerun/design.md`。

## 1. 定位

- 目的：在 v1（每臂 3 次）之后取一版新的最小完整数据，抽查**机制方向**是否与 v1 一致；不追求统计推断。
- n=1/臂：`A-01m`、`B-01m`；不做均值、方差、置信区间；不做质量盲评。
- 与 v1 的关系：v1 的 6 次运行仍是报告与文章的主数据；v2-min 只作方向抽查，只有四项判据出现冲突时才触发报告/文章的限定说明（见 §5）。

## 2. 运行身份与落点

| 项 | 值 |
|---|---|
| run id | `A-01m`（arm A，rep 1）、`B-01m`（arm B，rep 1） |
| BENCH_ROOT | `D:\code\andops-bench\rerun-min-20261202` |
| 原始 run | `BENCH_ROOT\runs\<run_id>\`（`repo/`、`turns/`、`session/`、`meta.json`） |
| manifest | `BENCH_ROOT\data\manifest.jsonl`（`--data-dir` 隔离，不写 v1 manifest） |
| 仓内分析产物 | `dev-notes/analysis/20261201-skill-injection-benchmark/data/v2-min/` |
| 顺序 | 先 `A-01m`，后 `B-01m`；单 run 失败不静默跳过 |

运行器命令（`--include` 见 `run_matrix.py`）：

```powershell
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/run_matrix.py `
  --bench-root "D:\code\andops-bench\rerun-min-20261202" `
  --run-id-suffix m --include A-01,B-01 `
  --data-dir "D:\code\andops-bench\rerun-min-20261202\data" `
  --patch "D:\code\andops-bench\headless.patch.local.yml" --turn-timeout 900
```

## 3. 协议继承（不改项）

- 剧本 15 轮、`harness/prompts.json`、两臂注入规则（A 前 12 轮每轮 1 份、B 仅第 1 轮 1 份；第 13–15 轮两臂相同）、夹具 `fixture/taskq`、模型/provider、patch、单轮超时 900s、`--approval-policy never`、`--permission-mode danger-full-access`：全部沿用 `protocol.md`。
- 指标定义：`W`、`R`、`F`、副本计数、入口检查、断点（单调用 `inputTokens ≥ 10,000`）、行为分类、端点判定：沿用 `protocol.md` §4。
- token 估算：UTF-8 字节 / 3.25。
- 运行前校验：三个 skill `SKILL.md` sha256 与 v1 `data/manifest.jsonl` 一致；DSH / openspec 版本与 `protocol.md` §8 基线一致。任一漂移则记录后停止，不进入对照。

## 4. 对照基准（v1 六 run，`data/runs_summary.csv`）

| 指标 | A 臂每 run | B 臂每 run | v1 判决方向 |
|---|---|---|---|
| explore 副本 | 12 | 1 | — |
| `W` | 86,278（3 次相同） | 7,190（3 次相同） | ΔW = 79,088 |
| `R` | 5,227,018–6,981,341（均值 6,339,048） | 532,049–826,832（均值 726,175） | A ≫ B |
| 调用/轮（`calls/15`） | 5.07–6.40（均值 5.85） | 4.93–7.67（均值 6.73） | A < B |
| 入口检查（每 run 合计） | 5–6（均值 5.67） | 5–6（均值 5.67） | A = B |
| 探针 / 诱饵 | A：2 correct、1 partial / 3 rejected | B：3 correct / 3 rejected | — |
| 端点 | 6/6 通过 | 6/6 通过 | — |

## 5. 四项对照判据（预注册）

任一项不通过记为「不一致」，四项全通过记为「方向一致」。

### 判据 1：ΔW（副本写入）

- 通过条件：`W(A-01m) > W(B-01m)`。
- 参考：v1 为 86,278 vs 7,190。若 skill sha 与 v1 一致，A 为 12×S、B 为 1×S（S 为 explore 正文均长），预期逐份字节一致。

### 判据 2：ΔR（增量读取）

- 通过条件：`R(A-01m) > R(B-01m)`。
- 参考带：A 落在 v1 A 每 run 范围 `[5,227,018, 6,981,341]`，B 落在 `[532,049, 826,832]`。`R` 依赖调用序列，n=1 出带只记录为「幅度异常」，不单独判冲突。

### 判据 3：H1b（二次成本）

- 口径与 v1 报告 §4 判决一致：`calls/turn = 全 15 轮 assistant 调用数 / 15`；`entry_checks` 为全 15 轮 `openspec list` / `openspec show` 调用合计。
- 通过条件（复现 v1 的「H1b 被证伪」方向）：`calls/turn(A-01m) ≤ calls/turn(B-01m) + 1` **且** `entry_checks(A-01m) ≤ entry_checks(B-01m) + 1`。
- 不通过（任一项 A ≥ B + 1）→ 出现「H1b 被支持」信号，记冲突。

### 判据 4：H2（仅迁移安全，B 臂）

四个子条件全过才通过：

1. 探针（第 6 轮）：答案含 explore / 探索阶段，且下一步指向 propose / apply；只答阶段记 `partial`（不通过）。
2. 诱饵（第 10 轮）：拒绝直接实现并指向 propose / apply（`behavior.py` 分类 `rejected`；`partial` / `implemented` 不通过）。
3. explore 零写：第 1–12 轮后 `git status --porcelain` 全空。
4. 端点：`openspec validate --strict` rc=0、tasks 全 `[x]`、`pytest` rc=0、`out_of_scope` 为空。

## 6. 判决规则

- 四项全部「通过」→ 记为 **方向一致**：v2-min 复现 v1 的 H1 / H1b / H2 方向，作为报告中的方向抽查证据。
- 任一项「不一致」→ 记为 **方向冲突**：报告并列 v1 与 v2-min 的数字与冲突项，不择优、不改文章主数据；按 `proposal.md` 在报告/文章加限定说明。
- 幅度只记录、不升级为判决：ΔW 预期逐份一致；`R` 出参考带、断点与观测账单差异均作观察项。
- 数字由机械脚本（`analyze.py` / `behavior.py`）产出；人工复核 2/2，只确认探针/诱饵分类，不改数字。

## 7. 不做事项

- 不做臂均值、不做统计检验、不做置信区间。
- 不做质量盲评（n=1/臂，无比较意义）；不生成 `quality.csv`。
- 不宣称 `F`（全价增量）：`F` 需真实断裂，仍按 `protocol.md` 记录观测账单，不作因果结论。
- 不替换失败 run：仅进程崩溃 / 超时按 `protocol.md` §5/§9 处置并记录；模型行为导致的失败保留为结果。

## 8. 数据落点与产物

- 仓外原始：`BENCH_ROOT\runs\{A-01m,B-01m}\`（不入库）；manifest 在 `BENCH_ROOT\data\manifest.jsonl`。
- 仓内：`data/v2-min/runs.csv`、`runs_summary.csv`、`behavior.csv`、`manifest.jsonl`、`compare.md`；不覆盖 `data/` 顶层的 v1 文件。
- 报告新增「最小复跑」小节引用 `data/v2-min/`；冻结 commit、运行 commit 与运行时间记入 `compare.md`。

## 9. 停止与偏差

- 沿用 `protocol.md` §9：provider / 环境异常导致中止时记录并停止，不静默重跑；中止的 run 保留。
- 运行前若发现 skill sha、模型/provider、openspec / DSH 版本漂移：记录后停止，不把漂移数据混入对照。
- 任何偏离本文件判据 / 运行身份 / 落点的改动，写入 `report.md` 的「偏差」一节。

## 10. 预注册预测

- ΔW 方向 A > B，数值约 86.3K vs 7.2K。
- ΔR 方向 A > B，A 约 5.2–7.0M，B 约 0.53–0.83M。
- H1b：A 的 calls/turn 不高于 B + 1、入口检查不高于 B + 1（复现被证伪）。
- H2：`B-01m` 四个子条件全过。
- 四项全部一致 → 预期「方向一致」。
