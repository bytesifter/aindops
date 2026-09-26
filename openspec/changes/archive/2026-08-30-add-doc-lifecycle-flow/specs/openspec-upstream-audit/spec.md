# openspec-upstream-audit Specification

## Purpose

定义对 openspec change 的上游引用审计：proposal 须引用三层上游（愿景/架构/技术方案），审计 skill 沿细化链对新生成的 change 做四维检查（存在性/清晰度/粒度/偏差），由用户在 change 生成后手动执行，在实施前发现 change 脱离上游或超出上游设计的问题。

## ADDED Requirements
### Requirement: proposal 上游引用完整性

openspec change 的 proposal.md SHALL 在 Why 或 Impact 中引用其上游三层：① 愿景/路线图（`docs/roadmap.md` 及对应任务 ID）；② 架构文档（`docs/*-architecture.md` 对应章节）；③ 技术方案（`docs/technical/<topic>/`）。技术方案对升级类 change 为必须层；仅常规修正（bugfix 等）允许显式标注"该层不存在"（而非静默忽略）。

#### Scenario: 三层引用完整

- **WHEN** 检查一个 proposal 的上游引用
- **THEN** Why/Impact 引用了愿景（任务 ID）、架构章节、技术方案，无缺失

#### Scenario: 常规修正层缺位

- **WHEN** change 属常规修正且无技术方案层
- **THEN** proposal 明确标注"该层不存在"，审计不判缺失而判"声明缺位但已说明"

### Requirement: 审计四维检查

审计 skill SHALL 对每个新生成的 openspec change 沿细化链做四维检查，并输出每维 通过/缺失/偏差 及依据：

- **存在性**：上游三层（愿景/架构/技术方案）是否都有对应。
- **清晰度**：每层是否比上层更具体（而非重复或模糊）。
- **粒度**：细化粒度是否递增（愿景讲方向→架构讲原则→技术方案讲形态→change 讲改动）。
- **偏差**：change 是否超出或冲突上游设计（change 改了上游未说过的，或上游说了 change 未对齐的）。

#### Scenario: 存在性缺失

- **WHEN** change 无任何上游文档对应（凭空产生）
- **THEN** 审计报告"存在性缺失"，提示先补上游

#### Scenario: 偏差越界

- **WHEN** change 内容超出或矛盾于上游文档（如 change 引入上游未设计的行为、或 design 提移除某能力而 specs/架构未声明）
- **THEN** 审计报告"偏差"，列出越界点与依据，由人决定修复方向

### Requirement: 审计只读不自动修

审计 skill SHALL 只报告问题，不自动修改 change 或上游文档；可提示修复方向（补引用/补上游/更新文档），实际修改由人决策。

#### Scenario: 审计输出报告

- **WHEN** 审计一个 change
- **THEN** 输出四维报告（通过/缺失/偏差 + 依据 + 修复建议），不自动改任何文件
