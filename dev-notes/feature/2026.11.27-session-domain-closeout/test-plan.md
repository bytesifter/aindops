# 迭代测试计划：session-domain-closeout（2026.11.27）

- 分支：feature/session-domain-closeout
- 批次：2026.11.27

## 覆盖取舍

改动面 = 契约（`_shared/references/` 四件）+ 规范（`norms/flow/` 两件）+ 两个 SKILL + 引擎断言 + 两条历史 `lifecycle.json` 表征归一，对齐 R-1..R-8。三层全跑（人裁 2026-11-27，不按 diff 收窄）：unit 承载引擎与 checker 的行为回归，systest 承载规范 / 契约一致性与六检查器回归，e2e 承载部署域动词演练（本轮未改 `deploy/`，仍按人裁跑，用于证明「合并后的主干仍可部署」）。R-1..R-4 的判据全部可机械复核，三层均可覆盖，无需另设专项。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "引擎断言与 checker 行为有改动（R-1 / R-5）；共享 pytest 是唯一能机械回归其行为的层（人裁 2026-11-27 三层全跑）"
  - layer: systest
    stance: needed
    reason: "规范与契约正文改动需一致性回归：六检查器 + openspec validate（R-2 / R-3 / R-4 / R-7 / R-8）"
  - layer: e2e
    stance: needed
    reason: "人裁三层全跑，不按「本轮未改 deploy/」收窄；用于证明合并后主干仍可 build/up/check/smoke/recycle"
```

## 通过标准

| 层 | 通过标准（先于取证锁定） |
|---|---|
| unit | 共享 pytest 全绿（`unit/andops`），含本迭代新增用例：B 表 executor 一致性 2 例、`blocked-shell` 三态 3 例；`summary.json` status=pass 且代码指纹与 HEAD 一致 |
| systest | 正交 shell 套件全绿（`systest/andops`）；六检查器逐个 exit 0（`check_norms` / `check_skill_copy_sync` / `check_lifecycle_object_list` / `check_host_boundary_rows` / `check_issue_ledger` / `check_demand_backlog`）并绑代码指纹，结果另落 `test-reports/closeout-assertions.md`；`openspec validate` 三个 change 全 valid |
| e2e | 入口部署域全动词演练按序成功：`build` → `up` → `check` → `smoke` → `recycle`×2 → `entry-contract`；证据带 timing 与原始日志 |

> 补课留痕（F-167 已知缺口）：本计划的通过标准写作时点晚于实现，且 systest 层实际产出是正交套件而非「六检查器逐个结果」；为避免重复 F-167 的「计划-证据断裂」，上表把六检查器的结果显式指向 `closeout-assertions.md` 并要求绑指纹。
