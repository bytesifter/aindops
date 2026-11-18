# 迭代：workitem-ledger-closure（台账派发闭环与落库义务）

## 范围

- 页脚清单声明两条 change，共用本迭代目录与三件套：
  - `add-workitem-dispatch`：`and-workitem-ledger` 增 `dispatch` 流程 mode（取数 → 人确认 → 锁定 → 落库 → 建树 → 迁入）+ `ledger.py` 机械核心 + checker 承接断言与存量迁移 + 文档面同步；
  - `commit-ledger-writes`：`register` / `grade` / `close` 增落库义务（独立提交 / 幂等 / 并发防线），committer = skill。

## 说明

- 迭代与 worktree / 分支不绑定：change 由页脚清单声明，分支名只作执行场地。
- 证据寻址默认落本目录 `test-reports/`。
- 立项裁决留痕：select 并入 dispatch 单 mode、锁定先于建树、提交义务挂 mode 末尾（均为用户裁决 2026-11-18，见两 change 的 design.md）。

**批次**：2026.11.18
**change 清单**：add-workitem-dispatch, commit-ledger-writes
**内容面**：code
**分支**：feature/workitem-ledger-closure

**最后更新**：2026-11-18
**版本**：0.1
