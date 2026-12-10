# Tasks

## 1. 三件套判据明确（F-199 / F-200）

- [x] 1.1 实现：`AGENTS-docs.md` §1.8「齐备」条定义「逐项引用」（每项 `R-<n>` 单独出现；`R-1…R-8` 区间只作说明、不替代逐项）
- [x] 1.2 实现：同条定义 `not_needed` 确认人格式（优先姓名，无姓名写「会话用户」+ 日期）
- [x] 1.3 实现：模板 `skills/_shared/templates/dev-notes/test-plan.md` 表态段说明同步确认人格式
- [x] 1.4 实现：明写「存量迭代不追溯」——两个历史迭代 plan 不回改，偏差记本 change 验收说明

## 2. 回归与文档影响

- [x] 2.1 回归：`check_norms.py .` 0 error / 12 warning（未新增）；`.dsh` 镜像同步
- [x] 2.2 文档影响分析：改动在 `norms/core/AGENTS-docs.md` 与共享模板；`docs/` 无对应文档；无 checker 实现改动
