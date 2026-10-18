# Spec Delta

## MODIFIED Requirements

### Requirement: 合并门禁消费验证证据

`and-feature-admit` SHALL 在 feature→master 合并前执行合并门禁判定，判据数据源为 `and-feature-qualify` 产出的 `summary.json`（`dev-notes/test-reports/<feature>/`）与测试计划（`dev-notes/test-plans/<feature>/`）。门禁 SHALL 消费证据的状态与代码指纹，[禁止] 解析报告正文推断结果。门禁未通过 SHALL NOT 合并，且 SHALL 将未通过原因记入报告。

#### Scenario: 门禁通过才合并

- **WHEN** 计划声明需要的各层证据齐备、其 `status` 均为 `pass`，且代码指纹与待合并代码一致
- **THEN** skill SHALL 执行 feature→master 合并

#### Scenario: 门禁未过不合并

- **WHEN** 合并门禁判定未通过
- **THEN** skill SHALL NOT 合并，并记录未合并原因

#### Scenario: 证据缺失不合并

- **WHEN** 计划声明需要的某层证据缺失
- **THEN** skill SHALL NOT 合并，并记录缺失的层

#### Scenario: 证据与代码不符不合并

- **WHEN** 证据记录的代码指纹与待合并代码不一致
- **THEN** skill SHALL NOT 合并，并将该证据记为过期（视同未执行）

#### Scenario: 状态非通过不合并

- **WHEN** 某层证据的 `status` 为 `fail` 或 `not_executed`
- **THEN** skill SHALL NOT 合并，并记录该层状态与原因
