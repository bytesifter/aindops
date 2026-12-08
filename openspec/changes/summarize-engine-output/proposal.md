# Proposal

## Why

AndOps 自有引擎默认把全量结果整包写到 stdout：本轮核实（2026-12-05，本工作树）`worktree_inventory.py` 全量输出约 18.1KB/次、`ledger.py query` 在本仓当前开放集约 21.8KB/次、`volume_report.py` 约 0.8KB/次；对象数增长时盘点输出继续线性放大。F-185 的计量事实是分析时点快照 session `b04e8bb3` 按 callId join：引擎 57 次调用 133.6KB，占工具输出 15%（全字段口径 881KB；content 文本口径 701KB），而模型多数只需要 count / top-N（分析报告 `dev-notes/analysis/20261130-token-cost-anatomy/README.md` §4）。台账行引用的 `skills/_shared/worktree_inventory.py:1343-1345` 为旧时点行号，本轮核实现行全量输出在 `:1980-1983`、分片索引摘要构造在 `:1914-1921`。

当前接口没有摘要层，人工阅读与下游报告派生都要先吞全量再筛选；这是产品接口缺陷，不是评测行为。

## What Changes

- **默认摘要**：`worktree_inventory.py` / `ledger.py query` / `volume_report.py` 在未显式要求全量时输出摘要 JSON（统一信封 `schema` / `engine` / `as_of` + 计数 / 路径 / 状态 / 有界 top-N），不再把全量整包灌入上下文。
- **显式全量**：`worktree_inventory.py` 的 `--json` 保持现行全量 stdout 逐字节不变（兼容锁），新增 `--full` 作为语义化全量开关；`ledger.py query` 新增 `--full`；`volume_report.py` 输出本身即四计数摘要，保持 `sections` / `any_over` 原值。
- **落盘逃生口**：三引擎新增 `--out <file>`，把全量 JSON 原子写入文件，stdout 只回摘要 + `detail_path`；`worktree_inventory.py` 既有 `--output-dir` 分片形态不变。
- **摘要键面**：保留下游所需键——计数（各面对象数 / 分类 / 状态分布）、路径（`master_dir` / `root` / `detail_path`）、状态（`data_plane` / `source_reasons` / `*_source` / `filter` / `over`）、时序锚（`as_of`）；[禁止] 把未观测的 `null` 折叠成 0。
- **BREAKING（仅无显式全量开关的旧调用）**：旧调用若不传 `--json` / `--full` / `--out`，将收到摘要；需要全量的调用方改用 `--full`（或既有的 `--json`）。

## Capabilities

无 spec 变更（`skip_specs: true`）。本仓 `openspec/` 不设 `specs/`（`AGENTS.md` §六.9）；本 change 只改引擎对外 stdout 接口形态，不产生能力级 requirement 增量。

行为落点：

- `skills/_shared/worktree_inventory.py`：`main()` 输出分支（现行 `:1972-1983`）与新增摘要构造；`--output-dir` 分片输出（`:1893-1921`）不变。
- `skills/_shared/scripts/ledger/ledger.py`：`query` 输出分支（现行 `:1957-1967`）。
- `skills/_shared/scripts/volume_report.py`：`main()`（现行 `:103-107`）。
- 接口口径同轮同步：`norms/core/inventory-contract.md` 的输出形态条款按 2026-12-06 裁决更新（默认摘要 / `--json` 全量 / `--full` / `--out`）；`ledger-contract.md` 不描述 `query` 输出，不动；不新增 spec。

## Impact

- `skills/_shared/worktree_inventory.py`、`.dsh/skills/_shared/worktree_inventory.py`：默认摘要、`--full`、`--out`、`--top`；`--json` 与 `--output-dir` 行为保持。
- `skills/_shared/scripts/ledger/ledger.py`、`.dsh/skills/_shared/scripts/ledger/ledger.py`：`query` 默认摘要、`--full`、`--out`、`--top`、过滤条件回显；`stats` 不动（D-46 后续扩展）。
- `skills/_shared/scripts/volume_report.py`、`.dsh/skills/_shared/scripts/volume_report.py`：统一信封 + `--out`；四计数 `sections` 与 `any_over` 原值不变。
- `norms/core/inventory-contract.md`（输出形态条款）、`skills/_shared/references/inventory-contract.md`（生成快照）、`.dsh/skills/_shared/references/inventory-contract.md`（镜像）：同轮同步摘要信封 / `--json` 全量 / `--full` / `--out`，版本升。
- 下游只读消费面：`aind-worktree-audit`（`--json` 全量不变）、`worktree_gate.py` / `worktree_classify.py`（全量文件入参不变）、`aind-env-tidy` / `aind-env-inspect` 自跑、治理报告「体积预算」小节（四计数原值）。
- 未来消费面：D-44（`derive-context-cost-ledger`）用 `schema` / `engine` / `as_of` 区分旧全量与摘要，并保留 `volume_report` 的 `bytes` / `files` 原值；D-46（`derive-loop-ops-metrics`）的盘点取数固定 `worktree_inventory.py --json` 全量，摘要层只作人读面，不改为其取数源。
- 不做：不改消费方 SKILL.md（`--json` 兼容已够）、不改测试文件、不新增 specs；`norms/core/ledger-contract.md` 不描述 `query` 输出，本轮不动。
