# Tasks

## 1. 迭代 README

- [x] 1.1 新建 `dev-notes/feature/2026.11.14-define-skill-classification/README.md`：批次 `2026.11.14`；`**change 清单**：define-skill-classification, add-skill-classification-iteration`；`**内容面**：norm`；`**分支**：feature/define-skill-classification`（兼容注记）；验证：文件存在，含三项声明
- [x] 1.2 校验 README 的 change 清单与 `worktree_branch_changes` 携带集一致（W7 + meta change）；验证：两者在清单内，无孤儿 / 未声明

## 2. requirements.md

- [x] 2.1 新建 `requirements.md`，按模板骨架写：分支 / 批次 / R-1..R-4 / 优先级 / 判据摘要 / 下游承接项；验证：二级标题与模板一致，R-1..R-4 齐全
- [x] 2.2 判据必须可验收：`AGENTS-skill` 无类型表、`mode-schema` 方法句、checker 0 命中、F-40 Q2/Q4/Q5 证据；验证：每条 R 至少一条可观察判据

## 3. design.md

- [x] 3.1 新建 `design.md`，按模板骨架写：背景与约束 / D1..D7 / 关键取舍 / 下游承接项；验证：二级标题与模板一致
- [x] 3.2 D1..D7 覆盖：载体/包/mode、两类型、capability 方法、删 skill 级表、checker、W3/W4/W6 follow-up、F-40 + D-06 边界；验证：7 条决策均有理由 / 备选

## 4. test-plan.md

- [x] 4.1 新建 `test-plan.md`，按模板骨架写：覆盖取舍 / `test-stances`（unit needed；systest / e2e not_needed）/ 通过标准；验证：`test-stances` fence 合法，三层表态齐全
- [x] 4.2 test-plan 引用 `R-1..R-4`；验证：`cross_refs` 不 broken
- [x] 4.3 通过标准写清：unit 由入口 `test --layer unit` 取证；static `shell-syntax` 需 evidence；验证：每层可判定标准存在

## 5. 机械验证

- [x] 5.1 跑 `python skills/_shared/worktree_merge_check.py --dir . --iteration 2026.11.14-define-skill-classification --change add-skill-classification-iteration`：确认 `docs_triad=ok`、`iteration_binding=ok`；证据缺失仍报属预期（未 qualify）；验证：两字段 ok
- [x] 5.2 跑 `openspec validate add-skill-classification-iteration`：valid；验证：rc=0
- [x] 5.3 确认未执行 qualify / 未跑测试 / 未部署 / 未推送；验证：无 `test-reports/`、无 push；git status 含四文件、meta change 与 W7 已实现改动（预期）

## 6. 提交与交接

- [x] 6.1 `git add` 四文件 + meta change；`git commit` 主题化；验证：提交含 `dev-notes/feature/2026.11.14-define-skill-classification/**` 与 `openspec/changes/add-skill-classification-iteration/**`
- [x] 6.2 交接：W7 下次 `and-feature-qualify` 前先确认两位 change 均 complete；验证：`worktree_branch_changes` 显示两者 complete

## Workflow follow-up

- 本 change **不执行** `/and-feature-qualify`；不跑 unit / systest / e2e / 部署 / 静态检查；不 push。
- W7 重跑 qualify 时，test-plan 的 unit `needed` 会要求 target 101 的 unit 证据 + `checks/shell-syntax.json`；本 change 不提前造证据。
- 若评审改 `norm` → `mixed` 或 `unit needed` → 全 `not_needed`，改 README / test-plan 后重跑 docs_triad；不改 W7 代码。
