# 迭代需求：complete-stacked-change-triads

> 上游：`../../openspec/changes/complete-stacked-change-triads/proposal.md`（Why / What Changes 全文）
> 技术方案：`../proposals/complete-stacked-change-triads/README.md`；测试计划：`../test-plans/complete-stacked-change-triads/README.md`
> 最后更新：2026-11-06

## 需求清单

| 序号 | 需求 | 优先级 | 判据摘要 |
|------|------|--------|----------|
| R-1 | per-change 问责簿记齐备：堆叠分支携带的每个 change（含簿记 change 自身）在 `dev-notes/{requirements,proposals,test-plans}/` 下以 change 名为键各有一套三方案，分支键与 change 键共存 | P0 | `worktree_merge_check.py` `docs_triad('<change名>')` 对分支携带的每个 change 四项全 ok（requirements / proposals / test-plans 存在且非空壳、cross_refs ok、reasons 空） |
| R-2 | 测试计划表态机器可读：每份 per-change 测试计划带 `test-stances` 表态段，三态显式且 not_needed 理由非空 | P0 | `extract_declared_stances` 解析无错（error None）；层缺失视同全层 needed、沉默从严（`norms/AGENTS-test.md` §1.3） |

## 判据明细

- **R-1 的机械面**：`docs_triad` 按 change 名逐键独立读——①③④（初版 9 个文件）与⑤ 自身（范围扩展追加 3 个文件，即本三方案）合计 12 个簿记 README。⑤ 无堆叠母本，为**独立迭代视图**（上游 = 本 change 的 proposal / design 全文），内容不超出 proposal 范围。
- **R-1 的语义面**：视图与 change 产物对齐——提取自 proposal「Why / What Changes / 范围排除」与 design D1~D5，[禁止] 引入 change 产物之外的新需求或新决策（与 design.md D1 单源约束同类纪律）。
- **R-1 的拦截闭环**：admit 第三轮（报告 `dev-notes/governance/20261106-114132.md`）按 change 键将⑤ 自身列入未合并（三方案三缺 + 无表态段）——per-change 键门禁对簿记 change 自身同样生效（递归），本三方案使该拦截的事实基础消失。
- **R-2 的机器面**：⑤ 为纯文档簿记 change，三层表态 not_needed 各带非空理由（运行时行为零增量；norms / 契约检查器在分支级静态守护，不依赖本表态、不构成计划义务）。
