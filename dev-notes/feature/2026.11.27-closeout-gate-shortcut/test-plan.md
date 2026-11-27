# 迭代测试计划：closeout-gate-shortcut

- 分支：feature/closeout-gate-shortcut
- 批次：2026.11.27

## 覆盖取舍

- 本轮改动集中在**门禁引擎**（`worktree_merge_check.py` +470 行）与其判据消费面（core 契约、两侧标准、报告模板），行为正确性主要由**单元层**承载：`test_worktree_merge_check.py` 新增 371 行用例覆盖四态判定、T2 短路三类条件、指纹承继四态、资格三结局与散落件接线；`test_check_stray_files.py` 覆盖判据接口。
- **系统内层**（systest）承载「门禁作为整体是否仍可用」：既有检查器套件与入口契约在改判定器后必须整体回归，单测通过不代表检查器链仍绿。
- **端到端层**（e2e）承载部署域动词演练；本轮未改 `deploy/`，e2e 是否为「验证成本 x 风险」上划算的层，留待确认（见分层表态）。
- 静态检查 `shell-syntax`（`deploy/project.yaml` 已声明）覆盖新增 / 改动的 shell 面。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "门禁引擎 +470 行与新增 371 行用例；单元层直接承载 R-1 至 R-7 的行为正确性"
  - layer: systest
    stance: needed
    reason: "改判定器后检查器链与入口契约须整体回归（单测通过不等于检查器链仍绿）"
  - layer: e2e
    stance: needed
    reason: "人裁三层全 needed：改动影响门禁全局，按最完整证据面取证"
```

## 通过标准

- **unit**（覆盖 R-1 / R-2 / R-3 / R-4 / R-5 / R-6 / R-7）：`test --layer unit` 对 `deploy/project.yaml` 声明的两个被测单位（`andops` / `cli`）全 pass，`invalid_skips = 0`；`checks/shell-syntax` 证据 rc = 0。
- **systest**（覆盖 R-1 / R-2：判定器整体可用）：`test --layer systest --app andops` pass，`invalid_skips = 0`；六个检查器（`check_norms` / `check_skill_contracts` / `check_skill_copy_sync` / `check_core_snapshot` / `check_report_schema` / `check_issue_ledger`）逐个 exit 0。
- **e2e**（覆盖 R-1：部署域未回归）：`test --layer e2e --env test` pass；证据含 `summary.json` 与 `report.md`。
