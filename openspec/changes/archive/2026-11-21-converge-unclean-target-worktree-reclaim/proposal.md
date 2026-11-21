# Proposal：不受控载体回收演练与关闭依据取得

## Why

F-38 的产品缺口已经闭合，缺的只是关闭依据：

- **通道已落地并实测**：`2c7c9ac5` 落「判据① 生成物例外 + 乙档可还原前置 + 通道分流」、`bd52e66c` 落三通道判据（判据正文在 `skills/_shared/references/safety-redlines.md:35`）；2026-11-17 复核实测两条真实载体（目标机 327 件 / 本机 76 件工具生成忽略件按例外通过）`worktree remove` rc=0。
- **演练从未做过**：`openspec/changes/archive/2026-11-16-closeout-reclaim-channel/tasks.md:53` 的 `9.2 活锁断开演练` 仍是 `[ ]`，其验证判据（① 本地 `git worktree list` 只剩当前会话树 + master；② 目标机只剩 master + 通道 3 授权保留集；③ 报告逐条含 `path` / `proof` / 四态）没有在真实对象上跑过——这正是 F-38「关闭依据仍未取得」的来源。
- **存量已变但要更正**：台账 F-38 行写的「存量批量面 20 棵」已不成立于现在。最新治理报告：本地 2 棵已合并树保留（`align-release-version-line` 的 `temp/` 1 件、`batch-dispatch-and-ledger-close` 的 `temp/` 17 件，均不可还原 → `blocked-human`，`dev-notes/governance/20261120-181126/report.md:14` / `:166`）；目标机 3 棵 detached 树 + 3 条孤儿分支 ref（`dev-notes/governance/20261120-092713/report.md`）。

## What Changes

- **按 9.2 判据跑一轮「活锁断开演练」**，对象 = 上述残留；通道分流 = 乙档（内容可由 git 还原）批量 + 甲档（`temp/` 不可还原）逐对象。
- **产出治理报告**（四态账 + `path` / `proof` + 逐条尖端 SHA）与证据，成为 F-38 的关闭依据。
- **台账更正**：F-38 关闭时在索引行写实测对象数与报告路径，替代「20 棵」的过期表述。
- **不改任何判据**：本 change 不新增代码、不改 `safety-redlines` / `reclaim-contract` 的正文；判据已闭合，本轮只执行与取证。

## Capabilities

### New Capabilities

- 无（本仓不设 specs，`AGENTS.md` §六.9）。

### Modified Capabilities

- 无。

## Impact

| 面 | 落点 |
|---|---|
| 治理报告 | `dev-notes/governance/<本轮时间戳>/report.md`（演练报告 + 四态账 + 逐条 SHA） |
| 台账 | `dev-notes/issues.md` F-38 关闭（master 侧，由 `and-feature-admit` 承接归口关闭） |
| 代码 | 无改动（本 change 是执行与取证型） |
| 下游 | 无 |
