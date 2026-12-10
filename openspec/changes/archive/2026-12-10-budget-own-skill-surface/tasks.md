# Tasks

## 1. 加载面预算守卫（D-45）

- [x] 1.1 编写测试：`test_check_skill_budget.py` 覆盖存量增长 / description 增长 / 新增超限 / 基线内通过
- [x] 1.2 实现：`check_skill_budget.py`（基线棘轮 + 新增 3KB/200 字上限 + 总量）+ `skill_surface_budget.json` 初始基线
- [x] 1.3 实现：`AGENTS-skill.md` 增 §八「加载面预算」（基线棘轮 / 新增上限 / 长期目标），版本 3.5

## 2. 回归与文档影响

- [x] 2.1 回归：`check_skill_budget.py .` OK（29 个 skill）；`pytest test_check_skill_budget.py` 4 项全绿
- [x] 2.2 回归：`check_norms.py .` 0 error / 12 warning（未新增）；副本同步 0 不一致
- [x] 2.3 文档影响分析：改动在 `skills/_shared/tests/` 与 `norms/core/AGENTS-skill.md`；`docs/` 无对应文档；无代码行为改动
