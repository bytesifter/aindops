# Proposal

## Why

`check_lifecycle_object_list.py` 对**存量** `lifecycle.json` 实例持续报红，master 树同态复现（2026-11-27 本 worktree 实测 rc=1），使 C 表闭集门禁对历史实例永久红，每轮准出须人工判定「红属存量、与本轮无关」——真缺陷信号被存量噪音淹没。

实测红项构成（本次复核，与登记时证据已漂移）：

| 文件 | 红项 | 成因 |
|---|---|---|
| `dev-notes/feature/2026.11.25-evidence-reclaim-chain/lifecycle.json` | 22 | `next_action: "-"` 破折号占位 21 处；`feature-branch` 的 `owner: machine`（A 表声明 `repo`）1 处 |
| `dev-notes/feature/2026.11.25-closeout-gate-consistency/lifecycle.json` | 2 | `feature-branch` 的 `owner: machine` 1 处；`blocked: "blocked-shell"`（闭集外值）1 处 |

合计 24 处 / 2 个文件。**案内更正**：台账 F-159 记「docs-restructure 实例 17 处」，该文件现已通过；红项已迁移到上述两个迭代目录，登记证据需随之更新。

三个成因的性质不同：

- `next_action: "-"` 是**语义无损的占位符**（表示「无下一步」），但写成字面破折号，使「是否已推进」无法机械判定；
- `owner: machine` 与 A 表声明**直接矛盾**（`feature-branch` 的 A 行 owner = `repo`）——这是**错的**，不是缺项；
- `blocked: "blocked-shell"` 描述真实状态（空壳目录被进程占用、可退避重试），但**闭集里没有这一项**——这是**契约缺项**，不是数据缺陷。

混在一起按「数据脏」处理会得出错误修法：把 `blocked-shell` 强行改成 `blocked-env` 会丢失「可退避重试 vs 环境不可用」的语义，而该状态在本仓反复出现（F-182 同款场景）。

## What Changes

- **契约闭集扩项**：`lifecycle-object-contract.md` §四（C 表）增 `blocked-shell` 合法原因，语义 = 载体被进程占用、可退避重试；与 `blocked-env`（环境不可用）、`blocked-host`（宿主通道缺失）、`blocked-human`、`blocked-policy` 并列。
- **写入口径成文**：同节补一句——无下一步动作 [必须] 写 `null`，[禁止] 用 `-` 等占位符；`owner` / `lifetime` 与 A 表对齐的义务指针。
- **存量数据归一（仅表征层）**：21 处 `next_action: "-"` → `null`；2 处 `feature-branch` 的 `owner: machine` → `repo`（按 A 表）。`blocked-shell` **不改**（闭集扩项后即合法）。
- **门禁同步**：`check_lifecycle_object_list.py` 的 `BLOCKED_REASONS` 增 `blocked-shell`；用例补两态（合法值过、闭集外值红）。
- **证据更正**：台账 F-159 的证据列在关闭时按本次实测更新（红项分布已变，原「17 处」失效）。

## Capabilities

本仓 `openspec/` 不设 specs（见 `AGENTS.md` §六.9），本次为契约闭集与工具面变更，无 spec 级行为声明；`.openspec.yaml` 置 `skip_specs: true`。

## Impact

- `skills/_shared/references/lifecycle-object-contract.md`（§四 `blocked` 闭集与写入口径）
- `skills/_shared/tests/check_lifecycle_object_list.py`（`BLOCKED_REASONS` 增项）
- `skills/_shared/tests/test_check_lifecycle_object_list.py`（两态用例）
- `dev-notes/feature/2026.11.25-evidence-reclaim-chain/lifecycle.json`（22 处表征归一）
- `dev-notes/feature/2026.11.25-closeout-gate-consistency/lifecycle.json`（1 处 owner 归一；`blocked-shell` 保留）
- 台账承接：F-159

## 上游引用

- 对象 / 寿命 / 归属语义权威：`skills/_shared/references/lifecycle-object-contract.md` §二 A 表（`feature-branch` 行 owner = `repo`）
- C 表一行一对象与闭集：同文件 §四
- 门禁实现：`skills/_shared/tests/check_lifecycle_object_list.py`（`BLOCKED_REASONS` / `OWNERS` / `STATES` 常量）
- 存量红项来源：`dev-notes/feature/2026.11.26-align-norm-four-layers/test-reports/qualify-report.md`（首轮记「存量与本轮无关」）
- 台账承接：F-159

## 触碰路径

```text
skills/_shared/references/lifecycle-object-contract.md
skills/_shared/tests/check_lifecycle_object_list.py
skills/_shared/tests/test_check_lifecycle_object_list.py
dev-notes/feature/2026.11.25-evidence-reclaim-chain/lifecycle.json
dev-notes/feature/2026.11.25-closeout-gate-consistency/lifecycle.json
```
