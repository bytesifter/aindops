# and-implementation-audit Specification

## Purpose

本项目采用 `and-implementation-audit` skill（程序项目实现侧审计）。其行为标准唯一权威为 skill 内部文件 `skills/and-implementation-audit/references/audit-criteria.md`（随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 四类声明源运行时抽取

审计 skill SHALL 在审计执行时从四类声明源抽取声明与规则清单，每条抽取必引「声明源文件+位置」：① openspec（`openspec/config.yaml` 的 `context` 目录结构描述 + change 产物）；② 规范（适用语言规范中的命名/格式化/注释/常量规则）；③ 架构文档（模块划分/技术选型/数据模型/部署/安全/集成声明）；④ 技术方案（包名规范/实现决策）。**各声明源的具体文件与路径 SHALL 在运行时经项目根 `AGENTS.md` 定位规范体系后抽取确定**，skill SHALL NOT 写死任何声明类型、规范文件名或项目文档路径。

#### Scenario: 抽取四类声明源

- **WHEN** 审计一个程序项目
- **THEN** skill 经项目根 `AGENTS.md` 定位适用规范，确定并读取各声明源，抽取声明/规则清单，每条附声明源位置

#### Scenario: 声明源缺失时缺位处理

- **WHEN** 某类声明源在项目中不存在（如无技术方案文档）
- **THEN** 按「该层不存在」声明缺位处理，不误报存在性缺失

### Requirement: config.yaml context 为第一声明源精确对照

审计 skill SHALL 将 `openspec/config.yaml` 的 `context` 目录结构描述作为第一声明源，对照真实代码目录/包结构判定：代码中出现的实体须有 config.yaml context 声明的目录/包名对应才算有设计依据。

#### Scenario: 代码实体无 config.yaml 依据

- **WHEN** 代码中出现 config.yaml context 未声明的目录/包/模块
- **THEN** 审计报告「无设计依据」，给出 config.yaml 现状与代码实体位置

#### Scenario: config.yaml 声明无代码落地

- **WHEN** config.yaml context 声明的目录结构在代码中不存在
- **THEN** 审计报告「空头设计」，给出声明位置与代码现状

### Requirement: 双向对照与四态判定

审计 skill SHALL 对每条声明与代码证据做双向对照，输出四种判定态之一：自洽（声明有实现且一致）/ 空头设计（声明无实现）/ 无依据（实现无声明）/ 跑偏（实现与声明冲突）。

#### Scenario: 自洽判定

- **WHEN** 声明存在于代码且有对应实现且实现一致
- **THEN** 审计判「自洽」，不产生 finding

#### Scenario: 跑偏判定

- **WHEN** 实现存在但方式与声明冲突（如架构声明技术选型为 Redis，代码却用 MySQL 顶替缓存）
- **THEN** 审计报告「跑偏」，列出声明位置、代码位置与冲突点

### Requirement: 代码风格规则可机检对照

审计 skill SHALL 将规范中的代码风格条款（命名规则、行宽、格式化工具、常量命名等表格化规则）抽取为规则清单，直接比对代码。可机检规则（正则/工具可验证）SHALL 用确定性手段验证；语义规则（如职责分离）由 AI 语义判断。

#### Scenario: 命名规则机检

- **WHEN** 语言规范声明 camelCase/PascalCase/snake_case 等命名规则
- **THEN** 审计按规则扫描标识符，报告不符项与规范位置

#### Scenario: 格式化工具验证

- **WHEN** 语言规范声明 gofmt/black/prettier 等格式化工具及行宽
- **THEN** 审计运行工具验证代码格式，报告不符项与规范位置

### Requirement: 审计边界——不审代码质量

审计 skill SHALL 不审计代码本身的风格优劣/性能/坏味道，除非规范或设计声明中有对应条款。审计对象为「代码与设计声明的自洽」，而非代码质量。

#### Scenario: 上帝文件不判

- **WHEN** 代码文件冗长但无任何设计声明约束其结构
- **THEN** 审计不判不合规，标注该点超出审计范围

#### Scenario: 有条款则审

- **WHEN** 架构文档声明了职责分离而代码未遵守
- **THEN** 审计报告「跑偏」，给出声明位置与代码现状

### Requirement: 只读报告不自动修

审计 skill SHALL 只读报告，不自动修改代码或文档。报告按声明源分组，每条 finding 含「声明源/声明位置/判定态/现状/基于声明的修改方向」。修改方向 SHALL 保留规范自身的强制语气：规范标 [必须] 写「按 §x 必须…」，标 [推荐] 才可写「按 §x 建议…」；未规定改法时引声明原文，不发明。报告 SHALL 不引入严重度/优先级分级，不发明规范未给出的豁免。

#### Scenario: 报告按声明源分组

- **WHEN** 审计输出报告
- **THEN** 报告按声明源（config.yaml/规范/架构/技术方案）分组，每条含判定态、声明位置、现状与修改方向

#### Scenario: 报告保留规范语气

- **WHEN** 报告不合规项
- **THEN** 不输出严重度分级，修改方向保留规范 [必须]/[推荐] 语气

### Requirement: 手动触发与作用域边界

审计 skill SHALL 由用户手动触发（输入为项目根目录），审计对象为程序项目实现侧设计自洽。本 skill SHALL 不替代 audit-openspec 审计 change 的 diff 落地（openspec 职责）、不替代 audit-design-system 审计设计文档体系、不校验技术文章（validate-article 职责）；skill 不发明规范、不裁决声明冲突。

#### Scenario: 手动触发

- **WHEN** 用户对某程序项目执行本 skill 审计
- **THEN** skill 以该项目为对象执行声明源抽取、双向对照与四态判定，输出只读报告

#### Scenario: 不越界审计 change 落地

- **WHEN** 用户意图是审计某个 change 的实现是否兑现其 diff 承诺
- **THEN** 本 skill 不做该审计，提示该职责属 openspec 流程
