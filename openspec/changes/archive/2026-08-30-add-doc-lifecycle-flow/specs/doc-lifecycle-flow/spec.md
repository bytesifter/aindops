# doc-lifecycle-flow Specification

## Purpose

定义程序项目中文档产物的生命周期流程：愿景→架构→技术方案→openspec change→代码的细化链。升级从最早的愿景开始、逐层向下细化到技术文档，然后才生成 change，保证文档产物从抽象到具体逐层细化，不跳级、不凭空产生。

## ADDED Requirements
### Requirement: 文档产物细化链

程序项目的文档产物 SHALL 沿固定细化链组织：愿景文档（roadmap/北极星）→ 架构文档（docs/*-architecture.md）→ 技术方案（docs/technical/<topic>/）→ openspec change（proposal/specs/design/tasks）→ 代码。每层 SHALL 比上一层更具体（细化的方向性），上层回答"为什么/怎么做对"，下层回答"怎么实现/改了什么"。技术方案层对升级类 change 为**必须层**：升级迭代 SHALL 生成对应的 `docs/technical/<topic>/` 技术文档（README 总览 + 按需拆篇，引用上游架构章节），不得以 change 的 design.md 临时充当。

#### Scenario: 细化链逐层细化

- **WHEN** 检查一个 openspec change 的上游文档链
- **THEN** 从愿景到 change 逐层存在且每层比上层更具体，无跳级（如直接愿景→change 缺架构/技术方案）

#### Scenario: 升级类 change 无技术方案层

- **WHEN** 一个升级类 change 没有对应的 `docs/technical/<topic>/` 技术文档
- **THEN** 判为技术方案层缺失，须先补技术文档再开工

#### Scenario: 上层缺位时的处理

- **WHEN** 一个 change 的上游（愿景/架构/技术方案）不存在
- **THEN** 先补上游文档再开工，不得凭 change 本身兜底上游意图

### Requirement: change 开工前上游确认

每个 openspec change 开工前 SHALL 确认其上游文档链：升级类迭代 SHALL 从最早的愿景层开始，逐层向下（愿景→架构→技术文档），技术文档完成后才生成 change；并定位 change 对应的愿景任务 ID、架构章节与技术方案。上游存在但未随变更同步时，change 的 tasks SHALL 包含同步上游文档的任务。

#### Scenario: 升级逐层向下

- **WHEN** 启动一次升级迭代
- **THEN** 先更新愿景（roadmap 任务），再逐层细化架构与技术文档，技术文档完成后才生成 change

#### Scenario: 上游已存在

- **WHEN** 开始实施一个 change，且其愿景/架构/技术方案上游已存在
- **THEN** change 的 tasks 包含上游同步任务（若变更影响上游内容）

#### Scenario: 上游未同步

- **WHEN** 变更会影响上游文档内容但上游未更新
- **THEN** change 的 tasks 包含上游文档同步任务，归档前上游须一致
