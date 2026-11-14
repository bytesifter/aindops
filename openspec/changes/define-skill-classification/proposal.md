# Proposal

## Why

当前“skill 分类”有两套互相矛盾的定义：

- [AGENTS-skill.md](norms/AGENTS-skill.md) 仍按 **skill 级**分「流程类 / 能力类 / 入口层」，并写「一个 skill 只承担一种类型，混合者按类型拆分」；
- [mode-schema.md](skills/_shared/references/mode-schema.md) 与 2.x 系统模型写「**类型属于 mode，不属于 skill**；一个 skill = 一组 mode 的包」。

`machine-manage`（3 流程 + 2 能力）、`env-ready`（3 能力）、`ledger`（3 能力）直接违反前者、符合后者。W6 的 `harvest` 也因此被问“是流程还是能力”。

根因是三组概念没分层：

1. **载体 vs 类型**：`skill` / `entry` / `CLI` 是载体；`flow` / `capability` 是类型。
2. **skill 级类型 vs mode 级类型**：类型的最小单位是 mode；skill 只是包。
3. **“串联步骤” vs 流程**：步骤不等于流程；流程的判据是**改变对象状态 + 终态 + 门**。只读多步分析仍是 capability，方法是它的内部方法，不是流程状态机。

本 change 把分类定义收口，并同步规范、docs、skill description 与 checker。**不新增第三类 `procedure`**：capability 允许带方法；若未来“只读多步分析”需要独立语义，另立 change。

## What Changes

- **术语分层（唯一权威）**：
  - **skill** = 载体 / 包（Agent Skills 文件夹 + SKILL.md），不是类型。
  - **mode** = 类型的最小单位；`flow` / `capability`。
  - **flow** = 改变对象状态 + 终态 + 门 + 停止纪律；可编排能力与入口。
  - **capability** = 单格判断 / 输出 / 受控写自身产物，无门、无终态；**可带内部方法**（references 中的步骤 / 检查表）。
  - **entry / CLI** = 其他载体，不是 skill 类型。
- **删除 skill 级类型表**：`AGENTS-skill.md` 的「流程类 / 能力类 / 入口层」表与「一个 skill 只承担一种类型」句；改为「载体与 mode 类型」段，指向 `mode-schema.md` 与 `mode-matrix.md`。
- **修正 `mode-schema.md`**：明确 capability 可带方法；flow 的状态 / 终态 / 门判据；checker 增加 `line` / `path` / `contracts` 校验（当前只查 type / terminal / gate / path 非空）。
- **描述规则**：SKILL.md frontmatter `description` 只说「做什么 / 输入 / 输出 / 反触发」，[禁止] 用「流程类 / 能力类 / 入口层」给 skill 贴类型标签；命中则改写为 mode 表述。
- **docs 同步**：`docs/technical/mode-system.md` / `docs/reference/mode-matrix.md` / `docs/architecture/system-model.md` 术语一致；`mode-matrix` 是 skill × mode 的唯一下游投影。
- **W6 对齐（不实施）**：`harvest` = capability；五轮是**推荐方法**，不是流程硬步骤；W6 的 design/tasks 用 update-change 调整，本 change 不改 W6。
- **与 D-06 的边界**：本 change 只解释“mode 数量 ≠ 类型错误”（mode 由权限路径 / 终态 / 门决定；`machine-manage` 5 mode 是对象生命周期，不是分类错误）；不实施“所有 skill 单 mode 化”。
- **BREAKING**（文档 / 契约层）：skill 级「流程类 / 能力类 / 入口层」标签作废；作者改用 mode 表；checker 收紧。

### 同类问题 / 需求并入（本 change 单写者）

| 项 | 现状 | 并入方式 |
|---|---|---|
| F-40 Q2 | `AGENTS-skill` 死引用 `ops-skills-manual.md` | 本 change 重写该文件时顺修；Q2 记「已修」 |
| F-40 Q4 | `AGENTS-skill` 章号断裂 | 同文件顺修；Q4 记「已修」 |
| F-40 Q5 | 14 / 16 / 17 计数漂移，三处重复改 | 删除 skill 级清单、改指 `mode-matrix`；Q5 记「已修」；W3/W4/W6 的计数任务作废 |
| mode checker | 只查 `type` / `terminal` / `gate` / `path 非空` | 本 change 补 `line` / `path` / `contracts` / 禁 skill 级标签 |
| 17 个 description | 可能含类型标签 / 与 mode 表矛盾 | 本 change 审计，只改冲突项 |
| W6 `harvest` | 分类未定，五轮被写成义务 | 本 change 定 capability；W6 用 update-change 把五轮降为推荐方法 |
| D-06 | “所有 skill 单 mode 化” | 本 change **只定边界 / 解释**，不实施；D-06 记录仍归 W6，W7 不重复登记；D-06 仍为需求 |
| F-40 Q1 | business 层未入根路由 | **不并入**；归 W4 `align-norm-tiers` |
| F-40 Q3 | priority 自相矛盾 | **不并入**；归 F-37 |
| W3 / W4 / W6 计数任务 | 会改 `AGENTS-skill` 计数 | 本 change 取代；三个 change 用 update-change 收敛为「校验 mode-matrix」 |

**F-40 关闭口径**：F-40 在台账中是**一行一个状态**，不能按子项部分关闭。本 change 记录 Q2/Q4/Q5 **已修**；Q1 归 W4、Q3 归 F-37；F-40 保持「待修」，待 Q1/Q3 也关闭后由 master 侧 `and-workitem-ledger` 整条关闭。本 change 只留修复证据，不写 `issues.md`。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 规范 | `norms/AGENTS-skill.md`（删 skill 级类型表，改载体 / mode 类型段；归类清单改指 mode-matrix） |
| 契约 | `skills/_shared/references/mode-schema.md`（定义、方法、checker 规则） |
| docs | `docs/technical/mode-system.md`、`docs/reference/mode-matrix.md`、`docs/architecture/system-model.md` |
| 描述 | 17 个 `SKILL.md` 的 frontmatter `description`（只改含类型标签 / 与 mode 表矛盾者） |
| 检查器 | `skills/_shared/tests/check_skill_contracts.py`（`line` / `path` / `contracts` / 禁 skill 级类型标签） |
| 跨 change | W3（计数 14→16）、W4（Q2/Q4 + 计数）、W6（17 个 + harvest 方法）的对应任务由本 change **取代 / 收敛**：计数清单改指 `mode-matrix`，W6 用 update-change；W3/W4/W6 的 update-change 是 W7 的 follow-up |
| 台账 | F-40 保持「待修」；记录 Q2/Q4/Q5 已修；Q1 归 W4、Q3 归 F-37；全部子项关闭后 master 侧 `and-workitem-ledger` 整条关闭 |
| 测试 | checker 正 / 负样例；docs checker；无运行时行为 |

**风险**：删 skill 级类型表会让 `AGENTS-skill` 的“本仓归类 14 个”清单失效；需与 W3/W4/W6 的计数任务协调，避免三次改同一段。**不新增** `procedure` 类型；若评审认为只读多步分析需要独立类型，另立 change。
