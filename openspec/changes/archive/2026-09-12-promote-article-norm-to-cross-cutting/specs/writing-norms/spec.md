## MODIFIED Requirements

### Requirement: 层1只管写作，校验独立

层1规范 SHALL 仅约束写作规划与文章写作；它 SHALL NOT 改变 validate-article 校验 skill 的自包含性，也 SHALL NOT 要求 validate-article 引用本规范文件。层1与校验层允许内容重叠但各自独立维护。

#### Scenario: 校验 skill 不受层1影响

- **WHEN** 新增或修改层1规范
- **THEN** validate-article skill SHALL 保持自包含，无需依赖本规范文件

### Requirement: 三层模型一致性

层1规范 SHALL 明确三层职责：层1规范（写作规划 + 文章规范）约束写作；层2规划（写作规划文档）遵循层1；层3校验（validate-article）校验成品文章。层1 SHALL 说明这三层关系，使写作与校验围绕同一套文章质量标准。

#### Scenario: 三层职责明确

- **WHEN** 阅读层1规范
- **THEN** 该规范 SHALL 清晰说明层1（规范）/层2（规划）/层3（校验）的职责与一致性

### Requirement: 文章规范归属横切层

层1文章规范 SHALL 归属于**横切层**，适用于所有项目的 articles/ 类文章（文档项目正式文章与程序项目宣传文章）。文章内容质量要求、事实纪律、发布红线、事实核查纪律等要求 SHALL 由 `article-norm` 能力承载，本能力（writing-norms）保留写作规划规范部分。

#### Scenario: 文章规范跨项目适用

- **WHEN** 文档项目（.pd-notebook）或程序项目撰写 articles/ 类文章
- **THEN** 均 SHALL 遵循 `article-norm` 能力的文章规范要求

#### Scenario: 规范职责划分

- **WHEN** 检查 writing-norms 与 article-norm 的职责边界
- **THEN** writing-norms 承载写作规划规范（系列定位/元信息/文章清单/大纲/公式/优先级）；article-norm 承载文章本身的质量规范（结构公式/类型骨架/事实纪律/内容质量/红线/事实核查）
