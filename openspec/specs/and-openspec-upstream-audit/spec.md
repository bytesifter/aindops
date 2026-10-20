## Purpose

本项目采用 `and-openspec-upstream-audit` skill（openspec change 上游引用审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-openspec-upstream-audit/references/audit-criteria.md`（随 skill 分发）；L1 上游引用完整性由同目录 `lint.py` 确定性检查。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: proposal 上游引用完整性

openspec change 的 proposal.md SHALL 在 Why 或 Impact 中引用其上游各层；**细化链的层数与各层定义、各层文档的落点、以及哪一层对某类 change 为必须**，SHALL 由审计在运行时经项目根 `AGENTS.md` 定位规范体系后抽取确定。本 spec SHALL NOT 写死任何具体上游文档路径或文件名。仅常规修正（bugfix 等）允许显式标注"该层不存在"（而非静默忽略），缺位声明规则 SHALL 来自抽取的规范。

#### Scenario: 三层引用完整

- **WHEN** 检查一个 proposal 的上游引用
- **THEN** Why/Impact 引用了抽取细化链中的各上游层（及其任务 ID / 章节），无缺失

#### Scenario: 常规修正层缺位

- **WHEN** change 属常规修正且按抽取规则无需某上游层
- **THEN** proposal 明确标注"该层不存在"，审计不判缺失而判"声明缺位但已说明"

### Requirement: 审计四维检查

审计 skill SHALL 对每个新生成的 openspec change 沿**运行时抽取的细化链**做四维检查，并输出每维 通过/缺失/偏差 及依据：

- **存在性**：抽取细化链中的各上游层是否都有对应。
- **清晰度**：每层是否比上层更具体（而非重复或模糊）。
- **粒度**：细化粒度是否递增（方向→原则→形态→改动，具体分层以抽取规则为准）。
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
