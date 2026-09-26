## MODIFIED Requirements

### Requirement: 跨项目可用

校验器 SHALL 可校验所有项目的技术文章，包括文档项目（.pd-notebook）的正式文章与程序项目的宣传文章，不受项目类型限制。

#### Scenario: 文档项目文章可校验

- **WHEN** 在文档项目中对 articles/ 下的正式文章执行校验
- **THEN** 校验器 SHALL 正常运行并输出报告

### Requirement: 校验依据来源

校验器的判定标准 SHALL 以横切层文章规范 `article-norm` 为权威依据（运行时从规范文本抽取）；评分权重与 S/A/B/C 分级为校验器自身的评分透镜，不属于规范要求。skill 本次不重构执行方式，仅声明其判定标准依据 `article-norm` 规范。

#### Scenario: 判定标准依据规范

- **WHEN** 校验器执行 L2 内部质量与 L3 事实核查
- **THEN** 其判定标准 SHALL 与 `article-norm` 规范的对应要求一致（类型骨架/内容质量/事实纪律/红线/事实核查）

#### Scenario: 评分独立于规范

- **WHEN** 校验器输出四维加权评分与 S/A/B/C 分级
- **THEN** 该评分体系 SHALL 属于校验器自身的评分透镜，不写入文章规范
