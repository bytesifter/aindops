# 迭代：closeout-report-conformance（2026.12.09）

收口报告与证据面合规：让「报告体例与数字」可机械复核（F-45 / F-06 / F-166），让「层证据根与计划通过标准」互相锚定（F-167 / F-168）。同批 F-170 已由归档 change 完整交付，本迭代只做复核销账、不重做。

- 派发：`aind-workitem-dispatch` 于 2026-12-09 锁定 6 行（F-45 / F-06 / F-166 / F-167 / F-168 / F-170），台账提交已推送 `origin/master`；其中 F-166 / F-167 / F-168 按人裁并入本迭代（承接 = 本迭代三段，不建新树）。
- 本迭代两 change：`closeout-report-conformance`（报告面：F-45 / F-06 / F-166 + 步骤 10 命令口径）、`bind-evidence-root-to-plan`（证据面：F-167 / F-168 + 既有红前置修复）。
- **F-170 复核销账**：`openspec/changes/archive/2026-11-28-diagnose-cli-runner-spawn-flaky` 已归档且任务全勾，交付在 master（`deploy.sh` 的 unit/cli `--test-concurrency` 接线、`cli/test/helpers.mjs` 的 `signal/killed/durationMs` 诊断、`norms/agents-defaults.yaml` 的 `job_cpu_request` / `job_mem_request`）；本迭代不重做，准出报告「实施发现 + 去向」记一行交 admit 关闭。
- 证据寻址默认落本目录 `test-reports/`；三件套按 `skills/_shared/templates/dev-notes/` 起草（2026-12-09）。

**批次**：2026.12.09
**change 清单**：closeout-report-conformance, bind-evidence-root-to-plan
**内容面**：mixed

**最后更新**：2026-12-09
**版本**：0.1
