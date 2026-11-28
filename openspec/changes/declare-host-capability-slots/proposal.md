# Proposal

## Why

`host-boundary.md` §五（能力槽位消费映射）自己记着两处缺口：`worktrees` 建删「**未入登记表**」、`scheduled-trigger` / `subagent-orchestration` / 子会话归档通道「**登记表无对应槽位列**」。而 §五 的开头声明「槽位权威 = `inventory-contract.md` §能力登记表」——**声明了权威，权威却没有这些槽位**，形成自指空洞：

- 宿主边界表说「这条能力归宿主，槽位见登记表」，读者按指针去看登记表，找不到该列；
- §六 定「宿主升级 → 登记表收编槽位 → 本表行移动 / 格值升级，顺序不可逆」，但收编这一步从未发生——顺序卡在第一格；
- 消费侧（`F-138` 子会话通道、`F-151` 子会话模型、`D-19` 定时触发）每次立项都要重新论证「这个能力到底有没有」；本次域内三条 change 中 `F-138`（子会话通道）与 `D-19`（回收触发）都卡在这里。

缺口不是「还没补」，而是**登记表声明的槽位集合比实际宿主能力少四类**。宿主侧这些能力是**实际可用且有实证**的（2026-11-27 本会话工具面实测）：

| 槽位 | 宿主实况 | 实证 |
|---|---|---|
| `worktrees` 建删 | 可用（`create_worktree`；删除走 `git worktree remove`） | 本轮派发即用 `git worktree add`；DSH 侧 `create_worktree` 为本会话可用工具 |
| `scheduled-trigger` | 可用（`schedule_create` / `schedule_edit` / `schedule_list` / `schedule_view`） | 本会话工具面可见 |
| `subagent-orchestration` | 可用（`subagent` / `subagent_fork` / `send_message` / `list_agents`） | 本会话工具面可见 |
| 子会话归档通道 | **无**（`archive_session` 对子会话返 `session/not-found`） | F-138 复核 13 条子会话全数失败 |

前三类是「能力存在但未登记」，第四类是「能力确认缺失」——登记表必须同时表达这两件事，否则「N/A」与「未登记」在消费侧不可区分。

## What Changes

- **能力登记表扩列**（`inventory-contract.md` §能力登记表）：`宿主` 表增三列 `worktree_write` / `scheduled_trigger` / `subagent_orchestration`，并增一列 `child_session_archive`；逐宿主填格值。
- **格值形态沿用既有记法**：`读` / `读 + 写` / `tool` / `无（N/A（<宿主> 不支持 <能力>））` / `host-ui` 回退——不新增记法。
- **`dsh` 行据实填**：`worktree_write` = 读 + 建删（`create_worktree` + git 原生移除）；`scheduled_trigger` = `tool`；`subagent_orchestration` = `tool`；`child_session_archive` = `无（N/A（dsh 不支持 子会话归档））`（附 F-138 实证指针）。
- **`opencode` 行据实现状填**：无实证的槽位记 `未验证`，[禁止] 凭空填「可用」。
- **边界表 §五 收编**：两行缺口注记改为指向新列的引用；`worktrees` 行去掉「未入登记表」；`scheduled-trigger / subagent-orchestration` 行改为「见登记表对应列」；子会话通道行改为「登记表 `child_session_archive` = N/A」。
- **变更记录**：`host-boundary.md` 变更记录与 `inventory-contract.md` 履历各记一条收编条目。
- **不变量**：不改 §三 触达区 / §四 非触达区的行集与格值（行集守卫仍绿）；不改 A 表 `object_type` 闭集。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本次为契约两张表的登记面收编，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

## Impact

- `skills/_shared/references/inventory-contract.md`（§DSH 源 → 能力登记表：增 4 列 + 两宿主填格 + 履历）
- `skills/_shared/references/host-boundary.md`（§五 消费映射两行改写 + 变更记录）
- 台账承接：F-160

## 上游引用

- 槽位权威声明与消费点：`skills/_shared/references/host-boundary.md` §五
- 收编顺序不变量：同文件 §六（登记表先于本表）
- 宿主能力实测来源：本会话工具面（`create_worktree` / `schedule_*` / `subagent` / `archive_session`）+ `dev-notes/issues.md` F-138（子会话通道不可用实证）
- 对象模型缺口（不在本 change）：F-151（子会话模型缺类）、D-19（回收触发面）
- 台账承接：F-160

## 触碰路径

```text
skills/_shared/references/inventory-contract.md
skills/_shared/references/host-boundary.md
```
