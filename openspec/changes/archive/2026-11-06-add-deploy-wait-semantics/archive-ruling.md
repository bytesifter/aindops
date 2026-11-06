# 归档裁定：add-deploy-wait-semantics

- 裁定：**delta 不应用（skip_specs）**——归档时刻为 2026-11-06，由 and-feature-admit 准入收口作出。
- 本 change 声明 `skip_specs: true`：本仓 specs 层已由已归档 change `remove-specs` 退役，openspec 仅作变更工作台、不设 specs（权威依据：根 AGENTS.md §六.9）。属 integration-standards.md §五「delta 目标 capability 已退役」三态中的**被取代**。
- delta 所述行为已在 master 落地（合并提交 `09c5c66`，无冲突），不以 spec 形态承载，权威面为 norms/：
  - 等待类动作早失败义务与判定权威边界：`norms/AGENTS-deploy.md` §3.3。
  - 术语同步：`norms/AGENTS-glossary.md`。
- 关联分支 `feature/add-deploy-wait-semantics`（tip `b1f91d3`）已合并 master；分支派生对象回收结果（目标机 worktree / ns / 镜像 tag / 本地 worktree / 本地分支）详见本次收口报告。
