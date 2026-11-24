# 迭代测试计划：skill-contract-alignment

- 批次：2026.11.23

## 覆盖取舍

- 改动 = 随包契约文本（md）+ 守卫 docstring / 文案（py，零行为）：既有 I6a-I6d 断言即回归面（28 份 SKILL.md 全绿证明行为未变），无新测试对象；取证走确定性面（四 checker rc=0 + grep 残留零命中）。分层测试无对象可测，全部 `not_needed`。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "守卫仅改 docstring 与文案，_flag_in_parsing_section / _binding_ok 等断言逻辑零改动，既有 I6a-I6d 全绿即回归证据"
  - layer: systest
    stance: not_needed
    reason: "改动为契约文本与守卫文案，无新集成路径；I6a-I6d 全树绿已覆盖系统内一致性"
  - layer: e2e
    stance: not_needed
    reason: "零程序行为改动，端到端部署验证无对象；仓库为零工作负载形态"
```

## 通过标准

- R-1 / R-3：契约 grep——判据正文（「add_argument(`、「case "$1"`）零残留；表头为「预期判定（由 norms §三派生）」且 6 行样例不动。
- R-2：守卫 grep——契约不再被称为「权威」；`check_skill_contracts.py` 28 份全绿（行为未变）。
- R-4：验证报告四行对照齐全（登记问题 × 现实 × 证据指针，锚 `e9b825a6`）；`check_norms.py` / `check_issue_ledger.py` / `check_demand_backlog.py` rc=0，输出留档 `test-reports/`。
- `openspec validate` 本 change 通过（skip_specs 已声明）。
