# 迭代测试计划：closeout-gate-consistency

- 分支：feature/closeout-gate-consistency
- 批次：2026.11.25

## 覆盖取舍

- 主证据面是 unit：本轮改动全部集中在准出 / 准入判定器与标准文本——`worktree_merge_check.py`、`worktree_branch_changes.py`、`dev_notes_layout.py`、`check_norms.py` 与对应单测直接覆盖 R-1 / R-3 / R-4 / R-5。
- systest：声明面 `deploy/project.yaml` 的 `test_units` 为 andops（unit + systest）与 cli（unit）；本轮未改 deploy 域与 cli 运行时，系统内 shell 套件（`deploy/tests`、`skills/*/tests`）无对象。
- e2e：部署域全动词演练；本轮未触部署路径与运行时，无用户可见面。
- 静态检查 `shell-syntax`：本轮未改 shell 脚本，但按声明面仍需产出 `checks/shell-syntax.json`。
- 待确认：unit 建议 `needed`；systest / e2e 建议 `not_needed`（理由须与声明面一致：人判「本轮无系统内 / 端到端对象」+ 确认人 + 时间）。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
  - layer: systest
    stance: needed
  - layer: e2e
    stance: needed
```

## 通过标准

- R-1：`python skills/_shared/tests/check_norms.py .` → rc=0；`python skills/_shared/tests/check_norms.py norms` → rc=2 且 findings 恰 1 条。
- R-2：门表 `^\| 1[23] \|` → 门号 12 / 13 各一条，无重号。
- R-3：`python -m pytest skills/_shared/tests/test_dev_notes_layout.py skills/_shared/tests/test_worktree_branch_changes.py -q` 全绿（含同文同集与非法分隔用例）。
- R-4：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q -k stance` 全绿（矛盾阻断 / 合法豁免 / 无声明面三态）。
- R-5：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py -q -k docs_triad` 全绿；缺件 reason 含 `/and-iteration-draft`。
- R-6：`integration-standards.md` §五 两支可检索；`norms/core/reclaim-contract.md` §三 含 `blocked-host` 两来源。
- R-7：`pytest ... -k "iteration_binding or iteration_filter"` 全绿；本迭代 `--iteration` 形态 rc=0、缺省全仓仍 rc=1（构造历史脏数据场景）。
- 全量 unit：`python -m pytest skills/_shared/tests` 全绿（本轮基线 709 passed）。
