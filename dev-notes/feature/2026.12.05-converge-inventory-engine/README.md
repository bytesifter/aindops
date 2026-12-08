# 迭代：converge-inventory-engine（2026.12.05）

盘点引擎与度量批：一个迭代承载 10 个 change——盘点引擎的目标机点位与归属判定（`fix-target-face-probe-path` / `fix-worktree-session-attribution`）、目标机根收敛（`unify-andops-home-root`）、体积与输出接口（`volume-runs-budget-trim` / `relocate-runs-volume` / `summarize-engine-output`）、观测面派生（`derive-loop-ops-metrics` / `derive-context-cost-ledger`）、看板收敛（`converge-audit-value-board`）、机器样本能力（`stale-sample-machine-capability`）。

- 本迭代树（`feature/converge-inventory-engine`）承载上述 10 个 change，逐名见页脚 `**change 清单**`。
- 台账承接：10 条登记项由 `aind-workitem-dispatch` 于 2026-12-05 锁定（提交 `f083105f`…`aeb6d38b`；F-142 于 2026-12-06 补锁，提交 `4ecf458c`），派发报告 `dev-notes/analysis/20261205-dispatch-converge-inventory-engine/report.md`（F-142 为同批补充派发）。
- 实施顺序建议：`unify-andops-home-root` → `fix-target-face-probe-path` → `fix-worktree-session-attribution` → `summarize-engine-output` → `volume-runs-budget-trim` → `relocate-runs-volume` → `derive-context-cost-ledger` → `derive-loop-ops-metrics` → `converge-audit-value-board` → `stale-sample-machine-capability`（D-47 先定根、F-187 后修点位；D-44 先交付 `dsh_session_log.py`，D-46 只消费；`volume_runs` 两 change 按存量 / 增量串行，F-137 先、F-142 后；同文件 `volume_report.py` 由 summarize 先落信封）。
- 证据寻址默认落本目录 `test-reports/`，由 `aind-feature-qualify` 产出。

**批次**：2026.12.05
**change 清单**：fix-target-face-probe-path，fix-worktree-session-attribution，unify-andops-home-root，volume-runs-budget-trim，relocate-runs-volume，derive-loop-ops-metrics，summarize-engine-output，derive-context-cost-ledger，converge-audit-value-board，stale-sample-machine-capability
**内容面**：mixed

**最后更新**：2026-12-06
**版本**：0.2
