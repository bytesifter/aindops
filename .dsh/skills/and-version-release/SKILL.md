---
name: and-version-release
version: 0.0.0
description: "【占位·未实现】发布能力（未来规划）。本 skill 尚未实现；被调用时[必须]立即停下并报告「and-version-release 尚未实现，属未来规划」，不执行任何动作。反触发：集成收口（走 and-feature-admit）、开发后验证（走 and-feature-qualify）、环境看管（走 and-env-tidy）。"
metadata:
  requires:
    bins: []
---

# and-version-release 发布（占位 · 未实现）

本 skill 为**未来规划占位**，当前**未实现**。`[禁止]` 将其当作可用能力执行。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `release` | 流程 | 交付 | gate→execute | 已发布 | 发布审批 | — |

## 状态

- **未实现**。被调用时 `[必须]` 立即停下并报告「and-version-release 尚未实现，属未来规划」，`[禁止]` 执行任何动作（不改文件、不跑命令、不碰集群）。

## 未来职责（草案，非本次实现）

- master 的**发布**：版本号决策 / tag（`v<主>.<次>.<补>`）/ 发布物。与 `and-feature-admit` 的边界待该能力实现时定（本 change 将「发布动作」暂留 `and-feature-admit`，本 skill 未来只管版本 / tag）。
- **生命周期契约**（`../_shared/references/lifecycle-object-contract.md`）：本 skill 未来只承担 `release` 阶段的 `release` 动作——只消费 `durable` 对象（master-commit / durable image），产生 `released`（release-artifact / tag）；**是 admit 之后的旁路**，不参与 admit 主链，[禁止] 参与临时对象回收。

## 边界

- 不做集成收口（归 `and-feature-admit`）、不做开发后验证（归 `and-feature-qualify`）、不做环境看管（归 `and-env-tidy`）、不参与生命周期 `reclaim` / `handoff`（归 admit）。

**最后更新**：2026-11-15
**版本**：0.0.0（占位）
