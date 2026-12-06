# Proposal

## Why

DSH 的子会话（subagent）是真实对象，但生命周期词表没有它——A 表 `session` 行把 `identity_pattern` 钉在「宿主生成（top-level）」，只建模顶层会话。数据面其实早已看见子会话：`dsh_sessions.py` 按首帧 `parentSession` 归集父子关系，`inventory-contract.md` 输出 `sessions[].parent_id`、`archived` 继承父态；缺的是**对象语义**。

模型缺位的代价在 C 表显形：子会话只能被折叠成聚合行（2026-11-22 治理轮 C 表 `tidy-session-blocked-sub` = `session ×12`，12 个 id 挤在 `identity_value` 一格里）。聚合行违反「一行一对象」，没有父锚、没有逐对象 `state`，`blocked` 行的推进（契约 §4.3）与逐条记账都无从落地；父会话消失后子会话成「无主 blocked」，连对象 id 都不在行内。checker 只校 `object_type ∈ A`、不校身份形态，聚合行一路绿灯。

时机：子会话通道缺口由同批 `tidy-child-session-channel`（F-138）负责，模型缺口由本 change 负责——**模型先行、通道后置**，两者同批交付但不混责。

## What Changes

- **A 表新增对象 `child-session`**：`lifetime=ephemeral`、`owner=host`、`produced_by=宿主编排`、`consumed_by=merge`、`close_disposition=cascade（随父级联，不单列归档 / 删除通道）`、`identity_kind=child-session-id`、`identity_pattern=宿主生成（subagent 裸 UUID，[必须] 带父锚）`。
- **B 表新增动作 `cascade`**（`phase=admit / tidy / discard`，`consumes=child-session`，`produces=archived / deleted`，`executor=host`，`requires=archive-session（父）/ delete-session（父）`，`requirement=required`，`skip_policy=父对象不在宿主账 → blocked-host`），并给 `handoff` / `archive-session` / `delete-session` 的 `consumes` 补 `child-session` 语义（父级联覆盖子）。
- **C 表 schema 扩展**：新增 `parent_object_id`（`child-session` 行 [必须] 填，指向同文件的 `session` 行）；新增实例级 `scope`（`iteration` / `governance`）；明确「一行一对象」不变量——`identity_value` 单值，[禁止] `×N` / 多 id 分隔聚合。
- **governance 侧 C 持久化口径**：治理轮（`aind-env-tidy`）把会话对象 C 行写为机器读面 `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope=governance`）；治理报告的「生命周期对象清单」退化为该文件的只读投影，不再各自折叠。
- **守卫升级**：`check_lifecycle_object_list.py` 增身份形态、父锚、`object_id` 唯一性校验（严格面只对 host 对象 `session` / `child-session`，避免历史 `report` / `job` 聚合行误伤）；`check_host_boundary_rows.py` 摘除 `child-session` 预留白名单，`host-boundary.md` 该行由「预留」升「对象」并定稿格值。
- **不变面**：宿主通道能力仍按 `child_session_archive = N/A（dsh 不支持子会话归档）`——补齐通道归 F-138，本 change 不碰；历史 `lifecycle.json`（全仓扫描面 39 个 / 728 行）冻结不回写；`idle_days` / 三型细分等策略参数归 F-138 与 D-19 的 design。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（AGENTS.md §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 契约与守卫：`norms/core/lifecycle-object-contract.md`、`norms/core/host-boundary.md`、`norms/core/inventory-contract.md`（**权威**；`skills/_shared/references/` 同名文件是 `sync_core_snapshot.py` 生成的快照，[禁止] 手改）；`skills/_shared/tests/check_lifecycle_object_list.py`、`skills/_shared/tests/check_host_boundary_rows.py` 及其单测。
- 报告模板：`skills/_shared/templates/governance-report.md`（C 表加 `parent_object_id` 列 + 禁聚合契约小节）。
- 治理侧义务：`norms/flow/governance-standards.md` §八（流程层正文：治理轮 C 实例表先落盘）、`skills/aind-env-tidy/SKILL.md`、`skills/aind-env-tidy/references/governance-standards.md`（只加调用差异指针）。
- 副本同步：`.dsh/skills/` 同名镜像随改（`check_skill_copy_sync.py` 守卫）。
- 不改 `cli/`、`deploy/`、宿主插件；不新增对象创建动作（子会话由宿主编排产生）。

## 触碰路径

```text
norms/core/lifecycle-object-contract.md
norms/core/host-boundary.md
norms/core/inventory-contract.md
skills/_shared/references/lifecycle-object-contract.md
skills/_shared/references/host-boundary.md
skills/_shared/references/inventory-contract.md
norms/flow/governance-standards.md
skills/_shared/tests/check_lifecycle_object_list.py
skills/_shared/tests/check_host_boundary_rows.py
skills/_shared/tests/test_check_lifecycle_object_list.py
skills/_shared/tests/test_check_host_boundary_rows.py
skills/_shared/templates/governance-report.md
skills/aind-env-tidy/SKILL.md
skills/aind-env-tidy/references/governance-standards.md
.dsh/skills/
```
