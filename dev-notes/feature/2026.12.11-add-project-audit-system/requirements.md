# 迭代需求：add-project-audit-system

- 分支：feature/add-project-audit-system
- 批次：2026.12.11
- change：`add-project-audit-system`（上游 = `openspec/changes/add-project-audit-system/proposal.md`）

## 需求清单

- **R-1（P0）审计规范唯一权威**：`norms/core/AGENTS-audit.md`（对象模型 A/B/C + 双重身份 + HEAD 取数、四谓词、全量矩阵五组 29 格、循环语义、域外排除、产出边界）
- **R-2（P0）审计面收敛**：四家合规审计保真翻译为格子组并退役（norm→N、design→D、implementation→I、upstream→U）；审计面入口闭集 = `aind-project-audit` + `aind-article-validate`
- **R-3（P1）执行器**：`aind-project-audit`（能力 · 只读发现）——抽矩阵 / 选格 / 机械格脚本 / 语义格 AI 判 / 循环对账表五态 / 待登记清单；只读不写台账
- **R-4（P1）首批机械格**：C1 `footer_freshness.py`（F-205 回归锚）+ C6 `tag_closeout.py`（主干同步免核口径）+ 单测
- **R-5（P2）联动与预算**：F-205 / F-206 保持待修；skill 面预算棘轮按合并理由 `--update`

## 优先级

R-1 = R-2 = P0（本迭代存在理由）；R-3 = R-4 = P1（交付主体）；R-5 = P2（联动义务）。

## 判据摘要

- R-1：`check_norms.py .` rc=0；模态三档合规
- R-2：`check_skill_contracts.py` rc=0（retired-names 活跃面 0 命中）；`check_core_snapshot` / `check_skill_copy_sync` rc=0
- R-3：`check_skill_contracts` 章结构 / mode / 入口锚点 0 命中
- R-4：单测 7 通过；C1 实跑与 F-205 四篇逐条一致（回归锚）
- R-5：`check_skill_budget.py` rc=0（--update，理由见 change design.md Migration Plan）；台账 F-205 / F-206 保持待修

技术决策与取舍见 [design.md](design.md)「决策摘要」；测试义务见 [test-plan.md](test-plan.md)「分层表态」。

## 下游承接项

- F-205 / F-206 修复：按台账「去向」列另行派发（`refresh-doc-footer-freshness` / `ledger-reversal-linkage`，均拟立）
- 矩阵复议点：C5 / C11 与 N1 盘点、C7 白名单、BC1 立废、C6 tag 口径（首轮循环后复评）

**最后更新**：2026-12-11
**版本**：1.3.0
