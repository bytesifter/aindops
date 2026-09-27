## MODIFIED Requirements

### Requirement: 确定性与语义分离

审计 SHALL 区分确定性项与语义项：确定性可判定项 SHALL 由脚本检查（**运行时发现规范体系自带的一致性校验脚本**——不写死其路径——或使用等价 lint）；语义判断项 SHALL 由 AI 判定。审计 SHALL 同时输出两类结果。

#### Scenario: 确定性项脚本化

- **WHEN** 审计维度 ①（层归属/加载）、⑥（元数据）、⑦（中英夹杂/模态）等可机器判定项
- **THEN** 审计 SHALL 调用运行时发现的一致性校验脚本（或等价 lint）得出结果，而非仅靠 AI 判断

#### Scenario: 语义项 AI 判定

- **WHEN** 审计维度 ③（边界与重复）、④（内部一致性）、⑤（可执行性）、⑧（时效性）等需理解语义的项
- **THEN** 审计 SHALL 由 AI 判定，并给依据与位置

### Requirement: 判定依据指向规范正文

审计的判定依据 SHALL 引用规范**正文**（`AGENTS.md` 元规则、`AGENTS-*.md` 相应条款），SHALL NOT 以 openspec 内部 spec 或 change 内部编号作为依据引用（不列举具体内部 spec 名）。`AGENTS-*.md` 中无对应元规则的审计项——④ 内部一致性、⑧ 时效性，以及 ② 中的**可达**——SHALL 显式声明为**审计方法的通用项**，并各自给出判定口径。

#### Scenario: 依据引规范正文

- **WHEN** 报告给出某判定的依据
- **THEN** 该依据 SHALL 指向规范正文的具体条款，而非 openspec 内部 spec 或 change 编号

#### Scenario: 通用维度显式声明

- **WHEN** 某审计项在规范正文中没有对应元规则
- **THEN** 该项 SHALL 被显式标注为审计方法的通用项，并给出其判定口径，不得伪装为规范要求
