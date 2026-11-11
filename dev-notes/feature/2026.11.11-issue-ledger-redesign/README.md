# 迭代索引：issue-ledger-redesign

把问题台账从 `docs/roadmap.md` §7.1 迁出为 `dev-notes/issues.md` **单文件常驻台账**：补常驻页规则、单写者与关闭复核、存量 28 条迁移、最小 checker，使 roadmap 回到纯方向文档。落地契约见 `../../openspec/changes/issue-ledger/`。

## 产物索引

- 三件套：`requirements.md`（R-1~R-5）/ `design.md`（D1-D5 决策摘要）/ `test-plan.md`（分层表态 + 通过标准）
- 台账：`../issues.md`
- 落地契约：`../../openspec/changes/issue-ledger/`（proposal / design / tasks）

**批次**：2026.11.11
**change 清单**：issue-ledger
**内容面**：code
**分支**：feature/issue-ledger-redesign

> 注：`**分支**` 为**兼容注记**（入口迭代解析器仍按它定位迭代目录与证据落点），规范按「旧行读入忽略」处理，不参与迭代身份判定（身份由 `**批次**` + `**change 清单**` 声明）。

