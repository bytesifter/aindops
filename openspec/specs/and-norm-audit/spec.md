# and-norm-audit Specification

## Purpose
本项目采用 `and-norm-audit` skill（规范体系自审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-norm-audit/references/audit-dimensions.md`（随 skill 分发）；确定性检查由 `skills/_shared/tests/check_norms.py` 承担。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 八维度审计范围

审计 skill SHALL 按以下八维度审计规范体系：① 归属与加载；② 交叉引用（目标存在、章节锚有效 → `§六.4`「引用格式」；单向、成环 → `§六.7`「主题单一权威」，按规则依赖判定；可达 → 审计通用项）；③ 边界与重复（同主题多处定义；或规范正文复述开源 / 官方标准 → `§六.10`「引用化原则」）；④ 内部一致性（文件内自相矛盾）；⑤ 可执行性 / 正确性（含事实纪律：无出处的外部事实断言）；⑥ 元数据（最后更新 / 版本齐全、无重复行）；⑦ 语言政策（中英夹杂、模态标记统一）；⑧ 时效性（命令 / 工具链 / 版本过时或矛盾）。规范文件的定位 SHALL 经根 `AGENTS.md` 路由表（§二 层归属表）解析其路径（如 `norms/AGENTS-x.md`），SHALL NOT 假设规范文件与根 `AGENTS.md` 同目录；审计对象 SHALL 由路由表指向的规范体系确定。

#### Scenario: 全量覆盖

- **WHEN** 用户对规范体系触发审计
- **THEN** 审计 SHALL 覆盖全部 `AGENTS-*.md` 及 `agents-defaults.yaml`，并逐一给出八维度判定态

#### Scenario: 逐维度出清单

- **WHEN** 报告输出八维度结果
- **THEN** 报告 SHALL 先给出八维度判定板（每维度一行，含该维度的确定性结果、语义 finding 计数与判定态），再按报告分区列出 finding，每条含「文件:行 / 事实 / 依据 / 证据强度」

#### Scenario: 引用环按规则依赖判定

- **WHEN** 判定 ② 中是否存在引用环
- **THEN** 仅当两条边均为**同一主题的规则依赖**（A 的规则依赖 B，且 B 的规则依赖 A）时 SHALL 判为环；主题互指、前置依赖与信息性交叉引用 SHALL NOT 判为环

#### Scenario: 可达为通用项

- **WHEN** 判定 ② 中的引用可达性
- **THEN** 仅当某**规则依赖**指向引用方项目类型不加载的文件时 SHALL 报告为**审计通用项**（不伪装为规范要求）；信息性交叉引用 SHALL NOT 报告

#### Scenario: 经路由表定位规范文件

- **WHEN** 审计规范体系且规范文件位于子目录（如 `norms/`）
- **THEN** 审计 SHALL 读根 `AGENTS.md` 路由表，按层归属表解析各 `AGENTS-*.md` 与 `agents-defaults.yaml` 的实际路径并审计，SHALL NOT 假设它们与根 `AGENTS.md` 同目录

#### Scenario: 复述外部标准判不合规

- **WHEN** 某规范正文以复述形式承载开源 / 官方标准已有内容（未引用权威源、未收窄为团队增量）
- **THEN** 审计 SHALL 判为不合规，依据引 `AGENTS.md` §六.10「引用化原则」，并给出涉及文件与复述位置

### Requirement: 确定性与语义分离

审计 SHALL 区分确定性项与语义项：确定性可判定项 SHALL 由脚本检查（**运行时发现规范体系自带的一致性校验脚本**——不写死其路径——或使用等价 lint）；语义判断项 SHALL 由 AI 判定。审计 SHALL 同时输出两类结果。

#### Scenario: 确定性项脚本化

- **WHEN** 审计维度 ①（层归属/加载）、⑥（元数据）、⑦（中英夹杂/模态）等可机器判定项
- **THEN** 审计 SHALL 调用运行时发现的一致性校验脚本（或等价 lint）得出结果，而非仅靠 AI 判断

#### Scenario: 语义项 AI 判定

- **WHEN** 审计维度 ③（边界与重复）、④（内部一致性）、⑤（可执行性）、⑧（时效性）等需理解语义的项
- **THEN** 审计 SHALL 由 AI 判定，并给依据与位置

### Requirement: 依据规范自身元规则

审计判定 SHALL 以规范体系既有元规则为准（层归属单一权威与触发层（§二）、元数据标准（§六.2）、模态标记统一（§六.3）、引用格式（§六.4）、默认值分离（§六.5）、规范事实纪律（§六.6）、主题单一权威（§六.7）、规范准入（§六.8）、规范与 spec 边界（§六.9）、引用化原则（§六.10）），SHALL NOT 发明规范外标准或严重度分级。

#### Scenario: 判定引规范

- **WHEN** 审计判某项不合规
- **THEN** 该判定 SHALL 引用规范体系中的对应元规则（文件 + 条款）作为依据，含 §六.10「引用化原则」

#### Scenario: 不发明标准

- **WHEN** 规范未规定某判定标准
- **THEN** 审计 SHALL NOT 自行发明标准或引入规范外的严重度分级

#### Scenario: 判定态与证据强度非分级

- **WHEN** 报告使用判定态（`通过 / 不通过 / 待确认 / 未验证 / 不适用`）与证据强度（`确定性 / 语义·明确 / 语义·存疑 / 未验证`）组织输出
- **THEN** 二者 SHALL 被视为合规状态枚举与证据属性，SHALL NOT 被视为严重度 / 优先级分级，不违反本要求

### Requirement: 报告判定板与判定态

审计报告 SHALL 以判定板开篇：先给一行结论（确定性脚本结果 + 八维度通过计数 + 确证 / 待确认 / 通用项计数），再给八维度逐行判定表。维度判定态 SHALL 枚举为 `通过 / 不通过 / 待确认 / 未验证 / 不适用`，并按固定汇总规则由该维度的确定性结果与语义 finding 派生：存在确定性失败或语义·明确 → 不通过；无确证但存在语义·存疑 → 待确认；无确证且存在未验证 → 未验证；否则 → 通过；该维度无适用检查 → 不适用。每个维度 SHALL 输出且仅输出一行判定态，即便结论为「通过」。

#### Scenario: 判定板汇总

- **WHEN** 审计输出报告
- **THEN** 报告 SHALL 先给一行结论与八维度判定行，每行含判定态

#### Scenario: 维度通过

- **WHEN** 某维度无任何 finding
- **THEN** 该维度判定态 SHALL 为「通过」并出现在判定板

#### Scenario: 维度不通过

- **WHEN** 某维度含至少一个确证问题
- **THEN** 该维度判定态 SHALL 为「不通过」

#### Scenario: 维度不适用

- **WHEN** 某维度对本规范体系无检查项
- **THEN** 该维度判定态 SHALL 为「不适用」

### Requirement: 报告证据强度与三分区准入

每条 finding SHALL 标注证据强度，枚举为 `确定性 / 语义·明确 / 语义·存疑 / 未验证`。报告 SHALL 将 finding 分入三区：确证问题区（确定性失败与语义·明确）、待人工确认区（语义·存疑与未验证）、信息·通用项区（非不合规的信息性通用项，显式标注「非不合规」）。确证问题区准入 SHALL 以「能引一条直接覆盖该情形的依据、无需延伸解释」为准：依据优先为规范条款；规范正文无对应元规则时（④ 内部一致性、⑧ 时效性），依据为审计方法已声明的通用项口径。不满足或依赖延伸解释的 SHALL 落入待人工确认区并附存疑理由。审计 SHALL NOT 将语义·存疑项列入确证问题区，SHALL NOT 将非不合规的信息性通用项表述为不合规。

#### Scenario: 确证区准入

- **WHEN** 某 finding 能引一条直接覆盖该情形的依据（规范条款，或规范正文无对应元规则时的已声明通用项口径）
- **THEN** 该 finding SHALL 入确证问题区，并标证据强度「确定性」或「语义·明确」

#### Scenario: 通用项口径入确证区

- **WHEN** 某 finding 属 ④ 内部一致性或 ⑧ 时效性（规范正文无对应元规则）
- **THEN** 其在能引用已声明的审计通用项口径时 SHALL 入确证问题区，依据标注为「通用项口径」，证据强度为 `语义·明确`

#### Scenario: 存疑独立成区

- **WHEN** 某 finding 依赖延伸解释，或规范对该情形无明文
- **THEN** 该 finding SHALL 入待人工确认区、标「语义·存疑」并附存疑理由

#### Scenario: 通用项非不合规

- **WHEN** 某 finding 为非不合规的信息性通用项（如 ② 可达性）
- **THEN** 该 finding SHALL 入信息·通用项区并标注「非不合规」，SHALL NOT 表述为不合规

#### Scenario: 每维状态不缺

- **WHEN** 审计输出报告
- **THEN** 每个维度 SHALL 在判定板出现一行状态，即便该维度无 finding

### Requirement: 只读报告

审计 SHALL 只读，SHALL NOT 自动修改任何文件；报告 SHALL 为可分维度定位的问题清单，供人工决策。

#### Scenario: 不自动修

- **WHEN** 审计发现问题
- **THEN** 审计 SHALL 只报告，不修改规范文件或配置

### Requirement: 手动触发与边界

审计 SHALL 由用户手动触发，对象为规范体系自身（`AGENTS-*.md`、`agents-defaults.yaml`）。审计 SHALL NOT 替代 `audit-design-system`（项目设计文档）、`audit-implementation`（代码 vs 设计）、`audit-openspec`（change 上游）、`validate-article`（技术文章）。

#### Scenario: 手动触发

- **WHEN** 用户要求审计规范体系（AGENTS 规范文件）
- **THEN** 该 skill 被使用；否则不主动触发

#### Scenario: 边界不越界

- **WHEN** 触发对象为项目设计文档 / 代码 / change / 文章
- **THEN** 审计 SHALL NOT 处理，而指向对应的其他 skill

### Requirement: 审计层级与范围

`audit-norms` SHALL 被定位为**工具**：以规范体系的元规则为**给定标准**，审计规范文件；规范是权威，skill 从属，只读规范、不定义规范。skill SHALL NOT 判断元规则本身的合理性——元规则层的评审属人工 / 外部评审，不在本 skill 范围。

#### Scenario: 工具定位

- **WHEN** audit-norms 执行审计
- **THEN** 它 SHALL 以规范元规则为既定标准，审规范文件是否符合该标准；SHALL NOT 产出对元规则本身的评价

#### Scenario: 不判元规则本身

- **WHEN** 审计发现某规范文件违反元规则
- **THEN** 审计 SHALL 报告该违规；元规则本身是否合理 SHALL NOT 由本 skill 裁决

### Requirement: 判定依据指向规范正文

审计的判定依据 SHALL 引用规范**正文**（`AGENTS.md` 元规则、`AGENTS-*.md` 相应条款），SHALL NOT 以 openspec 内部 spec 或 change 内部编号作为依据引用（不列举具体内部 spec 名）。`AGENTS-*.md` 中无对应元规则的审计项——④ 内部一致性、⑧ 时效性，以及 ② 中的**可达**——SHALL 显式声明为**审计方法的通用项**，并各自给出判定口径。

#### Scenario: 依据引规范正文

- **WHEN** 报告给出某判定的依据
- **THEN** 该依据 SHALL 指向规范正文的具体条款，而非 openspec 内部 spec 或 change 编号

#### Scenario: 通用维度显式声明

- **WHEN** 某审计项在规范正文中没有对应元规则
- **THEN** 该项 SHALL 被显式标注为审计方法的通用项，并给出其判定口径，不得伪装为规范要求
