# 迭代测试计划：define-skill-classification

- 分支：feature/define-skill-classification
- 批次：2026.11.14

## 覆盖取舍

- 覆盖 R-1..R-4：分类模型 / capability 方法 / description + checker / F-40 子项。
- 本轮无运行时行为、无入口部署路径变更；核心可判定面是 **unit + 静态检查**：
  - unit：checker 代码与负样例测试（`skills/_shared/tests/check_skill_contracts.py` / `test_check_skill_contracts.py`）；
  - static：`deploy/project.yaml` 声明的 `shell-syntax`（`bash -n`）；
  - systest / e2e：无运行时对象，显式 `not_needed`。
- 本 change（`add-skill-classification-iteration`）只写计划；unit / static 证据留给 W7 重跑 qualify 时生成。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: needed
    reason: "checker 代码与负样例测试是本轮的可判定面；需入口 unit 证据覆盖 R-1..R-4"
  - layer: systest
    stance: not_needed
    reason: "无运行时行为、无入口部署路径变更；systest 契约矩阵不因规范 / checker 改动而变化"
  - layer: e2e
    stance: not_needed
    reason: "e2e smoke → recycle → entry-contract 链未改；无目标环境路径变更"
```

## 通过标准

- R-1 / R-2：`check_norms.py` errors 0；`mode-schema` / `mode-system` 含方法句；`machine-manage` 5 mode 通过 checker。
- R-3：`check_skill_contracts.py` 模式 0 命中；16 个 description 无类型标签；`test_check_skill_contracts.py` 21 passed（含 4 个新负样例）。
- R-4：`AGENTS-skill.md` 无死引用 / 14 个清单；章号连续；F-40 Q2/Q4/Q5「已修」证据在 `verification.md`；F-40 仍「待修」。
- unit：经入口 `test --layer unit --app andops` / `--app cli` 取证，`summary.json` 指纹与待判树一致、0 failed。
- static：`bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` rc=0，证据落 `test-reports/latest/checks/shell-syntax.json`。
- systest / e2e：按表态豁免，不产证据义务。
