# Spec Delta：and-feature-qualify 计划读面与表态驱动装配

## Purpose

让 feature 侧准出链路消费测试计划的机器读表态段：前置门禁读取计划表态并驱动本轮验证层的装配，使「计划承诺 → 证据兑现」在准出时闭环，把「计划缺失」的发现点从集成收口（admit G3 阻断）前移到重跑成本最低的 qualify 入口。

## ADDED Requirements

### Requirement: 前置门禁读取计划表态

and-feature-qualify 的 change 完整性前置门禁 SHALL 读取 `dev-notes/test-plans/<change>/README.md` 内嵌的机器读表态段，解析出各层（单元 / 系统内 / 端到端）的激活立场，作为本轮验证层装配的判据输入。[禁止] 由任务文本关键词推断激活立场，表态段为唯一判据。

#### Scenario: 计划存在时解析表态

- **WHEN** 准出前置门禁执行且测试计划与表态段均存在
- **THEN** 门禁 SHALL 解析表态段并输出各层激活立场（needed / not_needed 及理由），作为层装配依据

#### Scenario: 表态段缺格式视为缺失

- **WHEN** 测试计划文件存在但内嵌表态段缺失或格式不合规
- **THEN** 门禁 SHALL 按「计划缺失」语义处置（见计划缺失要求），SHALL NOT 自行猜测激活立场

### Requirement: 计划缺失时提示补写并留痕

测试计划或机器读表态段缺失时，前置门禁 SHALL 输出缺失提示与补写指引（规范中表态格式的位置），并 SHALL 在准出过程留痕（一致性报告记录该缺口）；准出流程 SHALL 继续，SHALL NOT 因计划缺失阻断。

#### Scenario: 缺计划提示留痕不阻断

- **WHEN** 前置门禁未找到测试计划或其表态段
- **THEN** 门禁 SHALL 报告缺口并指引补写路径，留痕于本轮准出记录，准出流程继续执行

#### Scenario: 补写发生在证据产出后不使证据过期

- **WHEN** 准出完成后补写测试计划（指纹已排除计划目录）
- **THEN** 已产出证据的指纹 SHALL 保持有效，SHALL NOT 要求重跑已完成的验证层

### Requirement: 表态驱动验证层装配

表态段存在且未被显式输入覆盖时，准出 SHALL 按表态装配本轮验证层：`needed` 层 SHALL 对计划声明的义务单位逐一执行并产出两面证据；`not_needed` 且理由非空的层按表态豁免（不执行、不产证据）；`not_needed` 但理由为空的层视同 `needed`（未豁免即义务）。

#### Scenario: needed 层逐义务单位跑齐

- **WHEN** 表态段声明某层 `needed` 且声明了义务单位清单
- **THEN** 准出 SHALL 对每个义务单位执行该层并产出 `summary.json` 与 `report.md`，缺任一单位 SHALL NOT 视为装配完成

#### Scenario: not_needed 有理由豁免

- **WHEN** 表态段声明某层 `not_needed` 且理由非空
- **THEN** 准出 SHALL 豁免该层（不执行、不产证据），并在准出记录中保留该表态与理由

#### Scenario: not_needed 空理由视同 needed

- **WHEN** 表态段声明某层 `not_needed` 但未写理由
- **THEN** 准出 SHALL 将该层视同 `needed` 装配执行，与合并门禁 G3 的未豁免语义一致

### Requirement: 层装配优先级链

本轮实际执行的验证层 SHALL 按固定优先级链确定：用户显式输入（本轮指定跑哪些层）优先于计划表态，计划表态优先于 skill 默认装配；计划缺失时回落 skill 默认。优先级链中任一高优先级输入存在时，SHALL 以其为唯一装配依据。

#### Scenario: 显式输入覆盖计划表态

- **WHEN** 用户本轮显式指定只跑系统内层，而计划表态声明单元层 `needed`
- **THEN** 准出 SHALL 以显式输入为准只装配系统内层，并在记录中标注偏离计划表态

#### Scenario: 计划缺失回落默认装配

- **WHEN** 测试计划缺失且用户未显式指定验证层
- **THEN** 准出 SHALL 按 skill 默认装配执行，并留痕计划缺口（见计划缺失要求）
