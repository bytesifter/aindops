# 迭代技术方案：add-project-audit-system

- 分支：feature/add-project-audit-system
- change：`add-project-audit-system`（design 权威 = `openspec/changes/add-project-audit-system/design.md` D1–D12）
- 上游需求：[requirements.md](requirements.md)「需求清单」

## 背景与约束

- 审计资产两层现状：28 checker + 5 审计 skill 全是合规层；发现层空白（F-205 / F-206 首跑实证）
- 四家合规 skill 共享约 80% 骨架；A↔A 谓词空间已被 norm-audit 占大半；catalog 审计面 9 条目膨胀（D-45）
- 约束：只发现不修；不自动登记（台账单写者）；不动 env-* / worktree-audit / feature-assess 流程接线；业界基线为域外排除（2026-12-11 裁决）

## 决策摘要

- **D1–D2** 对象三类（A 架构 / B 迭代 / C 代码，规范双重身份钉死）+ HEAD 取数原则
- **D3–D4** 矩阵 = 六关系位 × 四谓词，`组` 为点名维度；格子字段闭集（含 blocked_by / 沉淀归宿 / 状态）+ 格子唯一归属（P4 自指）
- **D4/D10** 审计面收敛 + 双轨退役：四家 → 格子组 → 单入口 `aind-project-audit`；retired-names 纪律
- **D5** 保真翻译：维度 → 格子 1:1，原引擎随格迁移（八维→N1-N8 / 三关→D1-D3 / 四态→I1-I4 / L 层→U1-U3）
- **D6** 首批脚本 C1 / C6 落 skill scripts；C2 保持命令面 AI 执行
- **D7** 节奏三档，首版不自动挂收口
- **D8** 循环五态对账 + 复审规则 + 状态复用台账
- **D9** 语义格纪律：证据指针 [必须]，T4 / T1 分列
- **D11** 不自动登记（单写者 + 人判面 + 量与查重）
- **D12** env / worktree / assess 四件为流程内嵌判定 / 盘点件，不在审计面

关键取舍与备选否决全录于 change `design.md`「Decisions」表。

## 关键取舍

- 合并 > 并存：净减 4 个 SKILL.md（预算棘轮 --update，理由见 change design.md Migration Plan）
- 翻译保真 > 重设计：附录 A 逐格标"迁移自"，原引擎随格
- 双轨退役：段 1 并存可回滚，段 2 逐家核对后退役

## 下游承接项

- F-205 / F-206 修复另行派发（台账去向列）
- 矩阵复议点：首轮循环后复评 C5 / C11 / C7 / BC1 / C6 口径（见 change design.md Open Questions）

测试义务与分层表态见 [test-plan.md](test-plan.md)；需求判据见 [requirements.md](requirements.md)「判据摘要」。

**最后更新**：2026-12-11
**版本**：1.3.0
