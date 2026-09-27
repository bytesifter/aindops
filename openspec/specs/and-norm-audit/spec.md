# norm-audit Specification

## Purpose
定义规范体系（`AGENTS-*.md`）的自审计能力：按八维度做只读审计，确定性项由脚本检查、语义项由 AI 判定，输出可分维度定位的问题清单，作为规范维护与复盘的依据。

## Requirements

### Requirement: 八维度审计范围

审计 skill SHALL 按八维度审计规范体系：① 归属与加载；② 交叉引用（目标存在、章节锚有效 → `§六.4`「引用格式」；单向、成环 → `§六.7`「主题单一权威」，按规则依赖判定；可达 → 审计通用项）；③ 边界与重复（同主题多处定义）；④ 内部一致性（文件内自相矛盾）；⑤ 可执行性 / 正确性（含事实纪律：无出处的外部事实断言）；⑥ 元数据（最后更新 / 版本齐全、无重复行）；⑦ 语言政策（中英夹杂、模态标记统一）；⑧ 时效性（命令 / 工具链 / 版本过时或矛盾）。规范文件的定位 SHALL 经根 `AGENTS.md` 路由表（§二 层归属表）解析其路径（如 `norms/AGENTS-x.md`），SHALL NOT 假设规范文件与根 `AGENTS.md` 同目录；审计对象 SHALL 由路由表指向的规范体系确定。

#### Scenario: 全量覆盖

- **WHEN** 用户对规范体系触发审计
- **THEN** 审计 SHALL 覆盖全部 `AGENTS-*.md` 及 `agents-defaults.yaml`，并逐一给出八维度结果

#### Scenario: 逐维度出清单

- **WHEN** 某维度发现问题
- **THEN** 报告 SHALL 按维度分组列出问题，每条含「文件:行 / 事实 / 依据」

#### Scenario: 引用环按规则依赖判定

- **WHEN** 判定 ② 中是否存在引用环
- **THEN** 仅当两条边均为**同一主题的规则依赖**（A 的规则依赖 B，且 B 的规则依赖 A）时 SHALL 判为环；主题互指、前置依赖与信息性交叉引用 SHALL NOT 判为环

#### Scenario: 可达为通用项

- **WHEN** 判定 ② 中的引用可达性
- **THEN** 仅当某**规则依赖**指向引用方项目类型不加载的文件时 SHALL 报告为**审计通用项**（不伪装为规范要求）；信息性交叉引用 SHALL NOT 报告

#### Scenario: 经路由表定位规范文件

- **WHEN** 审计规范体系且规范文件位于子目录（如 `norms/`）
- **THEN** 审计 SHALL 读根 `AGENTS.md` 路由表，按层归属表解析各 `AGENTS-*.md` 与 `agents-defaults.yaml` 的实际路径并审计，SHALL NOT 假设它们与根 `AGENTS.md` 同目录

### Requirement: 确定性与语义分离

审计 SHALL 区分确定性项与语义项：确定性可判定项 SHALL 由脚本检查（复用或扩展 `.githooks/check-spec-consistency.sh` 或等价 lint）；语义判断项 SHALL 由 AI 判定。审计 SHALL 同时输出两类结果。

#### Scenario: 确定性项脚本化

- **WHEN** 审计维度 ①（层归属/加载）、⑥（元数据）、⑦（中英夹杂/模态）等可机器判定项
- **THEN** 审计 SHALL 调用脚本得出结果，而非仅靠 AI 判断

#### Scenario: 语义项 AI 判定

- **WHEN** 审计维度 ③（边界与重复）、④（内部一致性）、⑤（可执行性）、⑧（时效性）等需理解语义的项
- **THEN** 审计 SHALL 由 AI 判定，并给依据与位置

### Requirement: 依据规范自身元规则

审计判定 SHALL 以规范体系既有元规则为准（层归属单一权威与触发层（§二）、元数据标准（§六.2）、模态标记统一（§六.3）、引用格式（§六.4）、默认值分离（§六.5）、规范事实纪律（§六.6）、主题单一权威（§六.7）、规范准入（§六.8）、规范与 spec 边界（§六.9）），SHALL NOT 发明规范外标准或严重度分级。

#### Scenario: 判定引规范

- **WHEN** 审计判某项不合规
- **THEN** 该判定 SHALL 引用规范体系中的对应元规则（文件 + 条款）作为依据

#### Scenario: 不发明标准

- **WHEN** 规范未规定某判定标准
- **THEN** 审计 SHALL NOT 自行发明标准或引入规范外的严重度分级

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

审计的判定依据 SHALL 引用规范**正文**（`AGENTS.md` §六 元规则、`AGENTS-*.md` 相应条款），SHALL NOT 以 openspec 内部 spec（如 `norm-layer-model`）作为依据引用。`AGENTS-*.md` 中无对应元规则的审计项——④ 内部一致性、⑧ 时效性，以及 ② 中的**可达**（`§六.4` 规定引用格式、`§六.7` 规定主题单一权威，可达无对应元规则）——SHALL 显式声明为**审计方法的通用项**，并各自给出判定口径。

#### Scenario: 依据引规范正文

- **WHEN** 报告给出某判定的依据
- **THEN** 该依据 SHALL 指向 `AGENTS.md` §六 或 `AGENTS-*.md` 的具体条款，而非 openspec 内部 spec

#### Scenario: 通用维度显式声明

- **WHEN** 某审计项在规范正文中没有对应元规则
- **THEN** 该项 SHALL 被显式标注为审计方法的通用项，并给出其判定口径，不得伪装为规范要求
