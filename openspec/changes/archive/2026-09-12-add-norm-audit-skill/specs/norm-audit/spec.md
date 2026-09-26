## Purpose

定义规范体系（`AGENTS-*.md`）的自审计能力：按八维度做只读审计，确定性项由脚本检查、语义项由 AI 判定，输出可分维度定位的问题清单，作为规范维护与复盘的依据。

## ADDED Requirements

### Requirement: 八维度审计范围

审计 skill SHALL 按以下八维度审计规范体系：① 归属与加载；② 交叉引用（目标存在、单向、可达、无循环）；③ 边界与重复（同主题多处定义）；④ 内部一致性（文件内自相矛盾）；⑤ 可执行性 / 正确性（含事实纪律：无出处的外部事实断言）；⑥ 元数据（最后更新 / 版本齐全、无重复行）；⑦ 语言政策（中英夹杂、模态标记统一）；⑧ 时效性（命令 / 工具链 / 版本过时或矛盾）。

#### Scenario: 全量覆盖

- **WHEN** 用户对规范体系触发审计
- **THEN** 审计 SHALL 覆盖全部 `AGENTS-*.md` 及 `agents-defaults.yaml`，并逐一给出八维度结果

#### Scenario: 逐维度出清单

- **WHEN** 某维度发现问题
- **THEN** 报告 SHALL 按维度分组列出问题，每条含「文件:行 / 事实 / 依据」

### Requirement: 确定性与语义分离

审计 SHALL 区分确定性项与语义项：确定性可判定项 SHALL 由脚本检查（复用或扩展 `.githooks/check-spec-consistency.sh` 或等价 lint）；语义判断项 SHALL 由 AI 判定。审计 SHALL 同时输出两类结果。

#### Scenario: 确定性项脚本化

- **WHEN** 审计维度 ①（层归属/加载）、⑥（元数据）、⑦（中英夹杂/模态）等可机器判定项
- **THEN** 审计 SHALL 调用脚本得出结果，而非仅靠 AI 判断

#### Scenario: 语义项 AI 判定

- **WHEN** 审计维度 ③（边界与重复）、④（内部一致性）、⑤（可执行性）、⑧（时效性）等需理解语义的项
- **THEN** 审计 SHALL 由 AI 判定，并给依据与位置

### Requirement: 依据规范自身元规则

审计判定 SHALL 以规范体系既有元规则为准（层归属单一权威、触发层、主题单一权威、引用单向可达、默认值与规范分离、共享与方言分离、模态标记统一、规范事实纪律等），SHALL NOT 发明规范外标准或严重度分级。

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
