# 迭代测试计划：align-declaration-surface

- 分支：feature/align-declaration-surface
- 批次：2026.11.27

## 覆盖取舍

- 本轮覆盖 R-1..R-5：R-1 / R-2 由 systest 的检查器与 `openspec context` 读面判定；R-3 由检索类判定（systest）；R-4 / R-5 由 unit（新守卫夹具）+ systest（七检查器）判定。
- 本轮改动落在三类面：规范正文与取值面（`norms/`）、项目 context（`openspec/config.yaml`）、引擎检查器与准出标准（`skills/`）。前两类由检查器与单元测试可判定，故 unit 与 systest 为义务层（声明面 `deploy/project.yaml` 的 `test_units` 给 `andops` 声明 unit + systest，`cli` 声明 unit）。
- e2e 按人判执行：承担部署域全动词可执行性回归，验证声明面改动未扰动环境链。
- 环境层按 `.dsh/andops.yaml` 的 `env: "auto"` 走部署链（build / up），这是门禁必跑步骤。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "声明面 deploy/project.yaml 的 test_units 给 andops 与 cli 均声明 unit；本轮改动引擎检查器（新增 check_bom_free + 夹具）与准出标准，单测承接判据"
  - layer: systest
    stance: needed
    reason: "声明面给 andops 声明 systest；判定面 = 七检查器逐个 exit 0 + 三个 change 的 openspec validate，本轮新增第 14 门需同层证据"
  - layer: e2e
    stance: needed
    reason: "人判：维护者于 2026-11-27 裁决全层执行；e2e 承担部署域全动词可执行性回归（build → up → check → smoke → recycle → entry-contract），验证声明面改动未扰动环境链"
```

## 通过标准

- unit：`test --layer unit` 两被测单位（`andops` / `cli`）全绿，证据落 `test-reports/latest/unit/<单位>/`（`summary.json` + `report.md`），代码指纹与当前树一致
- systest：七个检查器逐个 exit 0（`check_norms` / `check_norm_map` / `check_core_snapshot` / `check_skill_contracts` / `check_docs` / `check_skill_copy_sync` / `check_bom_free`）+ 三个 change `openspec validate` 全 valid
- e2e（若表态为 `needed`）：经入口 `test --layer e2e` 执行部署域全动词演练，证据落 `test-reports/latest/e2e/`

**最后更新**：2026-11-27
**版本**：0.1
