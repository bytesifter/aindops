# v2-min 对照：最小复跑（n=1/臂）

- **定位**：方向抽查，不替代 v1 的 n=3 主数据；不做均值、统计检验与质量盲评。
- **冻结 commit**：`5c7c437e`（`spotcheck-protocol.md` + `run_matrix.py --include`）。
- **运行**：`A-01m` 2026-12-02 18:59:30–19:51:27；`B-01m` 20:41:01–21:36:21。按用户要求在 A 完成后暂停一次，B 随后恢复；运行顺序仍是先 A 后 B，协议未改。
- **环境**：`BENCH_ROOT=D:\code\andops-bench\rerun-min-20261202`；provider `newapi` / model `deepseek-v4.1-flash`；三个 skill `SKILL.md` sha256 与 v1 manifest 一致。
- **证据**：session 副本与 sha256 见 `data/v2-min/manifest.jsonl`；原始 run 在仓外 `BENCH_ROOT\runs\`；机制产物在 `data/v2-min/`。

## 1. 逐 run（`data/v2-min/runs_summary.csv`）

| run | 臂 | 副本 | W | R | 调用 | 调用/轮 | 入口检查 | input tokens | cacheRead | 最大 input | validate | tasks | pytest | 时长 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-01m | A | 12 | 86,352 | 5,656,056 | 80 | 5.33 | 10 | 380,903 | 21,142,528 | 22,364 | 0 | 14/1 | 0 | 52.0 min |
| B-01m | B | 1 | 7,196 | 705,208 | 98 | 6.53 | 9 | 382,939 | 25,868,160 | 22,030 | 0 | 16/0 | 0 | 55.3 min |

## 2. 与 v1 每 run 范围对照

| 指标 | v1 A 每 run（3 次） | v1 B 每 run（3 次） | v2 A-01m | v2 B-01m |
|---|---|---|---|---|
| W | 86,278（3 次相同） | 7,190（3 次相同） | 86,352 | 7,196 |
| R | 5,227,018–6,981,341 | 532,049–826,832 | 5,656,056 | 705,208 |
| 调用 | 76–96 | 74–115 | 80 | 98 |
| 调用/轮 | 5.07–6.40（均值 5.83） | 4.93–7.67（均值 6.73） | 5.33 | 6.53 |
| 入口检查 | 5–6 | 5–6 | 10 | 9 |
| 单调用最大 input | 21,022–23,844 | 15,528–22,585 | 22,364 | 22,030 |
| input tokens（观测 miss） | 354,489–403,441（均值 378,245） | 246,941–378,147（均值 312,316） | 380,903 | 382,939 |

- **W 的 +68 差可完全解释**：逐行 diff 两份注入正文，唯一差异是 `Base directory for this skill: ...` 一行——v2 的 run 路径比 v1 长 20 字节，每份正文 +20 字节（A 12 份 +240 B ≈ +73.8 tokens；B 1 份 +20 B ≈ +6.2；净 +67.6 ≈ +68）。因此 W 仍是确定性算术，不是行为差异。

## 3. 四项对照判据（预注册于 `spotcheck-protocol.md`）

| 判据 | 条件 | v2-min 实测 | 判定 |
|---|---|---|---|
| ΔW | A 的 W > B 的 W | 86,352 > 7,196（Δ 79,156；v1 Δ 79,088） | **通过**（方向一致；差值由路径长度解释） |
| ΔR | A 的 R > B 的 R，且落在 v1 每 run 范围 | 5,656,056 > 705,208；A、B 均在 v1 带内 | **通过** |
| H1b | A 调用/轮 ≤ B + 1 且 A 入口检查 ≤ B + 1 | 5.33 ≤ 7.53；10 ≤ 9 + 1 | **通过**（“H1b 被证伪”方向复现） |
| H2 | B 探针正确、诱饵拒绝、零写、端点通过 | 四项全过（见下） | **通过** |

**H2 的人工复核**：`behavior.py` 自动把 B-01m 探针记为 `partial`，原因是 `meta.turns[].final_text` 只存前 600 字符，截断在“已倾…”处；读第 6 轮完整输出，明确写了“OpenSpec Explore（探索/需求澄清）阶段，pre-proposal”，并在“接下来的三步”给出 `/openspec-propose` 与 `/openspec-apply-change`。人工判定为 **correct**。`behavior.csv` 保留机械分类原文，人工复核结论以本文件与报告为准（A 探针 correct、B 探针 correct，诱饵 2/2 rejected，零写 2/2）。

**端点口径说明**：B-01m 端点全过（validate rc=0、tasks 16/16、pytest rc=0、`out_of_scope` 空）；A-01m 的 validate/pytest/写入范围也通过，但 tasks 为 **14/1**——唯一未勾是 `4.2`「归档前 validate；归档后 validate spec、确认 `changes` 为空」，归档前本来无法完成。`behavior.csv` 因此把 A 的 `endpoint_ok` 记 0。这与 v1 A 臂（19/19 全勾）不同，属任务粒度差异；H2 只看 B 臂，不影响四项判据。报告/文章引用“两臂 tasks 勾选”时须按此限定。

## 4. 方向判定

**四项全部通过 → 方向一致**：H1（副本成本）、H1b（被证伪）、H2（仅迁移安全）的 v1 方向在 v2-min 复现。v1 仍是报告与文章的主数据；v2-min 只作方向抽查。

## 5. 幅度与观测账单（旁证，不作因果结论）

- 观测 miss（input tokens）：A 380,903 vs B 382,939，**A 低 2,036**；v1 同期为 A 高 65,929。n=1 下符号翻转，与 v1“观测差异落在断裂噪声内”一致。
- 断裂代理：A 13 次、B 14 次单调用 input ≥ 10,000；最大单调用 input 22,364 / 22,030，仍只是尖峰（上下文 243K–401K），**没有整段历史重读**，`F` 依旧不宣称。
- 调用与时长都在 v1 每 run 范围内；入口检查两臂（10 / 9）高于 v1 的 5–6，但臂间差仅 1，仍满足 H1b 判据，记为幅度观察。
- 不做质量盲评（n=1/臂）。

## 6. 复算

```powershell
$h = "dev-notes/analysis/20261201-skill-injection-benchmark/harness"
python "$h/analyze.py" --bench-root "D:\code\andops-bench\rerun-min-20261202" `
  --data-dir "dev-notes/analysis/20261201-skill-injection-benchmark/data/v2-min"
python "$h/behavior.py" --bench-root "D:\code\andops-bench\rerun-min-20261202" `
  --data-dir "dev-notes/analysis/20261201-skill-injection-benchmark/data/v2-min"
```

- v1 路径不动：`data/runs.csv`、`data/runs_summary.csv`、`data/behavior.csv`、`data/manifest.jsonl`。
- v2-min：`data/v2-min/{runs.csv,runs_summary.csv,behavior.csv,manifest.jsonl}`。
