## MODIFIED Requirements

### Requirement: proposal 上游引用完整性

openspec change 的 proposal.md SHALL 在 Why 或 Impact 中引用其上游三层：① 愿景/路线图（`docs/roadmap.md` 及对应任务 ID）；② 架构文档（`docs/architecture/` 对应章节）；③ 技术方案（`docs/technical/<topic>/`）。技术方案对升级类 change 为必须层；仅常规修正（bugfix 等）允许显式标注"该层不存在"（而非静默忽略）。

#### Scenario: 三层引用完整

- **WHEN** 检查一个 proposal 的上游引用
- **THEN** Why/Impact 引用了愿景（任务 ID）、架构章节、技术方案，无缺失

#### Scenario: 常规修正层缺位

- **WHEN** change 属常规修正且无技术方案层
- **THEN** proposal 明确标注"该层不存在"，审计不判缺失而判"声明缺位但已说明"
