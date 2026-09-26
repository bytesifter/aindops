## MODIFIED Requirements

### Requirement: 文档产物细化链

程序项目的文档产物 SHALL 沿固定细化链组织：愿景文档（docs/roadmap.md）→ 架构文档（docs/architecture/）→ 技术方案（docs/technical/<topic>/）→ openspec change（proposal/specs/design/tasks）→ 代码。每层 SHALL 比上一层更具体（细化的方向性），上层回答"为什么/怎么做对"，下层回答"怎么实现/改了什么"。技术方案层对升级类 change 为**必须层**：升级迭代 SHALL 生成对应的 `docs/technical/<topic>/` 技术文档（README 总览 + 按需拆篇，引用上游架构章节），不得以 change 的 design.md 临时充当。

#### Scenario: 细化链逐层细化

- **WHEN** 检查一个 openspec change 的上游文档链
- **THEN** 从愿景到 change 逐层存在且每层比上层更具体，无跳级（如直接愿景→change 缺架构/技术方案）

#### Scenario: 升级类 change 无技术方案层

- **WHEN** 一个升级类 change 没有对应的 `docs/technical/<topic>/` 技术文档
- **THEN** 判为技术方案层缺失，须先补技术文档再开工

#### Scenario: 上层缺位时的处理

- **WHEN** 一个 change 的上游（愿景/架构/技术方案）不存在
- **THEN** 先补上游文档再开工，不得凭 change 本身兜底上游意图
