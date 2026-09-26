## Purpose

定义 AGENTS 规范体系自身的治理元规则：四层模型的层归属与触发条件、加载规则的单一权威源、元数据与模态标记标准、跨规范引用格式，使层归属不再多处复制、加载语义不再自相矛盾。

## ADDED Requirements

### Requirement: 层归属单一权威

规范体系 SHALL 以 `AGENTS.md` 的层归属表作为各规范文件所属层与加载条件的唯一权威源。其他规范文件 SHALL NOT 复制层成员清单，仅 SHALL 以指针引用该权威源。

#### Scenario: 唯一权威源

- **WHEN** 任一规范文件需要说明其归属层或加载条件
- **THEN** 该说明 SHALL 引用 `AGENTS.md` 层归属表，而 SHALL NOT 复制完整清单

#### Scenario: 消除副本漂移

- **WHEN** 新增、移动或重新归属某个规范文件
- **THEN** 仅修改 `AGENTS.md` 层归属表一处即可生效，其余文件无需改动

### Requirement: 四层模型与触发层

规范体系 SHALL 定义四层：横切层（所有项目无条件加载）、程序项目层（按项目类型加载）、文档项目层（按项目类型加载）、触发层（命中触发条件时加载）。触发层 SHALL 包含 `AGENTS-article.md`（存在 `articles/` 产物时）、`AGENTS-feishu.md`（遇飞书链接时）、`AGENTS-openspec.md`（执行 openspec 操作时）。原「工具层」概念 SHALL 由触发层取代。

#### Scenario: article 按产物触发

- **WHEN** 项目存在 `articles/` 产物或正在撰写/校验 `articles/` 类文章
- **THEN** 加载 `AGENTS-article.md`；否则不加载

#### Scenario: 横切层无条件加载

- **WHEN** 任意类型的项目进入并加载规范
- **THEN** 无条件加载横切层文件（`AGENTS.md`、`AGENTS-language.md`、`AGENTS-project.md`）

#### Scenario: 事件触发层

- **WHEN** 会话中遇到飞书链接或执行 openspec 操作
- **THEN** 分别加载 `AGENTS-feishu.md` 或 `AGENTS-openspec.md`

### Requirement: 项目类型加载规则

项目类型到加载层的规则 SHALL 由 `AGENTS-project.md` 定义，且 SHALL 仅以「项目类型 → 加载哪些层」表述，SHALL NOT 复制层成员清单。程序项目 SHALL 加载横切层、对应语言规范、`AGENTS-comments.md`、`AGENTS-docs.md` 及触发层命中项；配置项目 SHALL 加载横切层及触发层命中项；文档项目 SHALL 加载横切层、`AGENTS-notebook.md` 及触发层命中项。

#### Scenario: 程序项目加载组合

- **WHEN** 判定为程序项目
- **THEN** 加载横切层 + 对应语言规范 + `AGENTS-comments.md` + `AGENTS-docs.md` + 触发层命中项

#### Scenario: 不复制成员清单

- **WHEN** 阅读 `AGENTS-project.md` 的加载规则
- **THEN** 规则 SHALL 只描述「类型 → 层」，具体文件清单 SHALL 指向 `AGENTS.md` 层归属表

### Requirement: 元数据标准

每个 `AGENTS-*.md` SHALL 在文末包含元数据块。必备字段为「最后更新」（`YYYY-MM-DD`）与「版本」（`x.y`）；可选字段为归属层、相关文件、参考规范。元数据块 SHALL NOT 出现内容重复的行。

#### Scenario: 缺失补齐

- **WHEN** 某规范文件缺少「最后更新」或「版本」
- **THEN** 该文件 SHALL 视为元数据不合规，须补齐

#### Scenario: 禁止重复行

- **WHEN** 某规范文件元数据块出现两行相同字段
- **THEN** 该文件 SHALL 视为不合规，须删除重复行

### Requirement: 模态标记统一

规范体系 SHALL 统一使用方括号模态标记：`[必须]`、`[禁止]`、`[推荐]`、`[参考]`。规范文件 SHALL NOT 使用 `SHALL`/`MUST` 大写英文模态词，也 SHALL NOT 使用加粗「必须」「禁止」等混用标记。

#### Scenario: 标记统一

- **WHEN** 审查任一规范文件
- **THEN** 其模态标记 SHALL 一律为方括号形式，SHALL NOT 出现 SHALL/MUST 或加粗模态词

### Requirement: 引用格式

规范文件之间的引用 SHALL 使用相对路径 `./AGENTS-x.md` 加章节锚 `§x.y` 的形式。引用 SHALL NOT 仅写「§章节名」而无可定位的编号锚点。

#### Scenario: 可定位引用

- **WHEN** 某规范文件引用另一规范文件的某章节
- **THEN** 引用形式 SHALL 为 `./AGENTS-x.md §x.y`
