# 2026.11.12 wire-priority-contract-consumers 迭代索引

本迭代承载「优先级契约消费方接线」：判据记法改评分独立列（F-34 裁决落判）、台账 22 行迁移、台账守卫 9 列同步与记法断言、四收口标准指针接线。

- 执行场地：worktree `.agents/worktrees/feature/wire-priority-contract-consumers`，分支 `feature/wire-priority-contract-consumers`。
- 承载 change：`wire-priority-contract-consumers`（`openspec/changes/wire-priority-contract-consumers/`）。
- 落地证据：本迭代 `test-reports/` 落守卫套件输出（pytest 全量 / check_norms / check_issue_ledger）。
- 迭代与 worktree / 分支不绑定：分支名只作执行场地，迭代身份由下方清单声明。
- 证据寻址默认落在本目录 `test-reports/`；入口未命中时回落根 `dev-notes/test-reports/<feat_dir>/`。

**批次**：2026.11.12
**change 清单**：wire-priority-contract-consumers
**内容面**：norm
**分支**：feature/wire-priority-contract-consumers

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位 `test-reports/`，见台账 F-02），不参与迭代身份判定。
> 注：内容面记 `norm`——本轮材料面为判据正文 + 台账数据 + 守卫脚本 + 四 skill 标准指针；设计结论全部在 change design（D1–D8 + 校准补遗），本迭代三件套按图施工。
