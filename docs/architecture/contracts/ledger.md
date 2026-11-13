# 台账契约

## 1. 定位与读者

- **本文**：台账契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/ledger-contract.md`](../../../skills/_shared/references/ledger-contract.md)。
- **读者**：admit / tidy / discard / ledger 作者、治理者。
- **不覆盖**：台账 schema（在 `dev-notes/issues.md` / `backlog.md` 文件头）；定级判据（归 `norms/AGENTS-priority.md`）。

## 2. 对象与生命周期

- 问题 `F-xx`：`待修` / `已派发(<change>)` / `暂缓` / `已关闭(...)`。
- 需求 `D-xx`：`待立项` / `已立项(<change>)` / `暂缓` / 已交付 / 已拒绝。
- 生命周期：发现 / 提出 → 查重 → 定级 → 派发 / 暂缓 → 关闭。
- 定级不是门禁；`P0 + 暂缓` 非法；`暂缓` 必须写复议触发点。

## 3. 单写者

feature 侧只写「实施发现 + 待登记清单」；master 侧（admit / tidy / discard / ledger）统一登记、定级、派发、关闭。

## 4. 交接（S2 治理 ↔ 交付）

qualify 报告待登记清单 → master 侧登记；下游逐条核对已登记 / 合并 / 暂缓，[禁止] 静默丢。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[README.md](README.md)（契约族导航）、[../system-model.md](../system-model.md)（系统模型）
