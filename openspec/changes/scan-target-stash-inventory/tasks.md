# Tasks

## 1. 目标机 stash 取数

- [x] 1.1 编写测试：`skills/_shared/tests/test_worktree_inventory.py` 增用例——目标机面板返回 3 条 stash 时断言行集含 `machine` 与 `source = target`、按 `machine` → `ref` 稳定排序；ssh 失败时断言 `stashes_source.target = unobserved:<reason>` 且本地侧结果不丢。验证：实现前红、实现后绿。实测：新增 `test_fetch_target_stashes_rows_and_tri_state` / `test_fetch_stashes_dual_source_and_failure`（含「两侧均未观测才置 null」），51 例全绿。
- [x] 1.2 实现代码：`worktree_inventory.py` 增目标机 stash 脚本（`stash list` + `rev-list --objects --all` + 逐条 `show`，marker 分段）与解析函数；`fetch_stashes` 双源合并、`stashes_source` 改对象形态。验证：本机输出 JSON 含两源；既有本地用例不回归。实测：**`stash list` 在 bare 仓不可用**（`fatal: must be run in a work tree`）——改 `log -g refs/stash` 取条目、`diff A^ A` 取 tracked 面、第三父 `^3` 取 untracked 面；每条 git 失败打 `#ERR` 记 `unobserved:git-failed`（[禁止] 静默空集）；本地侧 `_fetch_local_stashes` 同步补齐 untracked 面。

## 2. 可还原判据投影

- [x] 2.1 编写测试：断言 `restorable` 三态——全部文件可达 = `true`、含不可达 = `false` + `unreachable[]`、`rev-list` 失败 = `undecidable:<reason>`（不得当 `true`）。验证：三态用例齐全，且含「`--exclude=refs/stash` 必须先于 `--all`」的判据守卫用例。实测：`test_reachable_objects_excludes_stash_ref`（断言参数序）+ 目标机 blob 解析失败判 `undecidable:blob-unresolved`。
- [x] 2.2 实现代码：远端可达集与逐文件 `rev-parse` 判定落地，`undecidable` 记因。验证：与本地同构（同一函数路径），判据正文仅指针引用 `safety-redlines.md` §三。实测：远端同一脚本内取 `rev-list --objects --exclude=refs/stash --all` + 逐件 `rev-parse`；不可判记 `reach-unavailable` / `blob-unresolved`。
- [x] 2.3 实现代码（判据修正，经人裁决同批修）：`_reachable_objects` 改为 `rev-list --objects --exclude=refs/stash --all`，本地与目标机同口径——修掉「活 stash 恒判可还原」的假绿。验证：临时仓内唯一 stash 内容由 `restorable: true` 变 `false`；`--exclude` 位于 `--all` 之前（测试断言参数序）。实测：临时仓 `190e7a9d` 唯一内容修正前判 `true`、修正后判 `false`；目标机 `stash@{0}` 22 文件中 3 件不可达判 `false`。

## 3. 契约与报告同步

- [x] 3.1 文档：`skills/_shared/references/inventory-contract.md` 的 `stashes` 字段补 `machine` / `source` 与两源记因；`skills/_shared/templates/governance-report.md` 的 stash 小节改按源分列。验证：字段名与实现 grep 对拍一致。实测：契约行改写为双源对象 `{local, target}` + `--exclude` 口径 + `undecidable`；报告模板表增「机器」列并标双源。
- [x] 3.2 测试：对目标机 101 实跑一次盘点，确认 3 条 pre-ff 快照 stash 进入 `stashes` 且 `machine` 正确，结果落 `test-reports/`。验证：目标机 `git -C <bare> log -g stash` 条数与输出一致。实测：`stashes_source={local: git, target: observed}`、3 行全 `machine=101`（`9fe6d463` / `58fb34eb` / `cce9e868`，与 F-158 证据逐条一致）；`data_plane.stashes=ok`。

## Workflow follow-up

- Archive the change after the project's review requirements are satisfied.
- Verify the archived result.
