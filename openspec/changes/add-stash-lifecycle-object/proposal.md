# Proposal

## Why

stash 残留已经是**可观测对象**：盘点产出 `stashes` / `stashes_source` / `restorable`，治理报告模板有「stash 残留」契约小节，废弃标准也已把它列为甲档（逐对象授权）。但生命周期 A 表没有 `stash` 行，C 表就无法为 stash 落对象行——三处契约不闭合：报告说它是「discard 甲档候选来源」，却拿不出可机械核对的对象身份；丢弃候选只能凭散文取数，丢件清单与逐对象授权没有稳定的对象标识可绑。

## What Changes

- **A 表新增对象 `stash`**：`lifetime=ephemeral`、`owner=repo / machine`（本地 master 树与目标机 bare 仓双源）、`produced_by=开发（保全）/ any`、`consumed_by=对账 / 删除`、`close_disposition=drop（经授权）`、`identity_kind=ref`、`identity_pattern=<machine>:stash@{<n>}`（`machine` = `local` / `target`）、`authority=git`、`validation=git stash list / git rev-parse --verify`。
- **B 表新增动作 `drop-stash`**：`phase=discard`、`consumes=stash`、`produces=deleted`、`executor=aind-feature-discard（经 git 执行）`、`requires=audit`、`requirement=required`、`skip_policy=无候选 → not_applicable；不可还原件未获授权 → blocked-human`、`evidence=丢件清单 + git stash drop 回执`、`failure=失败即停`。
- **C 表投影口径**：治理轮 `lifecycle.json` 的对象行不只会话——stash 行同样按「一行一对象」落盘（`object_type=stash`、`identity_value=<machine>:stash@{<n>}`、`last_action=audit`、`next_action=drop-stash / null`、`evidence` 带 SHA 与可还原判定），报告「stash 残留」节为只读投影。
- **边界表补行**：`host-boundary.md` 增 `stash` 对象行（供给 `N/A（git 原生）`、观测 `AINDops面`、固化 `N/A`、归档/回收 `AINDops面（经 git）`、时机 `N/A（随盘点）`、授权 `AINDops面`），行集守卫保持严格闭集。
- **不变面**：不改盘点引擎（`stashes` 双源数据面已由 F-158 交付）；不改报告小节结构（只加投影口语句）；不新增授权形态（沿用甲档逐对象授权）；不动历史实例。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（`AGENTS.md` §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 契约与守卫：`norms/core/lifecycle-object-contract.md`、`norms/core/host-boundary.md`（权威；`skills/_shared/references/` 同名快照由 `sync_core_snapshot.py` 重生成）。
- 报告模板：`skills/_shared/templates/governance-report.md`（「stash 残留」节补投影口语句）。
- 治理侧义务：`norms/flow/governance-standards.md` §八（治理轮对象行面扩到 stash）+ `skills/aind-env-tidy/SKILL.md` 义务段一句。
- 单测：`skills/_shared/tests/test_check_lifecycle_object_list.py` 补一条 stash 行合法样例。
- 副本同步：`.dsh/skills/` 同名镜像随改。

## 触碰路径

```text
norms/core/lifecycle-object-contract.md
norms/core/host-boundary.md
skills/_shared/references/lifecycle-object-contract.md
skills/_shared/references/host-boundary.md
skills/_shared/templates/governance-report.md
norms/flow/governance-standards.md
skills/aind-env-tidy/SKILL.md
skills/_shared/tests/test_check_lifecycle_object_list.py
.dsh/skills/
```
