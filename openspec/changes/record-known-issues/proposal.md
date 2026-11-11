# Proposal：record-known-issues

## Why

「实施中发现的问题」目前**没有落点**。规范体系里能承载记录的三个地方都不承担缺陷：

- 验证报告 / 收口报告：是**一次运行的快照**，随分支提交、迭代归档即冻结，没有东西能把它关掉；
- 一致性核对 findings：只覆盖 change↔代码，不含基础设施与流程缺陷；
- 偏差记账：只记步骤三态结局（这一步没做成），不记「哪里坏了」。

后果已经具体发生过：上一轮准出把 F1–F3 三条待修缺陷写进验证报告的自造小节「实施中发现」，而该小节既不在报告模板骨架里，也没有任何 change 承接 —— 归档即丢失归属。同时 `docs/roadmap.md` §七「未完成清单」只记**方向**（待排期的能力），不记**缺陷**（当前坏在哪）。

`norms/` 全目录检索「待修 / 遗留 / 技术债 / 问题台账 / 实施中发现」命中 **0**，即：这个主题在规范里从未被定义过落点。本 change 补的就是这个落点。

## What Changes

- **落点定在 `docs/roadmap.md` §七，新增 `### 7.1 已知问题（状态快照）`**：一张 12 行的表（按**修复面**合并，非按现象拆分），列语义固定为 `编号 | 问题 | 证据（短指针） | 影响 | 状态 | 去向`；编号 `F-xx` 为**稳定引用键**，报告与 change 提问题时一律引此编号。
- **状态词汇四态**：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(<change 或 commit>)`；`暂缓` 行的「去向」列 [必须] 写可判定的复议触发点，无触发点不得入表。
- **表自身定位写死**：状态快照、最后更新日期、不参与任何门禁与验收；判定与关闭以「去向」列为准（roadmap §十 治理约定补一条）。
- **「发现即登记」义务落到两个收口 skill 标准**（`and-feature-qualify/references/verify-standards.md`、`and-feature-admit/references/integration-standards.md`）：运行收尾时，本轮发现的缺陷 [必须] 登记入表或标 `暂缓` + 复议触发点；[禁止] 仅在验证 / 收口报告中留「实施中发现」而不给去向。
- **版控**：`docs/roadmap.md` 版本 1.0 → 1.1、`最后更新` 刷新。

**非目标（本 change 不做）**：修复表中 12 条问题本身（各自去向列指向后续 change）；不新建 `dev-notes/findings/` 一类目录；不引入机器读账本、派生视图或门禁联动（问题表永不阻断流程）。

## Capabilities

> 本仓 `openspec/` 不设 specs（根 `AGENTS.md` §六.9）；本 change 于 `.openspec.yaml` 声明 `skip_specs: true`——本次改的是文档落点与 skill 标准，无 spec 级行为变化。

### New Capabilities

无。

### Modified Capabilities

无。

## Impact

| 面 | 触点 | 量 |
|---|---|---|
| 规划文档 | `docs/roadmap.md`（§七.1 新增表 + §十 治理约定 + 版本 / 最后更新） | 1 文件 |
| skill 标准 | `and-feature-qualify/references/verify-standards.md`（§八 报告要求 + §六 记录义务）、`and-feature-admit/references/integration-standards.md`（§八 收口报告） | 2 文件，各 1 条义务 |
| 守卫 | `check_skill_contracts.py` / `check_norms.py` 回归确认 0 命中 | 只验证，不改 |

无代码、无部署、无 schema 变化；对下游项目无 BREAKING（`docs/roadmap.md` 属本仓参照系，不分发为规则）。

**风险**：问题表放在「稳定参照系」里，日常修复会频繁触发 roadmap 改动 → 以「快照 + 状态以去向为准」的头部声明兜住；关闭操作绑定到去向 change 的完成时刻，而非每次修复即改表。

**上游确认**：`docs/roadmap.md` 属上层参照系，其 §十 治理约定要求「修订经 change 驱动并版本化」——本 change 即该约定要求的载体；`norms/AGENTS-docs.md` §1.8 的文档分层已覆盖 `docs/` 落点，无需新增分类。
