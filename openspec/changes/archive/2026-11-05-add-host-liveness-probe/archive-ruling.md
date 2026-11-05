# 归档裁定：add-host-liveness-probe

- 裁定：**delta 不应用（--skip-specs）**——归档时刻为 2026-11-05，由 and-feature-admit 准入收口作出。
- 本 change 的 specs/ delta 目标 capability（and-localenv-govern）**主 spec 不存在**：本仓 specs 层已由已归档 change `remove-specs` 退役，openspec 仅作变更工作台、不设 specs（权威依据：根 AGENTS.md §六.9）。属 integration-standards.md §五「delta 目标 capability 已退役」三态中的**被取代**。
- delta 所述行为已在 master 落地，权威面为 skill 随包文件：
  - `skills/and-localenv-govern/SKILL.md`：存活探针声明面（probe_roots / probe_depth / probe_budget_seconds）与孤儿候选义务（只建议不删除、检测点副作用告警）。
  - `skills/and-localenv-govern/references/cleanup-standards.md`：探针执行的清理侧契约。
  - 实现提交：fa64c0c（feat localenv-govern 新增主机存活探针观测通道）、cb892f9（本地镜像副本同步）。
