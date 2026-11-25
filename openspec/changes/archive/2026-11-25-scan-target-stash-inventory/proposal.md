# Proposal

## Why

盘点的 stash 面只覆盖本地 master 树：`fetch_stashes(master_dir)` 只对本地树跑 `git stash list`（`worktree_inventory.py:651`），而同文件 `:1060` 的注释声称盘点包含「目标机 bare 仓分支、stash 清单」——实现与注释不符。F-158 实测：目标机 bare 仓 `/root/.andops/repos/andops.git` 实有 3 条 stash（`9fe6d463` / `58fb34eb` / `cce9e868`，为 admit pre-ff 快照），而最近两轮治理报告的「stash 残留」小节均判空集——目标机 stash 从未进入候选面，甲档候选系统性缺失、报告假绿。

## What Changes

- `fetch_stashes` 的双源化：本地运行为既有源；目标机 bare 仓经 ssh 只读取数（`git -C <bare> stash list` + 逐条 name-status），产出带 `machine` 字段的统一行集。
- `restorable` 判据在**远端侧**完成：远端同一脚本内取 `rev-list --objects --all` 可达集并逐文件 `rev-parse <ref>:<path>`，与本地判据同构（判据正文仍在 `safety-redlines.md` §三，本 change 只做机械投影）；远端不可判时记 `undecidable` + 因，[禁止] 默认判「可还原」。
- `source_reasons.stashes` 增两源标记（`local` / `target` / `unobserved:<reason>`），两侧任一失败不得使另一侧结果被吞。
- 治理报告「stash 残留」小节按源分列（本地 / 目标机），`machine` 字段进 C 表投影。
- 不动删除面：stash 回收仍归 `and-feature-discard` 甲档逐对象授权，本 change 只让对象可见。

## Capabilities

### New Capabilities

（无——本项目不设 specs，见根 `AGENTS.md` §六.9；`.openspec.yaml` 声明 `skip_specs: true`）

### Modified Capabilities

（无）

## Impact

- `skills/_shared/worktree_inventory.py`（`fetch_stashes` 双源 + `restorable` 远端判定 + 字段）
- `skills/_shared/tests/test_worktree_inventory.py`（新增目标机 stash 用例 / 不可判用例）
- `skills/_shared/references/inventory-contract.md`（`stashes` 字段与记因口径）
- `skills/_shared/templates/governance-report.md`（stash 小节按源分列）
- 台账承接：F-158；关联 F-70（A 表缺 `stash` 对象类型）、F-157（同为盘点静默缺行）

## 上游引用

- 愿景：`docs/charter.md` §七（环境环）
- 架构：`docs/architecture/lines/environment.md`
- 契约：`skills/_shared/references/inventory-contract.md`、`docs/reference/contracts/reclaim.md`
- 红线：`skills/_shared/references/safety-redlines.md` §三（「内容可由 git 还原」判据）
