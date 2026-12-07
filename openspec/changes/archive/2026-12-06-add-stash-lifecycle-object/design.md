# Design

## Context

动机见 `proposal.md - Why`。本设计面对的现状与约束：

- **A 表无 `stash`**：`norms/core/lifecycle-object-contract.md` A 表 27 行，`grep stash` 0 命中；C 行的 `object_type` [必须] ∈ A（§4.1）。
- **数据面已就绪**：`inventory-contract.md` 的 `stashes` / `stashes_source` / `restorable` 已由 F-158 交付双源（本地 master 树 ∪ 目标机 bare 仓，行内 `machine` / `source`），`restorable` 是 `safety-redlines.md` §三 的机械投影。
- **报告面已就绪**：`governance-report.md` 的「stash 残留」契约小节已声明为 discard 甲档候选来源、需逐对象授权；但模板只有表，没有对象身份口径。
- **废弃标准已就绪**：`norms/flow/discard-standards.md` §二/§三/§五 已把 stash 列甲档，执行 = `git stash drop <ref>`，不可还原 [必须] 展示丢失清单。
- **行集守卫**：`host-boundary.md` 的对象行集 ≡ A 表闭集（`check_host_boundary_rows.py` 严格比对），A 增类型必须同步边界行。

三处契约（数据面 / 报告 / 废弃标准）都齐，缺的是 A 表类型与 B 表动作——stash 在 C 表没有合法落点。

## Goals / Non-Goals

**Goals:**

- stash 成为可逐对象记账的生命周期对象：身份稳定（跨本地 / 目标机不撞名）、C 行可落、报告为投影。
- 删除仍走甲档逐对象授权，动作与证据可机械核对（丢件清单 + drop 回执）。

**Non-Goals:**

- 不改盘点引擎（`worktree_inventory.py` 的 `stashes` 面已足）。
- 不做自动清理、不定义 stash 的保全策略（何时该 stash 归人）。
- 不动历史报告与既有 C 实例。
- 不改可还原判据强度（仍指针 `safety-redlines.md` §三）。

## Decisions

**D1 新增 `object_type = stash`，`owner = repo / machine`，身份 = `<machine>:stash@{<n>}`。**

双源是数据面既有事实（本地树 ∪ 目标机 bare 仓）；单值 owner 会掩盖目标机面，单值 `ref` 会在两机器间撞名（`stash@{0}` 两侧都存在）。`machine` 前缀是唯一性来源，与盘点行的 `machine` 字段一一对应。

备选（否决）：只用 `ref` 当身份——同一 `stash@{0}` 在本地与目标机各一条，C 行无法区分；只用 `local` 面——目标机残留失去记账面。

**D2 新增动作 `drop-stash`，不复用泛化 `delete`。**

`delete` 的语义是「经授权孤儿（迭代载体）」，executor 是 skill、证据是废弃报告；`drop-stash` 是 git 原语、执行面在 `git stash drop`，证据必须带丢件清单。混用会让 C 行动作集看不出执行面，也无法区分失败态（`delete` 失败停 vs drop 拒绝保留）。

备选（否决）：复用 `delete`——动作集丢执行面信息，且 discard 的「载体 / 残留」二分被污染。

**D3 C 投影由治理轮写入（tidy 的 `lifecycle.json`），报告节只读。**

与 F-151 §4.5 同一机制。**须把 §4.5 的「会话对象 C 行」泛化为「本轮纳入的对象行」**——否则 stash 行无处落盘，报告又回到双源。

备选（否决）：让 discard 写独立 C 文件——两处 C 面分裂，违反「C 是唯一运行时清单」。

**D4 边界表补 `stash` 对象行，守卫保持严格闭集。**

行集守卫要求 A 每行必有边界行；`stash` 的机械归属：供给 `N/A（git 原生）`、观测 `AINDops面`、固化 `N/A`、归档/回收 `AINDops面（经 git）`、时机 `N/A（随盘点）`、授权 `AINDops面`。

备选（否决）：暂不立行、给白名单——F-151 刚摘掉白名单，不得回退。

**D5 可还原判定不搬进契约。**

`restorable` 的判据已在 `safety-redlines.md` §三（排除 `refs/stash` 的可达集），本 change 只引用，不改强度；避免同一判据两处维护。

## Risks / Trade-offs

- [§4.5 与 F-151 同段] F-151 刚落该小节，本 change 改同一句；同树串行提交，冲突面一行，rebase 时以「对象行」为准。
- [A 表先加行 → 边界表守卫真红] 与 F-151 不同（当时有预留行），本次中间态会报「A 表对象 `stash` 未在边界表立行」——这是守卫正确的表现，任务按 A → 边界表顺序排红。
- [报告与 C 双源回潮] 模板补投影口语句 + §八 义务 + 空集也落盘（沿用 F-151 口径）。
- [计数联动] A 27→28、边界对象行 27→28、B 25→26；契约页脚与「变更记录」同步。
- [目标机 stash 的 drop 通道] 废弃标准现只写本地 `git stash drop`；目标机面是否经 ssh 直驱由 discard 后续细化——本 change 只落 C 投影口径，不可达记 `blocked-env` 保留。

## Migration Plan

1. A 表增 `stash` 行 → 跑两 checker：`check_host_boundary_rows` 报「A 表对象 `stash` 未在边界表立行」（预期中间态，守卫正确）。
2. `host-boundary.md` 增 `stash` 对象行 → 两 checker 绿（A=28 / 对象行 28）。
3. B 表增 `drop-stash` + §4.5 泛化 → `check_lifecycle_object_list` 动作闭包绿（B=26）。
4. 报告模板「stash 残留」节补投影口语句；`norms/flow/governance-standards.md` §八 与 tidy SKILL 义务段补对象行面 → `check_skill_contracts` / `check_norms` 绿。
5. 单测补一条 stash 合法行；`sync_core_snapshot.py` 重生成快照；`local_copy_sync.py` 同步 `.dsh/skills`。
6. 全量守卫：`check_lifecycle_object_list`（仅存量 1 条基线）/ `check_host_boundary_rows` / `check_skill_contracts` / `check_report_schema --type governance`（8 条基线 = 0 新增）/ `check_skill_copy_sync` / `check_core_snapshot` / `check_norms`。

回滚：全部为契约 / 模板 / 文本改动，无数据迁移；回滚 = `git revert` 本 change 提交并按上列顺序重跑 checker。

## Open Questions

- 目标机 stash 的 `drop` 执行通道（ssh 直驱 `git -C <bare> stash drop` vs 目标机侧 agent）：执行面归 `aind-feature-discard` 后续细化，本 change 只声明动作语义与证据面；不可达时 C 行记 `blocked-env`。
