# Tasks

## 1. 目标机 stash 取数

- [ ] 1.1 编写测试：`skills/_shared/tests/test_worktree_inventory.py` 增用例——目标机面板返回 3 条 stash 时断言行集含 `machine` 与 `source = target`、按 `machine` → `ref` 稳定排序；ssh 失败时断言 `stashes_source.target = unobserved:<reason>` 且本地侧结果不丢。验证：实现前红、实现后绿。
- [ ] 1.2 实现代码：`worktree_inventory.py` 增目标机 stash 脚本（`stash list` + `rev-list --objects --all` + 逐条 `show`，marker 分段）与解析函数；`fetch_stashes` 双源合并、`stashes_source` 改对象形态。验证：本机输出 JSON 含两源；既有本地用例不回归。

## 2. 可还原判据投影

- [ ] 2.1 编写测试：断言 `restorable` 三态——全部文件可达 = `true`、含不可达 = `false` + `unreachable[]`、`rev-list` 失败 = `undecidable:<reason>`（不得当 `true`）。验证：三态用例齐全。
- [ ] 2.2 实现代码：远端可达集与逐文件 `rev-parse` 判定落地，`undecidable` 记因。验证：与本地同构（同一函数路径），判据正文仅指针引用 `safety-redlines.md` §三。

## 3. 契约与报告同步

- [ ] 3.1 文档：`skills/_shared/references/inventory-contract.md` 的 `stashes` 字段补 `machine` / `source` 与两源记因；`skills/_shared/templates/governance-report.md` 的 stash 小节改按源分列。验证：字段名与实现 grep 对拍一致。
- [ ] 3.2 测试：对目标机 101 实跑一次盘点，确认 3 条 pre-ff 快照 stash 进入 `stashes` 且 `machine` 正确，结果落 `test-reports/`。验证：目标机 `git -C <bare> log -g stash` 条数与输出一致。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
