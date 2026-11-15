# Proposal

## Why

当前“对象生命周期”散在四处：

- `skills/_shared/references/reclaim-contract.md`：对象矩阵、四态账、可删性；
- `skills/_shared/references/inventory-contract.md`：宿主能力、会话 / worktree / 归档态；
- `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 各写一遍“谁负责什么”；
- `integration-report` / `governance-report` 各拆「合并后回收」+「待归档会话」两张表。

结果是：

- **只有收口动作**（merge / archive / reclaim / handoff），漏了 **build / compile / test / deploy / push / release**；
- **临时 / 永久 / 外部**混用：master 已合并不等于发布，DSH 会话不是“永久”，target ns 既是外部又是临时；
- **没有顺序**：哪些动作有依赖、哪些可并行、哪些可跳过，没有统一声明；
- **没有一张运行清单**：qualify 产出的对象，admit 读不到；admit 的回收项，tidy / discard 又各写一套；
- **W1 三 owner**：admit / tidy / discard 都只做会话交接，不符合“admit 对当轮对象端到端”的生命周期。

审计结论（2026-11-15）：

- 唯一未合并的在途实现是 W1 `add-session-archive-handoff`（13/13，独立 worktree）；
- W2-W5 在 `feature/closeout-refactor`，均 0 task；W3 与 W1 直接改同一 `integration-standards.md`；
- 其余已合并 worktree 里的 active change 是**陈旧副本**（`add-dsh-state-reader` 等），冻结勿用；
- `release` 是 admit 之后的**旁路**，不参与主链。

本 change 定义 **A/B/C 三张表 + 身份规则 + 顺序 + 跳过语义**，作为所有 closeout skill 的共享契约；不实现新的编排器，不改宿主。

## What Changes

### 三张表

- **A 对象生命周期表**（静态）：
  - `object_type` / `lifetime`（`ephemeral` / `durable` / `released`）/ `owner`（`repo` / `host` / `machine`）；
  - `identity_kind` / `identity_pattern` / `authority` / `validation`；
  - `produced_by` / `consumed_by` / `close_disposition`。
- **B 动作表**（静态）：
  - `action_id` / `phase` / `consumes` / `produces` / `executor` / `requires` / `skip_policy` / `evidence` / `failure`。
  - 覆盖 `commit` / `compile` / `build` / `test` / `deploy` / `ensure-ready` / `supply-worktree` / `push` / `merge` / `archive` / `collect` / `push-master` / `promote` / `reclaim` / `handoff` / `audit` / `delete` / `release` / `validate-identity` / `report`。
- **C 运行实例表**（动态）：
  - `object_id` / `object_type` / `identity_value` / `lifetime` / `owner` / `stage` / `state` / `last_action` / `next_action` / `evidence` / `blocked` / `skip_reason` / `skip_authority`；
  - 落 `dev-notes/feature/<iteration>/lifecycle.json`：qualify 创建、admit 更新、tidy / discard 只读；报告只渲染 C。

### 身份与命名

- 分支允许 `feature/<iteration>` 与 `feature/<change>` 两种，前者优先；
- `feat_dir` = 分支去 `feature/`、`/` 转 `-`；
- `iteration dir` = `dev-notes/feature/<YYYY.MM.DD>-<feat_dir>`；
- `k8s ns` = `<namespace>[-<ns_prefix>]-<branch-normalized>`，DNS-1123，超长截断 + 哈希；
- `target worktree` = `~/.andops/worktrees/<project>/<branch>`；
- `image tag` 与 `branch-normalized` 同源；
- `F-xx` / `D-xx` / change name / release tag / session id 各自规则；
- `validate-identity` 在 admit 前校验，不允许同 ns / 同 image tag 的并行分支。

### 顺序

- **阶段**：主链 `qualify → admit`；旁路 `tidy` / `discard` / `release` 均在 admit 之后；
- **动作依赖**：B 表 `requires` 声明 DAG（如 `test <- up <- build <- compile`、`archive <- merge <- gate`）；
- **对象状态**：`created → active → promoted/archived → pending-reclaim → reclaimed/deleted`。

### 跳过语义

- B `requirement` ∈ `required` / `conditional` / `optional` / `manual`；`skip_policy` 声明条件；
- C `state` ∈ `done` / `not_applicable` / `skipped(waived)` / `blocked` / `failed`；
- `blocked` 不等于 `skipped`；`required` 不能 skip；`skipped(waived)` 必须带 `skip_reason + skip_authority`。

### 阶段 owner

- **qualify**：创建 / 登记临时对象；记录 durable 证据；不回收；
- **admit**：当轮对象端到端——promote durable、reclaim ephemeral、handoff 会话；不得把会话交给 tidy；
- **tidy**：只审计历史 / 超期 / 孤儿；不拥有当轮；
- **discard**：只删除经授权的孤儿 / 未合并对象；不碰 durable / released；
- **release**：只消费 durable，产生 released；不参与 admit 主链。

### 与 W1 / W2 / W3 的关系

- **W1 不合并**：W1 的三 owner 会话交接与 A/B/C 冲突；W1 标为 **superseded**，只把 session 机制 / 测试作为输入移植到本 change。
- W1 作为 **session 行** 消费 A/B/C；删除它的三 owner 设计。
- W3 先于 W2；W1 superseded 后，W3 直接消费本 change 的 A/B/C；W2 在 W3 后。
- W4 / W5 与本 change 无直接冲突；
- 已合并 worktree 的 active change 是陈旧副本，冻结勿用。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 契约 | 新增 `skills/_shared/references/lifecycle-object-contract.md`；改 `reclaim-contract.md` / `inventory-contract.md` |
| skill | `and-feature-qualify` / `and-feature-admit` / `and-env-tidy` / `and-feature-discard` 的 SKILL 与 references；`and-version-release` 占位说明 |
| 模板 | `integration-report.md` / `governance-report.md` 改为一张 C 表；新增 `lifecycle.json` schema |
| 检查器 | 新增 `check_lifecycle_object_list.py`（A/B/C 引用闭包、identity、required/skip 断言） |
| 测试 | 新 checker 单测 + 现有 419 套件 + report 模板测试 |
| docs | `docs/architecture/system-model.md` / `lines/environment.md` / `contracts/reclaim.md` / `user-guide/operator.md` |
| 跨 change | W1（session 切片）、W3（标准收敛）、W2（duplicate / content_face）；W4/W5 独立 |
| 台账 | 审计发现 / 迁移项由 `and-workitem-ledger` 登记；本 change 不写台账 |

**BREAKING**（契约层）：旧的三 owner 会话交接、两张报告表、无 order/skip 的 closeout 语义将被 A/B/C 取代。

**非目标**：不新增 skill；不改宿主 / 不实现 DSH 自动归档 adapter；不实现 release；不清理陈旧 worktree；不在本 change 归档 W1 / W2 / W3。
