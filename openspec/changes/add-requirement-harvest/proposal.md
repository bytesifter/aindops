# Proposal

## Why

规划目前是“问题驱动 + 对话驱动”：`issues.md` / `backlog.md` 收缺陷与方向，但 **docs / norms / code 的声明差距**没有固定采集入口。W4/W5 是在会话里读 docs 才发现的（business 层不在根路由、CLI 组合根纯指针、`.dsh` 三层混装），说明缺少一个可重复的“需求采集”能力。

同时，本 change 记录一条 D-06 候选：**所有 skill 拆成单 mode**。当前 16 skill / 27 mode；10 个单 mode、3 个双 mode、2 个三 mode、1 个五 mode（`and-machine-manage`）。这条需求与 2.x D3“不拆 machine-manage / env-ready”冲突，量级约等于把 16 skill 扩成 27 skill；它应作为需求台账项登记、定级、再决定拆不拆，而不是塞进某个窄 change。

本 change 只做两件事：
- **A**：新增 `and-requirement-harvest` 单 mode 能力（五轮需求采集）；
- **B**：把 D-06 的证据与去向固定在同一 change 内，登记动作交 master 侧 `and-workitem-ledger`（feature worktree [禁止] 改 `dev-notes/backlog.md`）。

## What Changes

- **新增 skill `and-requirement-harvest`**（第 17 个 `and-*`，知识线，单 mode `harvest`，能力，`observe→assess`，无终态 / 无门 / 契约 report）。
- **五轮核对**：真实度（docs 版本 / 链接 / 状态）→ 意图（charter / architecture / technical 的能力声明）→ 现实（code / skills 兑现）→ 台账（D/F 查重）→ 变更映射（现有 change 覆盖矩阵）。
- **只读**：不改 docs、不写 `dev-notes/` 台账、不发明需求；输出报告与 D/F 候选，交 `and-workitem-ledger` 登记。
- **报告落点**：`dev-notes/analysis/<YYYYMMDD>-requirements-harvest/report.md`（analysis 动作，不新增报告类型）。
- **D-06 候选记录**：在本 change 的 `proposal` / `design` 固定证据与去向；不写 `backlog.md`，不实现“单 mode 化”。
- **docs 投影**：`docs/reference/mode-matrix.md` 加 harvest 行；W7 已合并，`norms/AGENTS-skill.md` 不再维护 skill 级计数 / 归类清单；本 change 不改 `AGENTS-skill` 计数。
- 无 **BREAKING**：新增 skill；不改现有 skill 行为；不改 docs 规则正文。

## Capabilities

### New Capabilities

不适用：本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9），本 change 于 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

不适用（同上）。

## Impact

| 面 | 触点 |
|---|---|
| 新 skill | `skills/and-requirement-harvest/SKILL.md`、`references/harvest-standards.md` |
| 报告 | `skills/and-requirement-harvest/references/harvest-report.md`（结构示例） |
| docs | `docs/reference/mode-matrix.md`、`docs/user-guide/operator.md`（可选入口说明） |
| 规范 | `norms/AGENTS-skill.md`：不改计数 / 清单（W7 已收口） |
| 检查器 | 运行 W7 已有 `check_skill_contracts.py`（mode 表 / line / path / contracts）；`check_docs.py`（模式矩阵）；不编辑 checker |
| 台账 | **仅** D-06 候选：`dev-notes/backlog.md` 由 master 侧 `and-workitem-ledger` 登记；本 change 不改该文件 |
| 测试 | `check_skill_contracts` + 报告结构断言 + docs checker；无代码单测 |

**依赖**：W7 已合并（载体与 mode 类型 / checker / description 规则）；W6 只加 `mode-matrix` 第 17 行，不改 `AGENTS-skill` 计数 / 清单，不再依赖 W3/W4 计数。**风险**：第 17 个 skill 增加命令面；D-06 若被误当本 change 交付，会导致 16→27 skill 的大重构——本 change 只记录、不实施。

## Related demand（D-06，待 master 登记）

| 项 | 内容 |
|---|---|
| 需求 | 所有 skill 拆成单 mode（或建立 mode 预算：>3 触发对象复核） |
| 证据 | 当前 16 skill / 27 mode；10 单 / 3 双 / 2 三 / 1 五；唯一 >3 为 `and-machine-manage`（3 flow + 2 cap） |
| 冲突 | 2.x D3 明确“不拆 machine-manage / env-ready（拆只增命令面）” |
| 量级 | 全拆约 27 skill；子对象拆（machine lifecycle / control）约 17 skill、最大 mode 3 |
| 去向 | master worktree `and-workitem-ledger` 的 `register` + `grade`；本 feature worktree [禁止] 改 `backlog.md` |
| 状态 | 本 change 固定证据与去向；登记结果由 master 侧报告留痕 |
