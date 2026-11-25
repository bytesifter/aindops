# 台账契约

## 1. 定位与读者

- **本文**：台账契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/ledger-contract.md`](../../../skills/_shared/references/ledger-contract.md)。
- **读者**：admit / tidy / discard / ledger 作者、治理者。
- **不覆盖**：台账 schema（在 `dev-notes/issues.md` / `backlog.md` 文件头）；定级判据（归 `norms/flow/AGENTS-priority.md`）。

## 2. 对象与生命周期

- 问题 `F-xx`：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(...)`。
- 需求 `D-xx`：`待立项` / `已立项(<change>)` / `暂缓` / 已交付 / 已拒绝。
- 生命周期：发现 / 提出 → 查重 → 定级 → 派发 / 暂缓 → 关闭。派发动作由 `and-workitem-register` 的 `dispatch`（流程）承载：取数 → 人工确认 → 锁定（提交已推送）→ 建树迁入；`已派发` / `已立项` 行「去向」[必须] 记 `承接: <迭代>/<worktree>/<branch>`。
- 定级不是门禁；`P0 + 暂缓` 非法；`暂缓` 必须写复议触发点。

## 3. 环锚

每条 F / D [必须] 带环锚，回答“它从哪个环来、在哪个环关闭”：

| 字段 | 取值 | 用途 |
|---|---|---|
| `loop` | 定义 / 实现 / 环境 / 发布 / 运营 / 全环 | 来源或去向 |
| `phase` | 环内阶段（如定义接受、实现收口、环境回收） | 定位 |
| `source` | 报告 / 审计 / 事故 / 反馈 / 人工 | 证据入口 |
| `close_at` | 环终态 | 何时关闭 |

- 环锚是 F-73 的落点：台账关闭必须能指回产生它的环与终态。
- 需求 D 可以是**能力升级意图**：从定义环进入，经实现环落地，回到定义环固化。
- 跨环条目只保留一个主环锚；其他环作为来源 / 去向记录，不重复计数。

## 4. 单写者

feature 侧只写「实施发现 + 待登记清单」；master 侧（admit / tidy / discard / ledger）统一登记、定级、派发、关闭；派发动作 = ledger 的 `dispatch`（含承接记录与就绪树）。

## 5. 交接（定义 / 实现 ↔ 治理）

qualify 报告待登记清单 → master 侧登记；下游逐条核对已登记 / 合并 / 暂缓，[禁止] 静默丢。定义环的审计 / 评测 / 运营反馈也走同一台账，不另造第二本账。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）、[../loops.md](../loops.md)（五环详情）
