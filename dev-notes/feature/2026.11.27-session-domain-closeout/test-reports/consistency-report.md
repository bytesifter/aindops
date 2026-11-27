# change ↔ 代码一致性核对报告（session-domain-closeout）

> 执行：`openspec-verify-change` 能力（CLI 无 `verify` 子命令，按 `verify-standards.md` §四 步骤 4 用 openspec 自带能力）。核对**只读**，不改代码与 change 工件。
> 本报告 [禁止] 作为 `and-feature-admit` 门禁输入（admit 另行重判）。

## 汇总

| change | Completeness | Correctness | Coherence |
|---|---|---|---|
| `restore-session-delete-ownership` | 12/12 任务完成 | Not applicable（`skip_specs: true`，无 delta spec） | 设计遵循 5/5 决策；模式一致 |
| `fix-legacy-lifecycle-instances` | 10/10 任务完成 | Not applicable（同上） | 设计遵循 5/5 决策；模式一致 |
| `declare-host-capability-slots` | 13/13 任务完成 | Not applicable（同上） | 设计遵循 5/5 决策；模式一致 |

## 1. `restore-session-delete-ownership`

**Completeness**：`openspec status` 12/12；三条 change 全部 `[x]`。

**Correctness**：`Not applicable（skip_specs: true）`——本仓 `openspec/` 不设 specs（`AGENTS.md` §六.9），工件为 proposal/design/tasks。

**Coherence — Design Adherence**：

| 决策 | 代码/文本证据 |
|---|---|
| D-1 实删权收回 discard 单 owner | `lifecycle-object-contract.md:90` executor = `and-feature-discard`（单值）；`safety-redlines.md` §三 列举 `admit / discard`，无 tidy |
| D-2 闲置门两面判 | `discard-standards.md` §四 入批门 + 「复验实时 `idle`」；契约 B 表 `requires` 含闲置门 |
| D-3 归属唯一声明位 | A 表 `close_disposition` 含「discard 实删唯一」；B 表同值 |
| D-4 保留 F-94 机制 | `dry_run` 序列、批清单 + 一次授权、`blocked-host` 记法文本未删（`dry_run` 仍 3 处命中） |
| D-5 同文件异小节 | `safety-redlines.md` 仅 §三 一行改动；`norms/flow/governance-standards.md` 仅 §五 |

**Code Pattern Consistency**：新增两个 pytest 用例沿用既有 `ctx` fixture 与 `validate_instance` 直调模式，命名 `test_*`；无新增目录或风格分支。

## 2. `fix-legacy-lifecycle-instances`

**Completeness**：10/10。

**Correctness**：`Not applicable（skip_specs: true）`。

**Coherence — Design Adherence**：

| 决策 | 证据 |
|---|---|
| D-1 归一 + 扩项，不取历史豁免 | 门禁无新增豁免白名单；`check_lifecycle_object_list.py .` rc=0（29 实例） |
| D-2 `blocked-shell` 升格 | `BLOCKED_REASONS` 含该值；`blocked-foo` 仍判红（用例断言 `blocked 原因非法`） |
| D-3 归一限表征层并留痕 | `git diff --numstat` = 22 + 1 行；`evidence` / `state` / `last_action` 未变；tasks 2.3 记录对象 id |
| D-4 写入口径成文 | 契约 §4.4 两条纪律 + 反例禁令 |
| D-5 与同批 change 文件避让 | 本 change 只动契约 §四；§二/§三 由 change 1 动，同一提交内无冲突 |

**Code Pattern Consistency**：用例沿用同一文件既有风格；常量修改为单行集合扩项，未引入新结构。

## 3. `declare-host-capability-slots`

**Completeness**：13/13。

**Correctness**：`Not applicable（skip_specs: true）`。

**Coherence — Design Adherence**：

| 决策 | 证据 |
|---|---|
| D-1 槽位以列表达 | 登记表 9 列（1 + 8），转置未发生 |
| D-2 「无」与「未验证」区分 | `opencode` 行三格 `未验证`；`dsh` 行 `child_session_archive` = `N/A` + 说明段 |
| D-3 opencode 不补猜 | 三格均为 `未验证`，无「可用」类断言 |
| D-4 边界表只改指针 | §五 表体 `tool` / `N/A（dsh` 0 命中 |
| D-5 守卫缺口显式记录 | 登记表表下「无机械守卫」条 + 履历条 |

**Code Pattern Consistency**：纯表文本改动，无代码；列名 snake_case 与既有 `session_archive` / `app-state` 同风格（唯一既有例外为 `app-state`，未改动）。

## 发现（按优先级）

**CRITICAL**：无。

**WARNING**：无。

**SUGGESTION**：

- `lifecycle-object-contract.md` §二 A 表 `generated-file` 的 `consumed_by` = `sync`，但 §三 B 表**无 `sync` 动作**——A→B 悬空。校验器只校实例行 `last_action ∈ B`，不校 A 表 `consumed_by` 是否 ∈ B，故长期未发现。建议：登记台账，修法二选一（B 表补 `sync` 动作 / A 表改指既有动作）。

## 终评

无 CRITICAL；三条 change 的任务完成度 35/35，设计决策逐条有证据。**Ready for archive**（`skip_specs` 使 spec 面核对整体不适用，非跳过未核）。

**最后更新**：2026-11-27
