# Design

## 上下文与约束

- 本地实现（`worktree_inventory.py:651-700`）：`git stash list --format=%gd|%H|%gs` → 解析 `On <branch>:` → `git show --name-status` 取文件集 → 对每个文件 `rev-parse <ref>:<path>` 与本地 `rev-list --objects --all` 可达集比对 → `restorable`。
- 断言来源：`safety-redlines.md` §三「内容可由 git 还原」是判据正文，本 change 只做**机械投影**，[禁止] 复述判据（§六.7 / §六.10）。
- 目标机坐标解析已有 `_machine_coords(master_dir)` 与 `_remote_read`（`fetch_target_branches` 同源），bares 路径 = `~/.andops/repos/<namespace>.git`。
- A 表暂无 `stash` 对象类型（F-70 在册，另案）；本 change 只产出盘点字段与报告小节，不预设对象类型。

## 决策

### D1 单脚本双源、单次远端往返

目标机侧一次 ssh 脚本内完成三件事，避免逐条往返：

1. `git -C <bare> stash list --format=%gd|%H|%gs`（列名 / commit / 主题）；
2. `git -C <bare> rev-list --objects --all`（可达集，供 `restorable`）；
3. 逐条 `git -C <bare> show --name-status --format=`（文件集）。

三者在同一脚本内以 marker 分段返回，本地解析；stash 条数通常个位数，`show` 逐条成本可接受。

### D2 `restorable` 远端判定三态

- `true`：全部改动文件的远端 blob 落在可达集内；
- `false`：存在不可达文件（附清单）；
- `undecidable`：`rev-list` 失败或 blob 解析失败 → 记 `undecidable:<reason>`，报告侧不得当 `true`。

与本地侧三态同构；两侧判据同一正文（`safety-redlines.md` §三），实现只投影。

### D3 字段与合并语义

- 行结构：`{ref, commit, subject, base_branch, files[], unreachable[], restorable, machine, source: local|target}`；
- 顶层：`stashes`（本地 + 目标机合并，按 `machine` 分列）、`stashes_source` 改为对象 `{local, target}`，任一侧 `unobserved:<reason>`；
- 排序：按 `machine` → `ref` 稳定排序（报告对拍需要确定性）。

### D4 边界

- 删除：不在本 change（甲档逐对象授权，归 `and-feature-discard`）；
- 对象类型：A 表增 `stash` 行归 F-70，本 change 不预设；
- 目标机不可达：`unobserved:ssh-failed:<tail>`，本地结果照常产出（不连坐）。

## 风险与缓解

| 风险 | 缓解 |
|---|---|
| `stash list` 逐条 `show` 放大往返 | 单脚本内批量执行；条数为个位数，且有上限保护（超阈值分批并记因） |
| 远端可达集体积大（`rev-list --objects --all`） | 只在有 stash 时才取；取失败记 `undecidable` 而非默认 `true` |
| 两源合并导致 `restorable` 语义混淆 | 行内 `machine` + `source` 双字段，报告按源分列 |

## 上游引用

- `docs/charter.md` §七；`docs/architecture/lines/environment.md`
- `skills/_shared/references/inventory-contract.md`（`stashes` 数据面）
- `skills/_shared/references/safety-redlines.md` §三（可还原判据正文）
- `norms/AGENTS-deploy.md` §八（目标机只读盘点口径）
