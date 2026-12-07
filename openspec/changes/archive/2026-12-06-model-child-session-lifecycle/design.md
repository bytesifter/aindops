# Design

## Context

动机见 `proposal.md - Why`。本设计要解决的现状与约束：

- **对象词表**：`lifecycle-object-contract.md`（v0.6）A 表 26 个 `object_type`，`session` 行 `identity_pattern = 宿主生成（top-level）`、`close_disposition = archive；delete（discard 实删唯一）`；B 表动作 24 行，`archive-session` / `delete-session` 均以 top-level 会话为对象。
- **数据面已就绪**：`dsh_sessions.py` 枚举 `session-<id>/` 与 subagent 裸 `<id>/` 双形态，按首帧 `parentSession` 归 `parent_id`，`archived` 随父继承、父不可解析记 `unknown`；`inventory-contract.md` 的 `sessions[]` 已带 `parent_id` / `archived` / `source`。
- **实证缺口**：`dev-notes/governance/20261122-084430/report.md` C 表把 12 条子会话写成一行 `session ×12`（父 `0166fc5e ×9` / `d88f0b78 ×3`），`blocked-host`；`archive_session` 对其 12/12 返 `session/not-found`（F-138 在册复核）。同一轮 C 表还有 `session ×10` 的删除聚合行。
- **守卫现状**：`check_lifecycle_object_list.py` 只校 `object_type ∈ A`、`lifetime/owner` 与 A 一致、动作 ∈ B、状态闭集；**不校身份形态**，聚合行可过。`check_host_boundary_rows.py` 用 `RESERVED = {"child-session"}` 白名单允许边界表先立预留行。
- **实例现状**：`check_lifecycle_object_list` 全仓扫描面 39 个 `lifecycle.json` / 728 个对象行（迭代目录主面 38 个 / 710 个，另含 1 份 `test-reports/**` 嵌套实例），无一处 `parent_object_id`；含聚合分隔符的行仅 2 条（`report` 与 `job`，非 host 对象）。历史实例是冻结快照。
- **存量红（基线）**：主干 `check_lifecycle_object_list` 已有 1 条 finding——`dev-notes/feature/2026.11.30-rename-aindops-surface/lifecycle.json#objects[3]` 的 `k8s-ns` 行 `last_action=recycle` 未在 B 表声明（`recycle` 是入口动词，非 B 动作）。本 change 不回改历史，验收口径为「**0 新增 findings**」；该债记实施发现、交台账登记。
- **权威 / 快照落点**：契约权威在 `norms/core/*.md`；`skills/_shared/references/` 同名文件是 `skills/_shared/sync_core_snapshot.py` 生成的快照（头行带源哈希、`check_core_snapshot.py` 双相对拍，[禁止] 手改）。本 change 的契约改动一律落 `norms/core/`，再重生成快照（初稿曾误按快照为正文，实施中已纠正）。

## Goals / Non-Goals

**Goals:**

- 子会话成为一等对象：可被 C 表逐对象记账、带父锚、有真实 `last_action` / `next_action`（随父级联）。
- 聚合行在 host 对象上不再合法；治理轮的 C 有机器读面落点（不再只活在报告表里）。
- 守卫可判定：身份形态、父锚、唯一性、边界行集闭合，均可机械复核。

**Non-Goals:**

- 不补子会话通道（`child_session_archive` 仍 N/A；通道归 F-138 与本批 `tidy-child-session-channel`）。
- 不改 `dsh_sessions.py` / `worktree_inventory.py`（引擎已供 `parent_id`；避免与同批 `fix-worktree-session-attribution` 同文件竞争）。
- 不做子会话三型细分（`ephemeral` / `host` / `cascade` 的策略参数、`idle_days` 口径归 F-138 / D-19 的 design）。
- 不回写 38 个历史 `lifecycle.json`，不做数据迁移。

## Decisions

**D1 新增 `object_type = child-session`，不给 `session` 加父字段。**

A 表每行承载一组不可拆的语义：`produced_by`（宿主编排 vs qualify 运行）、`close_disposition`（随父级联 vs archive / delete 单列）、`identity_kind`（裸 UUID + 父锚 vs top-level session-id）。混成一行会让 `close_disposition` 出现两种读法，且 C 行的动作集不同：父行是 `archive-session` / `delete-session`，子行只能 `cascade`。
备选（否决）：`session` 行加 `parent_object_id` 并放宽 `identity_pattern`——`owner` 虽同为 host，但寿命与关闭语义分叉，违反「一 object_type 一规则」。

**D2 新增 B 动作 `cascade`，不把 `archive-session` 的 skip_policy 改成「子会话恒 not_applicable」。**

子会话的归档/删除只能随父发生。若让它消费 `archive-session`，该动作是 `required` 且实际必失败（12/12 not-found），每行只能记 `failed`；`cascade` 把「随父级联」写成动作，失败态收敛为 `blocked-host`（父不在宿主账），与 §六.5「blocked 不等于 skipped」一致。
同时保留 `handoff` / `archive-session` / `delete-session` 的 `consumes` 扩 `child-session`：父动作覆盖子对象——记账口径 = 父行 `last_action=archive-session`，子行 `last_action=cascade`。
备选（否决）：加 `close_disposition=cascade` 后复用 `archive-session`——C 行动作集仍缺一个合法取值，checker 会拒绝。

**D3 C 表加 `parent_object_id`，并明确「一行一对象」。**

- `child-session` 行 [必须] 填 `parent_object_id`，且同文件内存在该 `object_id`、`object_type = session`；`session` 行该字段可 `null`。
- `identity_value` 单值；host 对象的 `identity_value` [禁止] 含 `×`、` / `、`、`、` 等聚合分隔。
- 同一实例文件内 `object_id` 唯一。
- **严格面只对 `object_type ∈ {session, child-session}`**：历史 `report` / `job` 的 2 条聚合行（非 host 对象）不受影响，避免为兼容而放宽到「全部类型不许聚合」再被迫白名单。

**D4 governance 侧 C 落点 = `dev-notes/governance/<YYYYmmdd-HHMMSS>/lifecycle.json`（`scope = governance`）。**

C 契约现落点只有迭代目录 `dev-notes/feature/<iteration>/lifecycle.json`；治理轮无迭代归属，把治理行塞进某迭代目录会污染该迭代的冻结 C（§4.3 明禁回改）。
实例 schema 增实例级 `scope`：`iteration`（现路径，`iteration` 字段 [必须]）/ `governance`（新路径，`iteration` 省略）。
治理报告「生命周期对象清单」= 该文件的只读投影，[禁止] 手写第二份；无会话对象时也 [必须] 落盘 `objects: []`（未观测 ≠ 空集，沿用 `inventory-contract` 的数据面三态口径）。
口径落点：**流程层正文** `norms/flow/governance-standards.md` §八（治理轮 C 先落盘 + 投影关系，形态判据指针本契约 §4.5）；`skills/aind-env-tidy/references/governance-standards.md` 是正文的指针壳，只加调用差异指针，[禁止] 复述正文。

**D5 历史实例冻结，不回写。**

39 个 `lifecycle.json`（全仓扫描面 / 728 个对象行）保持原样；新规则只作用于新写实例与 host 对象。实测历史 host 对象无聚合行（2 条聚合均为 `report` / `job`），故全仓跑 checker 预期 0 新增红。如需修正历史，走迭代审计面（§4.3 只允许在归档前的活跃实例上推进）。

**D6 边界表 `child-session` 行由「预留」升「对象」，并摘除守卫白名单。**

格值定稿：供给 `N/A（宿主生成，随父编排）`、观测 `宿主通道`、固化裁决 `AINDops面`、归档/回收 `N/A（宿主无子会话归档通道；回收随父级联或豁免记因，F-138 口径）`、时机触发 `N/A（随父）`、授权 `AINDops面`；例外注记写明「F-138 通道补齐后按能力协商升『宿主通道』」。
`check_host_boundary_rows.py` 的 `RESERVED` 白名单摘除，行集守卫改严格闭集。
**执行顺序**：先 A 表增行 → 再边界表改对象行 → 再摘白名单。原稿假设「中间态守卫必红」，实测不成立——边界表已预立 `child-session` 预留行且白名单在，A 表先加行时守卫 rc=0（只报「预留 1」）；三步各自跑均是 rc=0，守卫强度由 4.4 的负样例单测覆盖。

**D7 身份来源与引擎边界。**

`child-session.identity_value` = 宿主会话 id（DSH subagent 目录名为裸 UUID，`session-` 前缀可选归一，与 `dsh_source.py` 的 id 归一一致）；父锚取 `sessions[].parent_id`（`dsh_sessions.py` 已供），tidy 写 C 时用它填 `parent_object_id`。
本 change 不动引擎脚本，只在契约 / 守卫 / 模板 / tidy 义务四层落地。

## Risks / Trade-offs

- [边界表与白名单改序错位 → 中间态双红] → 实测边界表已预立预留行，三步均 rc=0；守卫改严格闭集后的拒收能力由 `test_check_host_boundary_rows.py` 三用例覆盖。
- [历史快照误伤] → 严格面限定 host 对象；改完跑全仓 checker，实测 0 新增红（39 文件 / 728 行，仅存量 1 条）。
- [快照被当正文误改] → 直接改 `skills/_shared/references/*.md` 会被 `check_core_snapshot.py` 判「快照被手改 / 快照过期」；本 change 只改 `norms/core/` 权威并重生成快照。A 批若也改同名权威（`inventory-contract.md`），合并后 [必须] 重跑 `sync_core_snapshot.py`（头行哈希随权威内容变化，注定冲突）。
- [tidy 多写一份 C 与报告投影不同源] → 规定「先写 `lifecycle.json`，再由它渲染报告 C 表」，报告小节不得手写第二份；空 objects 也落盘。
- [与 F-138 同批同文件] → `aind-env-tidy/SKILL.md` 会话回收段与 `governance-standards.md` §五 由 F-138 先改通道口径；本 change 已落 §八 C 写盘义务、SKILL 义务行并修正「只读 C 实例表」表述，F-138 落地时 rebase 相邻段。
- [子会话终态多为 blocked-host] → 属预期（通道 N/A）；报告分列 blocked 与 skipped，不得把 blocked 记成豁免（契约 §六.5）。
- [报告模板加列触发 schema 漂移] → governance schema 的 `tables` 只声明三张稳定小节表，C 表不在其中；改后跑 `check_report_schema.py --type governance` 确认只校小节 / 不校该表。

## Migration Plan

1. **权威先行**：改 `norms/core/lifecycle-object-contract.md` / `host-boundary.md` / `inventory-contract.md` → `python skills/_shared/sync_core_snapshot.py` 重生成 `skills/_shared/references/` 快照 → `check_core_snapshot.py` 绿。
2. A 表增 `child-session` 行（含 `identity_kind` / `identity_pattern` / `close_disposition`）→ 跑两 checker；边界表已预立预留行，预期 rc=0（不出现「未在边界表立行」）。
3. B 表增 `cascade` 行 + 三动作 `consumes` 扩语义 → 跑 `check_lifecycle_object_list`（动作闭集校验）。
4. C 表 schema：`parent_object_id` / `scope` / 一行一对象；同步 `check_lifecycle_object_list.py` 的严格校验与 governance 路径扫描 → 跑全仓，预期 0 新增红。
5. `host-boundary.md` 行升格 + 摘 `RESERVED` 白名单 → 两 checker 绿。
6. `governance-report.md` C 表加 `parent_object_id` 列与禁聚合小节；`inventory-contract.md` 补父锚指针一句。
7. `aind-env-tidy` 义务：`norms/flow/governance-standards.md` §八 落「治理轮先写 `dev-notes/governance/<ts>/lifecycle.json` 再渲染报告 C 表」，SKILL 义务行与指针壳同步 → 跑 `check_skill_contracts` / `check_norms`。
8. 副本同步（`skills/` → `.dsh/skills/`）→ 跑 `check_skill_copy_sync` + `check_report_schema`。
9. 补单测：checker 的新规则（聚合行拒绝 / 父锚缺失拒绝 / 父不存在拒绝 / 历史 report·job 聚合不误伤）。

回滚：全部为契约 / 守卫 / 模板 / skill 文本改动，无数据迁移；回滚 = `git revert` 本 change 的提交并重跑 5 个 checker。

## Open Questions

- 子会话三型细分（`ephemeral` / `host` / `cascade`）与 `idle_days` 口径：显式交给同批 `tidy-child-session-channel`（F-138）的 design，本 change 不预设。
- `cascade` 在 discard 阶段是否需要独立授权形态：随 F-138 通道裁决与 `discard-standards` 一并定，本 change 只声明动作语义与失败态。
- **父子会话的「孤儿子行」**：C schema 要求 `child-session` 行带同文件父行（§4.1 / §4.5），但若父会话已从宿主账消失（父目录被删、仅子目录残留），严格规则下该子行无法合法落盘。两条候选路径——① `parent_object_id` 允许指「已消失父」并另设 `parent_missing` 记因；② 治理轮为该父补一行 `state=deleted` / `reclaimed` 的空壳行——都需裁决。本 change 不放宽 §4.1，裁决与实现归 F-138（`tidy-child-session-channel`），先记入台账观察。
