# Proposal

## Why

治理对象模型只有问题 F 与需求 D 两册。路线图级事项——跨迭代、多阶段、按阶段派发的能力建设（如 D-23 CI/CD 服务化、D-27 台账系统）——只能挤进单条 D 行：一条 D 的去向装不下多阶段，路线图与进度视图无处表达，且 D 行的「一条方向 + 一次派发一条 change」语义被撑变形。D-27 时期已实证跨类型不可比（P0 的 D-27 81 分与 P1 的 D-23 63 分同表排序）。

## What Changes

- 治理对象增 **M（里程碑 / milestone）**：M 行表达一个跨迭代目标，按「阶段」分多次派发给子 change；编号 `M-xx`，评分沿用五维原子记法。
- 新增第三本常驻台账 `dev-notes/milestones.md`（M 册）：与 `issues.md` / `backlog.md` 同构——事件流事实面 + `ledger.py render` 只读投影 + 文件头自述 schema。
- 台账引擎按**册注册表**扩册：`EVENT_LEDGERS` / `EVENT_ID_RE` / `LEDGER_FILES` / render / replay / query / stats / dispatch-plan / precommit 全部改为遍历册集合，消除散落的 `("F", "D")` 硬编码。
- 新增守卫 `skills/_shared/tests/check_milestone_ledger.py`（与既有两本 checker 同层），`precommit` 覆盖三册。
- 父子关系单侧表达：M 行「子项」列列出子编号（D / F / T），子册 schema 不变（不引入列破坏）。
- 全量甄别重定：按判据逐行甄别现有开放 D 行与 F 行，M 级事项重定类型（编号保留、前缀改），判定与依据留痕为 `retype` 事件。
- 规范面同步：`norms/AGENTS-docs.md` §1.8「常驻台账页」白名单两处 → 三处；`docs/reference/objects.md` 治理对象行补 M。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本 change 属对象模型 + 台账引擎实现面与规范面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 引擎：`skills/_shared/scripts/ledger/ledger.py`（册注册表、render / replay / query / stats / dispatch-plan / precommit / append 的册闭集）。
- 守卫：`skills/_shared/tests/check_milestone_ledger.py`（新增）、`check_issue_ledger.py` / `check_demand_backlog.py`（册集合口径与对拍不变）、`test_workitem_ledger.py`（扩册用例）。
- 台账：`dev-notes/milestones.md`（新增投影）、`dev-notes/issues.md` / `dev-notes/backlog.md`（重定类型行前缀变更后的投影更新）、事件流 `dev-notes/ledger/events/`（新增 `retype` 事件）。
- 规范 / 文档：`norms/AGENTS-docs.md` §1.8、`norms/agents-defaults.yaml` `layout.dev_notes`、`docs/reference/objects.md` §2 / §6。
- skill 契约：`skills/and-workitem-register/references/ledger-standards.md`（册语义与重定事件）、`skills/and-workitem-{register,grade,close,dispatch}/SKILL.md`（台账册取值闭集）。

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/_shared/tests/check_milestone_ledger.py
skills/_shared/tests/test_check_milestone_ledger.py
skills/_shared/tests/test_ledger_retype.py
skills/_shared/tests/test_workitem_ledger.py
skills/_shared/worktree_merge_check.py
norms/AGENTS-docs.md
norms/agents-defaults.yaml
docs/reference/objects.md
skills/and-workitem-register/SKILL.md
skills/and-workitem-register/references/ledger-standards.md
```