# Spec Delta

## ADDED Requirements

### Requirement: 源注册与选择

校验器 SHALL 通过随 skill 部署的源注册表配置校验源；注册表 SHALL 至少包含一个类型为 `local` 的本地规范源，并可包含任意数量的类型为 `url` 的外部规范/评分网页源。校验器 SHALL 支持按源名选择执行子集，并 SHALL 支持选择全部已注册源（本地规范源 + 所有 URL 源）。未指定源时 SHALL 默认仅执行本地规范校验。每个被选中的源 SHALL 独立执行完整校验并产出独立报告；多源运行时 SHALL NOT 将各源结果混合、加权汇总或合并为单一结论。

#### Scenario: 默认本地规范校验

- **WHEN** 用户调用校验器且未指定源
- **THEN** 校验器 SHALL 仅基于本地规范执行校验，报告不含任何外部评分

#### Scenario: 选择外部源

- **WHEN** 用户指定一个已注册的 URL 源（如 `--sources csdn`）
- **THEN** 校验器 SHALL 抓取该源文本，依据其内容执行校验，并在源定义了评分元数据时打分

#### Scenario: 全平台审计

- **WHEN** 用户选择全部已注册源（如 `--sources all`）
- **THEN** 校验器 SHALL 为本地规范源与每个已注册 URL 源各产出一份独立报告，报告之间不混合分数、不汇总

### Requirement: 外部源评审打分

校验器 SHALL 在外部源评审时，仅当源文本自身定义了评分元数据（维度权重 / 分级阈值 / 扣分规则）时才计算分数；评分元数据 SHALL 与规则一同从源文本抽取，SHALL NOT 由校验器内置或臆造。无法从源文本抽取到评分元数据的源 SHALL 仅输出 findings 报告、不输出分数。每份带分数的报告 SHALL 标注所用源名、来源版本/抓取时间；分级含义 SHALL 遵循源自身定义，SHALL NOT 由校验器附加「可直接发布」等非源语义。

#### Scenario: 源定义权重时打分

- **WHEN** 所选源文本含维度权重与分级阈值（如 CSDN 标注专家质量判定标准）
- **THEN** 校验器 SHALL 按抽取到的权重计算得分，并在报告中标注源名与来源版本

#### Scenario: 源无评分元数据时不打分

- **WHEN** 所选源文本只定义规则、不含权重或分级（如掘金社区内容规范）
- **THEN** 校验器 SHALL 只输出 findings 报告，不输出分数或等级

#### Scenario: 源抓取失败降级

- **WHEN** 某 URL 源抓取失败或无法解析出规则
- **THEN** 校验器 SHALL 在该源报告中标注抓取/抽取失败，SHALL NOT 阻塞其他已选源

## MODIFIED Requirements

### Requirement: 三层校验完整执行

校验器 SHALL 对每个被选中的源依次执行格式合规（L1）、内部质量（L2）、事实核查（L3）三层校验，并为该源产出独立报告。任一层发现问题 SHALL NOT 阻止其他层执行。多源运行时，每个源的报告 SHALL 相互独立，SHALL NOT 混合或汇总各源结果。

#### Scenario: 三层均执行

- **WHEN** 校验器对一篇文章执行校验
- **THEN** 报告 SHALL 同时包含 L1、L2、L3 三层的检查结果，即使某层已发现严重问题

#### Scenario: 多源独立报告

- **WHEN** 校验器对多个源执行校验
- **THEN** 每个源各有一份独立报告，任一报告 SHALL NOT 引用或合并其他源的分数或结论

### Requirement: L1 格式合规检查（规范性维度）

校验器 SHALL 以确定性方式检查 markdown 格式合规性，至少覆盖：正文（代码块外）禁用 `---` 水平分割线、标题层级不得跳级、代码块必须标注语言类型、文件名 kebab-case、编码 UTF-8 且换行符 LF。红线类检查（如标题党、排版混乱）SHALL 依据所选源抽取到的规则执行，SHALL NOT 依赖校验器内置的红线清单或词表。

#### Scenario: 检出禁用分割线

- **WHEN** 文章正文（代码块外）包含 `---` 水平分割线
- **THEN** L1 SHALL 报告该项违规，且代码块内部的 `---` SHALL NOT 被误报

#### Scenario: 检出标题党红线

- **WHEN** 文章标题含「震惊 / 99% / 不看后悔」等夸张、悬念或强迫式表述
- **THEN** L1 SHALL 报告标题党红线违规

#### Scenario: 红线来自适用源

- **WHEN** 所选源抽取的规则集含标题党红线，且文章标题含夸张、悬念或强迫式表述
- **THEN** L1 SHALL 依据该源的规则检出并报告，且该判定 SHALL NOT 依赖校验器内置的固定词表

## REMOVED Requirements

### Requirement: 四维加权评分与分级

**Reason**: 评分改为可选的外部源评审（见 ADDED「外部源评审打分」）：CSDN 权重/分级不再由校验器内置（硬编码已与官方源漂移），本地规范默认模式不再产出外部评分，改为 findings + 红线 hard-fail 判定。

**Migration**: 分数与分级改为从所选源文本运行时抽取；未配置或未选择外部源时报告不含分数；本地规范模式以 findings + 红线 hard-fail 判定替代分级。
