# Proposal

## Why

值得继续探讨 / 待办性质的事项（学习任务、探索产出、尚未到立项时机的构思）在现状台账里无处安放：登记成 D 会判型失真——D 的判据是「方向 / 能力缺失」且带评分与派发语义，探讨类事项两者都不满足；不登记则丢失。`backlog.md` 文件头已预留「（将来）任务」分界句但类型未落地，导致探索产出要么挤进 D、要么散落在分析文档里。

## What Changes

- 治理对象增 **T（任务）**：表达「值得做但尚未到立项时机」的事项；编号 `T-xx`，**不参与定级与派发**（无评分列、不进 `dispatch-plan` 候选）。
- 新增第四本常驻台账 `dev-notes/tasks.md`（T 册）：复用 `add-workitem-roadmap-model` 落地的册注册表，事件流 + `render` 投影 + 文件头自述 schema。
- T 册开放表列为 `编号 | 任务 | 关联 | 证据（短指针） | 状态 | 去向`：「关联」列指向 M / D / F 编号，表达「这个探讨事项将来若立项会挂在谁下面」。
- T 状态闭集：`待办` / `进行中` / `已转(<change 或 M/D/F 编号>)` / `已完成(<依据>)` / `已拒绝(<理由>)`。
- 新增守卫 `skills/_shared/tests/check_task_ledger.py`；`precommit` 覆盖四册。
- 全量甄别的 T 侧执行：按 `add-workitem-roadmap-model` 产出的甄别清单，把标记为 T 候选的开放行 `retype` 进 T 册（编号保留、前缀改）。
- 规范面同步：`norms/AGENTS-docs.md` §1.8「常驻台账页」白名单三处 → 四处；`docs/reference/objects.md` 治理对象行补 T；四本台账 skill 的册取值闭集补 T（`and-workitem-grade` 明示 T 不适用）。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本 change 属对象模型 + 台账引擎实现面与规范面，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

### New Capabilities

无（同上）。

### Modified Capabilities

无（同上）。

## Impact

- 引擎：`skills/_shared/scripts/ledger/ledger.py`（册注册表增 T 条目、T 册 schema 常量、query / stats 遍历；`dispatch-plan` [必须] 显式排除 T 册）。
- 守卫：`check_task_ledger.py`（新增）、`test_check_task_ledger.py`（新增）、`precommit`（三 checker → 四 checker）。
- 台账：`dev-notes/tasks.md`（新增投影）、`dev-notes/issues.md` / `backlog.md`（T 候选重定后的投影更新）、事件流新增 `retype`（复用既有类型）。
- 规范 / 文档：`norms/AGENTS-docs.md` §1.8、`norms/agents-defaults.yaml` `layout.dev_notes`、`docs/reference/objects.md` §2 / §6。
- skill 契约：`ledger-standards.md`（T 册语义与「不参与定级派发」）、四个台账 skill 的 `SKILL.md`。

## 触碰路径

```text
skills/_shared/scripts/ledger/ledger.py
skills/_shared/tests/check_task_ledger.py
skills/_shared/tests/test_check_task_ledger.py
skills/_shared/tests/test_workitem_ledger.py
norms/AGENTS-docs.md
norms/agents-defaults.yaml
docs/reference/objects.md
skills/and-workitem-grade/SKILL.md
skills/and-workitem-register/references/ledger-standards.md
```