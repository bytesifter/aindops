# 归档裁定：wire-test-plan-gate

- 裁定：**delta 不应用（--skip-specs）**——归档时刻为 2026-11-05，由 and-feature-admit 准入收口作出。
- 本 change 的 specs/ delta 目标 capability（and-feature-admit、and-feature-qualify）**主 spec 不存在**：本仓 specs 层已由已归档 change `remove-specs` 退役，openspec 仅作变更工作台、不设 specs（权威依据：根 AGENTS.md §六.9）。属 integration-standards.md §五「delta 目标 capability 已退役」三态中的**被取代**。
- delta 所述行为已在 master 落地，不以 spec 形态承载，权威面为 norms/ 与 skills/ 随包文件：
  - 计划表态门禁：`skills/_shared/worktree_merge_check.py`（plan_text_of / extract_declared_stances / plan_source 输出）+ `norms/AGENTS-test.md` §1.3 机器读表态段（```test-stances fence、三态语义、沉默从严）。
  - qualify 侧计划读面与指纹口径：qualify SKILL/verify-standards 及引擎 FINGERPRINT_EXCLUDES（test-plans 留在指纹内的立法理由见引擎注释）。
- 合并冲突处置留痕：wire 分支引擎增量（指纹三剔除）与 master 较新立法冲突，经用户确认取 master 侧（保留 docs_triad 与「证据指纹必须覆盖含计划的树」立法）。
