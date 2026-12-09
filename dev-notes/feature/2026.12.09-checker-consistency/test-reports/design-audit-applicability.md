# 设计审计面适用性判定（样例 · 判据自检）

> 本文件是 `define-audit-face-applicability` 的**判据自检样例**，不是正式设计审计报告；正式报告由 `aind-design-audit` 在判据为 `适用` 时产出。

- 对象：迭代 `2026.12.09-checker-consistency`（design 面）
- 时刻：2026-12-09
- 判据指针：`skills/aind-design-audit/references/audit-standards.md` §适用范围「审计面适用性（三态）」；`skills/aind-design-audit/SKILL.md`「[义务] 适用性结论」

## 适用性结论

`未命中`（skip）

## 依据

- **层存在性**：`docs/architecture/`、`docs/technical/` 均存在 → 设计文档层存在，**不构成 `不适用`**（`不适用` 仅在该层不存在、声明缺位时成立）。
- **本轮 diff 文件面**（merge-base `d2bb387d`..HEAD + 未提交改动）：
  - `openspec/changes/{align-governance-report-shape,define-audit-face-applicability,extend-machine-pin-scope,guard-norm-fact-claims}/**`
  - `dev-notes/feature/2026.12.09-checker-consistency/README.md`
  - `skills/_shared/templates/governance-report.md`、`skills/_shared/templates/reports/governance.md`
  - `skills/_shared/tests/{test_check_report_schema.py,test_governance_report_template.py}`
  - `skills/aind-design-audit/{SKILL.md,references/audit-standards.md}`
  - `docs/**` 命中数 = **0**
- **结论**：该层存在但本轮未触碰 → `未命中`，处置 `skip`；[禁止] 记为 N/A。

## 反向对照（防误用）

| 情形 | 应判 | 本样例 |
|---|---|---|
| 层不存在、声明缺位 | `不适用`（引缺位依据） | 不成立（层存在） |
| 层存在、本轮未触碰 | `未命中`（skip） | **本样例** |
| 「docs 仅为参照系」作豁免 | 不合法（无本面判据支撑） | 不通过 |
