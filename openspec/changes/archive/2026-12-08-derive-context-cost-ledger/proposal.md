# Proposal

## Why

台账 D-44：优化无锚点，每次评估都重付人工；现有材料无法回答「该控调用 / 缩历史 / 瘦内容」中的哪一项在账单上真正可测。`dev-notes/analysis/20261130-token-cost-anatomy/README.md` 已给出一次会话的 V0 快照与指标口径，但复算靠手抄 Python 片段、跨会话去重靠人工判断，且该快照源 `b04e8bb3` 已不在宿主（2026-12-05 复核本仓会话目录为 7 个 top-level + 70 个子会话，无该 id），旧数字只能引用、不能复算。同批 D-46 的 skill 命中面同样要读这份会话日志，若各自复制一套 zstd 读取逻辑，口径会分叉。

本变更只做**只读派生**：把 DSH 会话日志变成可复算的上下文成本账，并落一版 V0 基线与指标口径。不承诺省当前 token，只承诺可测量。

## What Changes

- 新增只读日志读取器 `skills/_shared/dsh_session_log.py`：流式解码 `session.v*.jsonl.zstd`（多帧），产出会话元数据（id / parentSession / origin / isSeeded / createdAt）与逐行事件；不承载任何指标语义。
- 新增只读派生 CLI `skills/_shared/context_cost_ledger.py`：从当前项目会话目录派生每轮 / 每动作（step）/ 每会话的 token 三列（`output` / `input` / `cacheRead`）、调用数、上下文 / 次、miss 占比、新注入字节；支持 `--session` 过滤、`--out` 落盘与 `--verify` 复算校验。
- 去重口径：跨会话按事件身份（assistant message id / user message id / tool call id）计数一次，区分 native 与 inherited（fork / seeded 副本）；子会话按 `parentSession` 形成根会话 rollup（native 仍归子会话），复制量单独留痕。
- 账落盘：`--out` 写 canonical JSON（含 `sources[]` 的 size / mtime / sha256、parser 与 decoder 版本、canonical digest）；`--verify` 判定 verified / mismatch / unavailable（append-only 增长单列 drift），保证「同 cutoff → 同输出」。
- 落 V0 产出：`dev-notes/analysis/20261205-context-cost-ledger/report.md`（V0 基线、指标口径、复算命令、不可复算项）与同目录 `ledger.json`。
- 不改 `skills/_shared/iteration_metrics.py`（迭代效率专用，保持单一职责）；不改任何 skill 的行为契约、CLI、部署面；不新增遥测、不读网络、不写宿主会话日志。
- 与 D-46 共用边界：D-46 复用 `dsh_session_log.py` 读取与身份键，做 skill 命中 / 载体 / change / 台账吞吐指标；本变更不实现 D-46 的任何指标。

## Capabilities

### New Capabilities

- 无 spec 变更（skip_specs: true）。行为落点：`skills/_shared/dsh_session_log.py`（只读会话日志读取面）、`skills/_shared/context_cost_ledger.py`（成本账派生与复算校验）、`dev-notes/analysis/20261205-context-cost-ledger/report.md`（V0 基线与指标口径）。本仓不设 `openspec/specs/`，不产出 spec delta。

### Modified Capabilities

- 无。

## Impact

- 新增：2 个只读脚本、对应 `skills/_shared/tests/` 用例、`.dsh/skills/_shared/` 镜像副本、1 份分析报告与 1 份 ledger JSON。
- 不修改：`skills/_shared/iteration_metrics.py`、任何 `aind-*` skill 的 `SKILL.md` / `references/`、`cli/`、`deploy/`、产品行为与运行时裁决。
- 依赖面：Python 3.12 + `zstandard`（宿主自带 0.25.0）；Python 3.14 可走 stdlib `compression.zstd`。两者都不可用时显式报错，不静默跳过。
- 隐私面：账只落计数、字节、会话 id、路径与哈希，不落消息文本、工具输出正文、会话标题。
- 已知边界：旧快照会话已消失，V0 基线以本次实现时点的全量快照为准；报告须标注「旧 125.2M 不可复算」。
