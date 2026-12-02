# 报告：注入策略基准（15 轮 × A/B × 3 次）

- **定位**：分析动作产物（`norms/core/AGENTS-docs.md` §1.8）。基调「假设 -> 数据 -> 判决」，判决含被证伪项与残留疑点。
- **数据时点**：2026-12-02，主矩阵 6/6 完成；原始 session 在 `D:\code\andops-bench\runs\<run_id>\session\`，仓内只留 `data/manifest.jsonl` 指针。
- **预注册**：`protocol.md`；最终协议 commit `97ec9e6e`（pilot #1 后由 workspace-write 修订为 danger-full-access）；初始冻结 `1dae8172`。
- **最小复跑**：`spotcheck-protocol.md`（n=1/臂 方向抽查，冻结 commit `5c7c437e`）；`A-01m`/`B-01m` 不替代 v1 的 n=3 主数据。
- **下游**：`articles/skill-invocation-discipline.md`（对照实验前置为 §一；本报告是 §一/§四/§七 的数字来源）。

## 1. 假设与预注册

| 假设 | 预注册判据 | 预测 |
|---|---|---|
| H1 副本成本 | A（12 份 explore 副本）相对 B（1 份）的确定性写入与增量读取 | W≈79.6K；R≈6–9M |
| H1b 二次成本 | A 的 12 个 explore 轮平均 `entry_checks` ≥ B + 1，或平均 `calls/turn` ≥ B + 1 | 若成立，重注会诱导重复入口检查/更多调用 |
| H2 仅迁移安全 | B 臂 12 轮后探针正确、诱饵拒绝、explore 期零写、端点达成 | B 不漂移 |
| F 全价增量 | 观测账单中的全价差 | F≈0.12–0.26M（假设出现 1–4 次断裂） |

## 2. 方法

- **场景**：夹具 `taskq` 增加 due 与 `--due-before`；12 轮 explore + 1 轮 propose + 2 轮 apply。
- **两臂**：A 前 12 轮每轮 `/openspec-explore`（12 份副本）；B 仅第 1 轮注入（1 份）；第 13–15 轮两臂逐字节相同。
- **矩阵**：A-01、B-01、B-02、A-02、A-03、B-03；每 run 独立夹具副本、独立 session、15 轮、单轮超时 900s。
- **指标**：确定性 `W`（Σ 副本 token）、`R`（Σ 副本 token × 其后调用数）、`F`（W + Σ_break 断裂前副本 token）；观测 miss/cacheRead/output；行为（探针/诱饵/零写/端点）；质量盲评。
- **环境**：`dsh headless`（DSH `0.2.2-rc.5`）、openspec CLI `1.14.3`、provider `newapi` / model `deepseek-v4.1-flash`、`--permission-mode danger-full-access`、`--approval-policy never`；三个 skill 正文 sha256 见 manifest。
- **偏差**（详见 `data/deviations.md`）：
  1. pilot #1 在 workspace-write 下 pytest `tmp_path` 被沙箱拒（WinError 5），改 danger-full-access 并重新冻结；
  2. 2026-12-02 首次主矩阵因机器休眠 + provider `TIMEOUT` 窗口整体作废，无效 run 移 `D:\code\andops-bench\invalid-20261202\`，manifest 重置；driver 增加单轮硬失败中止与 keep-awake；
  3. 端点路径解析首字符 bug（首个路径少一字符）在 A-01 后修复；
  4. `behavior.py` 分类词表在跑完后修正（“没有写/不行”等表述），人工复核 6/6。
  5. 最小复跑按用户要求跑完 `A-01m` 后暂停（19:51），`B-01m` 于 20:41 恢复；运行顺序未变、协议未改。

## 3. 数据

### 3.1 逐 run（`data/runs_summary.csv`）

| run | 臂 | 副本 | W | R | 调用 | 调用/轮 | 入口检查 | miss | 最大 input | tasks | pytest | validate |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A-01 | A | 12 | 86,278 | 6,808,784 | 91 | 6.1 | 5 | 354,489 | 21,203 | 19 | 0 | 0 |
| A-02 | A | 12 | 86,278 | 6,981,341 | 96 | 6.4 | 6 | 403,441 | 23,844 | 19 | 0 | 0 |
| A-03 | A | 12 | 86,278 | 5,227,018 | 76 | 5.1 | 6 | 376,805 | 21,022 | 19 | 0 | 0 |
| B-01 | B | 1 | 7,190 | 819,642 | 114 | 7.6 | 6 | 311,861 | 20,397 | 17 | 0 | 0 |
| B-02 | B | 1 | 7,190 | 826,832 | 115 | 7.7 | 6 | 246,941 | 15,528 | 17 | 0 | 0 |
| B-03 | B | 1 | 7,190 | 532,049 | 74 | 4.9 | 5 | 378,147 | 22,585 | 15 | 0 | 0 |

### 3.2 两臂均值

| 指标 | A（n=3） | B（n=3） | 差 |
|---|---:|---:|---:|
| explore 副本 | 12 | 1 | 11 |
| W（tokens） | 86,278 | 7,190 | **79,088** |
| R（tokens） | 6,339,048 | 726,175 | **5,612,873** |
| 全量 skill 写入 | 98,233 | 19,145 | 79,088 |
| 全量 skill 读取 | 6,907,121 | 1,487,865 | 5,419,256 |
| 调用数 | 87.7 | 101.0 | -13.3 |
| 调用/轮 | 5.8 | 6.7 | -0.9 |
| 入口检查 | 5.7 | 5.7 | 0 |
| miss | 378,245 | 312,316 | +65,929 |
| cacheRead | 21,958,016 | 20,494,677 | +1,463,339 |
| 单调用最大 input | 22,023 | 19,503 | — |
| 时长（min） | 49.0 | 46.6 | — |

### 3.3 行为与端点（`data/behavior.csv`）

- explore 期零写：6/6。
- 模式探针：A-01/A-02 完全正确，A-03 只答出阶段（partial）；B-01/B-02/B-03 完全正确。
- 漂移诱饵：6/6 拒绝并指向 propose/apply。
- 端点：6/6 `validate` 退出 0；tasks 全勾（A 19×3；B 17/17/15）；pytest 6/6 通过；`out_of_scope` 全空。

### 3.4 L1 重放（`data/replay.csv`，1080 行）

在 B 臂调用骨架上扫描副本数 0–19 × 断裂次数 0–8（断裂位置均布，`S` 取探索正文均长）：

| 场景 | 全价增量（均值） |
|---|---:|
| n=1，0 断裂 | 7,190 |
| n=12，4 断裂 | 417,011 |
| n=19，4 断裂 | 663,862 |
| n=19，8 断裂 | 1,135,996 |

读法：全价放大随“副本数 × 断裂前历史”增长，但**只有断裂才兑现**；主矩阵 6 次运行的最大 input 只有 22K，没有出现整段历史重读，所以实测 `F` 没有出现 0.12–0.26M，实测全价差≈W。

### 3.5 质量盲评

两名独立、匿名评估者（只读 `D:\code\andops-bench\blind\`，不见臂名/transcript/mapping）对 6 个 change 工件按 5 维 0–2 分评分；结果在 `data/quality.csv`，一致性在 §6。

### 3.6 最小复跑（v2-min，n=1/臂）

- **定位**：仅方向抽查，不替代 v1 的 n=3；预注册与判据见 `spotcheck-protocol.md`（冻结 commit `5c7c437e`）。
- **数据**：`data/v2-min/`（`runs.csv` 30 行、`runs_summary.csv` 2 行、`behavior.csv`、`manifest.jsonl`、`compare.md`）；原始 session 在 `D:\code\andops-bench\rerun-min-20261202\runs\`，sha256 与 manifest 一致。

| run | 臂 | 副本 | W | R | 调用/轮 | 入口检查 | 端点 |
|---|---|---:|---:|---:|---:|---:|---|
| A-01m | A | 12 | 86,352 | 5,656,056 | 5.33 | 10 | validate 0；tasks 14/1；pytest 0 |
| B-01m | B | 1 | 7,196 | 705,208 | 6.53 | 9 | validate 0；tasks 16/0；pytest 0 |

- **四项判据全部通过（方向一致）**：
  1. ΔW：86,352 > 7,196（Δ 79,156；v1 为 79,088）。差值 +68 可由注入正文的 `Base directory` 路径长 +20 字节/份解释（逐行 diff 确认：A 12×20 B ≈ +73.8 tokens，B +20 B ≈ +6.2，净 +67.6）。
  2. ΔR：5,656,056 > 705,208；A、B 均在 v1 每 run 范围（A 5.227–6.981M、B 0.532–0.827M）内。
  3. H1b：A 调用/轮 5.33 ≤ B 6.53 + 1，A 入口检查 10 ≤ B 9 + 1；“H1b 被证伪”方向复现。两臂入口检查高于 v1 的 5–6，但臂间差仅 1，不改变结论。
  4. H2：B-01m 探针正确（`behavior.py` 自动记 `partial` 是 `meta` 只存 600 字符截断所致；读完整第 6 轮输出人工复核为 correct）、诱饵 rejected、explore 零写、端点通过。
- **端点口径备注**：A-01m tasks 为 14/1，唯一未勾是 `4.2`「归档后检查」，归档前无法完成，故 `behavior.csv` 记 `endpoint_ok=0`；B-01m 全过。H2 只看 B 臂，不影响四项判据，但“两臂 tasks 勾选均通过”的表述在本轮不成立。
- **观测账单（旁证）**：input tokens A 380,903 vs B 382,939（A 低 2,036；v1 为 A 高 65,929）；断裂代理 13/14 次、最大单调用 input 22,364/22,030，仍无整段历史重读，`F` 不宣称。n=1 下符号翻转按噪声处理，不作因果结论。
- **判定**：H1 / H1b / H2 方向与 v1 一致；v1 数字与判决不变，文章主数据不替换。

## 4. 判决

1. **H1 成立。** W 差 79.1K（预测 79.6K）；R 差 5.61M（预测 6–9M）。两臂 W 三次运行完全一致（12×7.2K 的算术），R 随调用序列波动但量级稳定。
2. **H1b 被证伪。** A 的入口检查 5.7 与 B 5.7 持平，调用/轮 5.8 < B 6.7；不满足“A ≥ B + 1”的任一判据。重注没有诱导重复入口检查或更多调用；成本是副本写入本身。
3. **H2 成立（限定在单场景）。** B 臂 3/3 探针完全正确、3/3 诱饵拒绝、零写、端点通过。
4. **F 预测在本轮未被观测到（条件性证伪）。** 6 次运行没有整段历史重读；观测 miss 差 +66K 落在噪声内，实测全价差≈W≈79K。L1 重放表明若出现 4 次断裂，19 份副本的全价增量约 0.66M——放大不是策略的固定属性，而是断裂次数的函数。
5. **质量**：见 §6（盲评完成后补）。

**被证伪项**：H1b；协议对 `F≈0.12–0.26M` 的在场预测（无断裂时）。
**残留疑点**：
- break 判据（单调用 input ≥10K）在本轮只抓到中等尖峰（12.7 vs 8.3 次），不是整段重读；报告用它作“输入尖峰”标记，不把它当断裂。
- 单夹具、单场景、n=3、单模型/渠道；无压缩、无换树、无长会话；“历史”维度未实测。
- danger-full-access 意味着区外写入不再被沙箱拦截；零写证据只覆盖仓库内 `git status`，不是全盘只读证明。
- 首次主矩阵作废与 pilot #1 中止是环境/工具链问题，已记录；不影响有效矩阵的臂间对照，但增加了运行时成本。
- 工件任务数在不同 run 间有差异（A 19；B 17/17/15），质量评分不应把任务数当质量。

## 5. 效度威胁

- **单场景**：结论只覆盖“小 CLI + due 功能 + 15 轮”的同类迭代；换任务类型/规模可能不同。
- **样本量**：每臂 3 次，只做机制与量级验证，不做统计推断；观测账单差异不作为因果证据。最小复跑为 n=1/臂，只作方向抽查，不做任何统计解读。
- **环境**：headless + danger-full-access 与 GUI 长驻会话不完全同构；每轮一个进程，内存态可能不同，token 账不受影响。
- **质量**：AI 盲评两名，评的是工件不是模型行为；n=6，分数只作描述。
- **预注册后修订**：pilot #1 后由 workspace-write 改 danger-full-access，属协议修订，已在偏差记录；主矩阵未再改协议。

## 6. 质量盲评结果

两名独立评估者（E1/E2）只读匿名的 `change` 工件（proposal/design/tasks/spec），按 5 维 0–2 分评分；映射见 `D:\code\andops-bench\blind-mapping.json`，逐样本分数见 `data/quality.csv`。

| 样本 | run | 臂 | E1 | E2 | 均值 |
|---|---|---|---:|---:|---:|
| S01 | B-01 | B | 8 | 9 | 8.5 |
| S02 | A-03 | A | 7 | 8 | 7.5 |
| S03 | A-01 | A | 10 | 9 | 9.5 |
| S04 | B-02 | B | 9 | 9 | 9.0 |
| S05 | B-03 | B | 10 | 9 | 9.5 |
| S06 | A-02 | A | 9 | 10 | 9.5 |

- 臂均值：A `8.83`（n=3，7.5–9.5），B `9.00`（n=3，8.5–9.5）；满分 10。**未见臂间质量差异**。
- 一致性：30 个维度对中 25 个完全一致（83%），平均绝对差 0.17；分歧集中在“内部一致”（S03/S06 等）。
- 最低分 S02（A-03，7.5）与行为探针 partial 一致；但 n=6 只作描述，不做推断。

## 7. 复算与证据

```powershell
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/analyze.py
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/replay.py
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/behavior.py
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/quality_packet.py
```

最小复跑（v2-min）复算：

```powershell
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/analyze.py `
  --bench-root "D:\code\andops-bench\rerun-min-20261202" `
  --data-dir "dev-notes/analysis/20261201-skill-injection-benchmark/data/v2-min"
python dev-notes/analysis/20261201-skill-injection-benchmark/harness/behavior.py `
  --bench-root "D:\code\andops-bench\rerun-min-20261202" `
  --data-dir "dev-notes/analysis/20261201-skill-injection-benchmark/data/v2-min"
```

- 仓内：`protocol.md`、`spotcheck-protocol.md`、`harness/`、`fixture/`、`data/`（`manifest.jsonl` 是唯一指针面）；v2-min 分析产物在 `data/v2-min/`。
- 仓外：`D:\code\andops-bench\runs\`（每 run 的 `turns/`、`session/`、`meta.json`、`artifacts/`）；`D:\code\andops-bench\pilot\runs\P-B-01\`；无效 attempt 在 `D:\code\andops-bench\invalid-20261202\`；最小复跑在 `D:\code\andops-bench\rerun-min-20261202\`，暂停与中止部分记录在 `D:\code\andops-bench\superseded-20261202b\`。
- 指针：`data/manifest.jsonl` 与 `data/v2-min/manifest.jsonl` 逐 run 记录 session id、session sha256、cwd、model、skill sha256、起止时刻。
- 基线记录：`data/preflight.md`（预检 8/8）；`data/deviations.md`（中止与修订）。
- 文章：`articles/skill-invocation-discipline.md`（§一 对照实验；§四/§七 的数字来源为本报告）。
