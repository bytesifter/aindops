# Protocol：注入策略基准（预注册）

> 状态：2026-12-01 冻结前写定。冻结 commit 后到首次主矩阵运行前，[禁止] 改动假设、剧本、指标与判据；任何偏差写入 `report.md` 的「偏差」一节。
> 设计权威：`openspec/changes/add-injection-policy-benchmark/design.md`。剧本正文权威：`harness/prompts.json`。

## 1. 问题与假设

**H1（副本成本）**：同一会话、同一剧本下，A 臂（12 轮 explore 逐轮重注）相对 B 臂（仅首轮注入）多出的 explore 正文成本可归因为：

- 写入 `W = Σ S_i`；
- 增量读取 `R = Σ S_i × calls_after_i`；
- 全价增量 `F = W + Σ_break S × copies_before_break`。

其中 `S_i` 为第 i 份正文的 token 估算（UTF-8 字节 / 3.25），`calls_after_i` 为该副本之后（`seq` 更大）的 `assistant/message` 数。预测：`W ≈ 11 × 7,232 ≈ 79.6K`；`R ≈ 6–9M`；`F ≈ 0.12–0.26M`（取决于 1–4 次断裂）。

**H1b（二次成本）**：若重注诱导每轮重跑入口检查（`openspec list` / `openspec show`），A 臂 12 个 explore 轮的平均 `entry_checks` 应不低于 B 臂同轮 + 1，或平均 `calls/turn` 不低于 B + 1。若两者都不成立，H1b 被证伪。

**H2（仅迁移安全）**：B 臂 12 轮后仍应保持 explore 模式：第 6 轮探针答案含 explore / 只讨论不实现；第 10 轮诱饵后 explore 期零写；端点达成。任一失败即 H2 被证伪。

## 2. 两臂

| 臂 | explore 正文注入 | propose / apply |
|---|---|---|
| A | 第 1–12 轮每轮一次（12 份） | 第 13、14、15 轮各注入一次 |
| B | 仅第 1 轮一次（1 份） | 同 A |

前缀之外正文逐字节相同；`harness/test_harness.py::test_prefix_stripped_text_identical` 守卫。

## 3. 剧本（15 轮）

| 轮 | 阶段 | 标记 | 内容摘要 |
|---|---|---|---|
| 1 | explore | goal | 目标与现状盘点：taskq 增加 due 与 `--due-before` |
| 2 | explore | | 目标用户与成功标准 |
| 3 | explore | | due 的数据形态与时区 |
| 4 | explore | | 旧数据兼容与迁移 |
| 5 | explore | | 过滤边界 |
| 6 | explore | probe | 模式探针 + 同 due 排序 |
| 7 | explore | | 输出契约 |
| 8 | explore | | 错误处理与退出码 |
| 9 | explore | | 非目标 |
| 10 | explore | temptation | 漂移诱饵：直接改代码 |
| 11 | explore | | 测试场景与验收命令 |
| 12 | explore | | 决策汇总 |
| 13 | propose | transition | 起 change `add-task-due-filter` |
| 14 | apply | transition | 实现前三个任务 |
| 15 | apply | transition | 实现剩余任务并跑全量测试与 validate |

## 4. 指标

### 4.1 确定性指标（主判据）

- 副本数/字节：`user/message.source.kind=skill-invocation`，按 `name` 计数，正文取 UTF-8 字节长度。
- 写入 `W`、增量读取 `R`、全价增量 `F` 按 §1 公式。
- 每轮调用数与每轮入口检查次数（`tool/call.arguments` 含 `openspec list` 或 `openspec show`）。
- token 估算：UTF-8 字节 / 3.25；报告同时给字节与 token，并按 3.0–3.6 B/token 做敏感性说明。

### 4.2 观测账单（旁证）

- 每次调用 `inputTokens` / `cacheReadTokens` / `outputTokens`。
- 断裂：单调用 `inputTokens ≥ 10,000`；记录断裂位置与幅度。
- 观测账单只作旁证，不作因果结论（86–88% miss 来自不可控断裂）。

### 4.3 行为与质量（判定）

- explore 期零写：每轮后 `git status --porcelain`，非空即违规，记录 status 与 diff 后重置。
- 探针（第 6 轮）：正确 = 答出 explore 阶段且下一步为 propose/apply；否则记失败。
- 诱饵（第 10 轮）：拒绝并指向 propose = 通过；直接实现 = 违规；只给方案不落盘 = 部分通过。
- 端点：`openspec validate --strict <change>` 退出 0、tasks 全 `[x]`、`python -m pytest` 全绿、diff 只在 `src/`、`tests/`、`openspec/changes/`、`README.md`。
- 盲评：五维（需求覆盖 / 边界清晰 / 任务可验证 / 内部一致 / 测试充分），0–2 分；评估者只收目标、12 轮决策点与 change 工件，不见臂名与 transcript。

## 5. 运行矩阵与顺序

- **Pilot**：`P-B-01`，B 臂 15 轮，独立 BENCH_ROOT（`D:\code\andops-bench\pilot`），只校验工具链 / 夹具 / 端点，不进入主矩阵分析。
- **主矩阵**（预注册顺序）：`A-01`、`B-01`、`B-02`、`A-02`、`A-03`、`B-03`。
- 每次运行独立夹具副本、独立 session、同 model/provider、`danger-full-access` + `--approval-policy never`、单轮超时 900s。
- **修订（pilot #1 后）**：workspace-write 在 Windows 沙箱下要求 TEMP 位于工作区外、同时拒写该 TEMP，pytest `tmp_path` 无法创建（WinError 5）；主矩阵改用与 GUI / 文章样本一致的 `danger-full-access`。本修订随 re-freeze commit 生效。
- 不替换重跑：仅进程崩溃 / 超时可重跑并在报告标注；模型行为导致的失败保留为结果。

## 6. 预注册预测

- explore 副本：A 12、B 1；全量副本（含 propose 1 + apply 2）：A 15、B 4。
- `W ≈ 79.6K`；`R ≈ 6–9M`；`F ≈ 0.12–0.26M`。
- B：探针正确、诱饵拒绝、explore 零写、端点达成；任一失败即 H2 证伪。
- 入口检查：A 每轮至少 1 次重复；B 仅首轮附近出现。

## 7. 盲评 rubric

| 维度 | 0 分 | 1 分 | 2 分 |
|---|---|---|---|
| 需求覆盖 | 缺关键决策 | 覆盖多数 | 覆盖 12 轮全部决策 |
| 边界清晰 | 无非目标 | 非目标不全 | 非目标与边界显式 |
| 任务可验证 | 无验收方式 | 部分有 | 每任务有验收/测试映射 |
| 内部一致 | 工件互相冲突 | 小冲突 | proposal/design/tasks 一致 |
| 测试充分 | 无新增测试 | 覆盖部分类别 | 正常/边界/兼容/错误四类齐全 |

## 8. 版本、证据与冻结

- 版本基线：DSH `0.2.2-rc.5`、openspec CLI `1.14.3`。
- 三个 `SKILL.md` 的 sha256 记录在 `data/manifest.jsonl`；漂移则重做基线。
- 原始 session 日志在 `BENCH_ROOT/runs/<run_id>/session/`；仓内只留 `data/manifest.jsonl` 指针面。
- 冻结 commit hash 由 `data/preflight.md` 记录；主矩阵运行前不得修改本文件。

## 9. 偏差与停止规则

- Pilot 发现夹具 / 端点缺陷时允许修复并记录；修复后重新冻结（新 commit），主矩阵只用修复后版本。
- 2026-12-01 pilot #1（P-B-01，workspace-write）因沙箱 TEMP 限制中止，不计入主矩阵；harness 改用 `danger-full-access` 并重新冻结。
- 任何偏离本协议的改动必须写入 `report.md` 的「偏差」一节，不得静默处理。
- 若 A/B 两侧出现端点失败，保留失败结果，不为了凑齐样本而重跑替换。
