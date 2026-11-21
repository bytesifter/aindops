# Tasks

## 1. 引擎历史层过滤

- [x] 1.1 `worktree_branch_changes.py` 分组出口落历史层过滤（D1/D2：merge 日期格式目录名 + README「考古还原」声明双条件；命中从迭代集移除）；验证：单测覆盖「考古目录排除 / 活跃目录保留 / merge 格式无声明保留并记 finding」三形态
- [x] 1.2 判定输出增 `excluded_iterations`（D3：dir + reason=legacy-archaeology）+ 引擎 docstring 补判据指针（`AGENTS-docs.md` §1.8）；验证：单测断言 excluded 字段与输出结构契约不变

## 2. 回归与解锁验证

- [x] 2.1 现场 fixture 回归：`2026-10-24-*` / `2026-11-07-*`（排除）、`2026.11.20-ledger-systemization`（保留全判）；验证：`worktree_merge_check.py --dir . --ref HEAD` 的 docs_triad reasons 考古层项归零、excluded_iterations 含两目录、本迭代三件套仍全判
- [x] 2.2 全链回归：`test_worktree_branch_changes.py` / `test_worktree_merge_check.py` / `test_worktree_classify.py` 既有用例零回归 + 两本台账 checker + `check_skill_contracts.py` 全绿；验证：命令序列 rc=0 留痕

## Workflow follow-up

- 本 change 在 `feature/ledger-systemization` 树内实施（当前分支已携带三 change，同树增补）——迭代页脚 `**change 清单**` 增补本 change。
- 合入后 `ledger-systemization` 与 `reclaim-and-fingerprint-scope` 两分支 merge 本 change 提交，docs_triad reasons 归零后回 admit。
