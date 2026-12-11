# Requirements（草案 · 待人确认分层表态）

> 派生自 change `add-project-audit-system` proposal；分层表态 [必须] 由人确认（draft：aind-iteration-draft 口径）。

- **R-1（P0）** 审计规范唯一权威：`norms/core/AGENTS-audit.md` 承载对象模型（A/B/C + 双重身份 + HEAD 取数）、四谓词、全量检查矩阵（五组 29 格）、循环语义、域外排除、产出边界；checker 守卫（`check_norms` rc=0 已验）
- **R-2（P0）** 审计面收敛：四家合规审计（norm / design / implementation / upstream）保真翻译为格子组并退役；审计面入口闭集 = `aind-project-audit` + `aind-article-validate`；retired-names 登记 + 活跃面 0 命中（`check_skill_contracts` rc=0 已验）
- **R-3（P1）** 执行器 `aind-project-audit`：抽矩阵 → 选格（blocked 停跑入未检查面）→ 机械格跑脚本 / 语义格 AI 判 → 循环对账表五态 + 待登记清单；只读、[禁止] 写台账（SKILL.md 契约章齐备，`check_skill_contracts` 已验）
- **R-4（P1）** 首批机械格可运行：C1 `footer_freshness.py`（F-205 回归一致）、C6 `tag_closeout.py`（46 候选，主干同步免核口径）+ 单测 7 通过
- **R-5（P2）** 台账联动与预算：F-205 / F-206 保持待修；skill 面预算棘轮按合并理由 `--update`（`check_skill_budget` rc=0 已验）

## 分层表态（待人确认）

| 层 | 表态 | 说明 |
|---|---|---|
| 需求层 | 待确认 | R-1/R-2 为本迭代必达；R-3/R-4 为交付主体；R-5 为联动义务 |
| 设计层 | 待确认 | 按 change design.md D1–D12 执行，无偏离 |
| 实现层 | 待确认 | 13/13 任务完成（`openspec status`），全套 checker 绿 |

**最后更新**：2026-12-11
**版本**：1.3.0
