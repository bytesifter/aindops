## ADDED Requirements

### Requirement: 审计层级与范围

`audit-norms` SHALL 被定位为**工具**：以规范体系的元规则为**给定标准**，审计规范文件；规范是权威，skill 从属，只读规范、不定义规范。skill SHALL NOT 判断元规则本身的合理性——元规则层的评审属人工 / 外部评审，不在本 skill 范围。

#### Scenario: 工具定位

- **WHEN** audit-norms 执行审计
- **THEN** 它 SHALL 以规范元规则为既定标准，审规范文件是否符合该标准；SHALL NOT 产出对元规则本身的评价

#### Scenario: 不判元规则本身

- **WHEN** 审计发现某规范文件违反元规则
- **THEN** 审计 SHALL 报告该违规；元规则本身是否合理 SHALL NOT 由本 skill 裁决

### Requirement: 判定依据指向规范正文

审计的判定依据 SHALL 引用规范**正文**（`AGENTS.md` §六 元规则、`AGENTS-*.md` 相应条款），SHALL NOT 以 openspec 内部 spec（如 `norm-layer-model`）作为依据引用。`AGENTS-*.md` 中无对应元规则的通用质量维度（④ 内部一致性、⑧ 时效性）SHALL 显式声明为**审计方法的通用项**，并各自给出判定口径。

#### Scenario: 依据引规范正文

- **WHEN** 报告给出某判定的依据
- **THEN** 该依据 SHALL 指向 `AGENTS.md` §六 或 `AGENTS-*.md` 的具体条款，而非 openspec 内部 spec

#### Scenario: 通用维度显式声明

- **WHEN** 某维度在规范正文中没有对应元规则
- **THEN** 该维度 SHALL 被显式标注为审计方法的通用项，并给出其判定口径，不得伪装为规范要求
