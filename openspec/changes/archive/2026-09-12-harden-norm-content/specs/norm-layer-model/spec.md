## ADDED Requirements

### Requirement: 规范事实纪律（准入闸门）

规范正文 SHALL 只包含两类内容：① 约定性规则（团队选定，无需外部验证）；② **已核实**的事实性断言（必要时附出处）。未核实的事实性断言 SHALL NOT 作为规则进入规范；确需保留时 SHALL 仅作为「示例」并显式标注「未验证」或「需按版本核实」。会随迭代变化的具体值（工具版本、配置键等）SHALL 移入 `agents-defaults.yaml`，不得内联为规则。绑定特定运行环境的操作示例 SHALL 标注适用平台。

#### Scenario: 未核实断言不得作为规则

- **WHEN** 规范正文出现关于外部世界（工具行为、版本、配置键名等）的断言
- **THEN** 该断言 SHALL 是已核实的，或附出处，或标「未验证」；否则 SHALL NOT 作为规则存在

#### Scenario: 确认前不得进规范

- **WHEN** 一条事实性断言在编写时无法核实
- **THEN** 该断言 SHALL NOT 作为规范规则进入；确需保留时 SHALL 降级为带「未验证」标注的示例，或删除

#### Scenario: 环境相关示例须标平台

- **WHEN** 规范给出绑定特定运行环境的操作示例（如 shell 命令）
- **THEN** 该示例 SHALL 标注适用平台（如「仅 Unix shell」）

#### Scenario: 易变值走配置

- **WHEN** 规范需要表达会随迭代变化的具体值
- **THEN** 该值 SHALL 置于 `agents-defaults.yaml`，规范只引用不内联
