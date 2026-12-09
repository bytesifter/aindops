# Tasks

## 1. 改措辞

- [x] 1.1 `norms/flow/AGENTS-priority.md` §一（`:15`）「取数上限」改为「取数提示位」；验证：与 `:22`、`:101`、`agents-defaults.yaml:406` 用词一致，句式为「数值的唯一落点」原句不变

## 2. 校验

- [x] 2.1 全仓 grep「取数上限」；验证：0 命中
- [x] 2.2 核对 `pick_n` 消费点（预期仅 `dispatch-plan` 的全量输出）；验证：无截断实现与之相悖；如有则记入报告不入本 change
- [x] 2.3 跑 `check_norms.py`；验证：rc=0，advisory 数与 master 基线同数
