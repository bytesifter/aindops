# Proposal

## Why

子会话是真实对象却**没有收敛通道**：宿主 `archive_session` 对子会话返回 `session/not-found`（实证 13/13，live sessions 与 persistence 均无此会话），宿主 UI 也不单列子代理——工具与 UI 双通道都没有入口。结果是「闲置超阈值子会话」只能每轮按 `blocked-host` 复记「通道不可用」保留，会话面终态「无常驻可回收对象」不可达。F-151 已把子会话建模为 `child-session`（`cascade` 随父级联）；本 change 裁决**通道侧口径**，让模型能落地为可执行、可解释的处置。

## What Changes

- **裁决子会话收敛通道 = 随父级联 + 豁免记因**：子会话不单独调 `archive_session`（该调用对非 top-level 恒 not-found）；父归档 / 删除是唯一连带路径（B 表 `cascade`）。未来宿主若支持非 top-level 归档，另立 change 升格（本 change 不做插件改造）。
- **父态投影**：`archived` 随父继承（已归档父 → 子按已归档投影，不再是「待归档」）；父可解析且活跃 → 子保留并随父；父不可解析 → 子行 `blocked=blocked-host` + 记因。
- **孤儿子行落盘口径（F-151 Open Question 裁决）**：`child-session` 行的 `parent_object_id` [必须] 填；**父行缺席仅当 `blocked=blocked-host` 时合法**（例外规则写进契约 §4.1 / §4.5，checker 同步）。
- **治理标准与 tidy 义务**：`norms/flow/governance-standards.md` §五 明写「top-level 走 `archive_session`；子会话按父态投影 / 级联 / 不可解析记 blocked-host，不单独调用归档工具」；`aind-env-tidy/SKILL.md` 会话回收义务段同步；报告「已归档会话（可删候选）」节说明子会话不单列可删候选（随父）。
- **守卫**：`check_lifecycle_object_list.py` 的父行存在性检查改为「父行缺席仅允许在 `blocked=blocked-host`」；`test_check_lifecycle_object_list.py` 的负样例按新规则分层（非 blocked-host 仍拒收）。
- **不变面**：不改 `dsh_sessions.py`（`parent_id` / `archived` 继承已供）；不新增宿主能力槽位（`child_session_archive` 仍 `N/A`，只是把「N/A 的处置口径」写清）；不动历史实例。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（`AGENTS.md` §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 契约：`norms/core/lifecycle-object-contract.md`（§4.1 父行例外、§4.5 对象面、B 表 `cascade` 的 skip_policy 注记；快照重生成）。
- 标准与 skill：`norms/flow/governance-standards.md` §五（通道口径）、`skills/aind-env-tidy/SKILL.md` 会话回收义务段、`skills/aind-env-tidy/references/governance-standards.md`（指针壳如涉及）。
- 数据面契约：`skills/_shared/references/inventory-contract.md` 能力表 `child_session_archive` 行的实证注记补「处置口径见契约 §三 / §4.1」。
- 模板：`skills/_shared/templates/governance-report.md`「已归档会话（可删候选）」节补一句「子会话随父，不单列可删候选」。
- 守卫：`skills/_shared/tests/check_lifecycle_object_list.py` + `test_check_lifecycle_object_list.py`。
- 副本：`.dsh/skills/` 镜像随改。

## 触碰路径

```text
norms/core/lifecycle-object-contract.md
skills/_shared/references/lifecycle-object-contract.md
norms/flow/governance-standards.md
skills/aind-env-tidy/SKILL.md
skills/aind-env-tidy/references/governance-standards.md
skills/_shared/references/inventory-contract.md
skills/_shared/templates/governance-report.md
skills/_shared/tests/check_lifecycle_object_list.py
skills/_shared/tests/test_check_lifecycle_object_list.py
.dsh/skills/
```
