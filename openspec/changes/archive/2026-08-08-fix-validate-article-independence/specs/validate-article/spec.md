## MODIFIED Requirements

### Requirement: 跨项目可用

校验器 SHALL 作为用户级共享能力部署，在任意遵循文档规范的项目中生效，无需各项目单独配置。输入文章路径 SHALL 以用户显式指定为主；在未显式指定时，校验器 SHALL 仅在当前项目确实存在 `articles/` 或 `docs/` 目录时作为可选兜底扫描，不得将这两个目录假设为所有项目共有的约定。校验器 SHALL 自包含：其运行与说明 SHALL NOT 依赖任何 OpenSpec change 内部的设计编号，也 SHALL NOT 依赖外部规范文件的路径引用。

#### Scenario: 跨项目校验

- **WHEN** 在项目 A 与项目 B 中分别调用校验器
- **THEN** 两个项目均 SHALL 获得完整三层校验，无需项目内额外配置

#### Scenario: 用户显式指定路径

- **WHEN** 用户显式给出文章路径
- **THEN** 校验器 SHALL 直接使用该路径，不做任何目录假设

#### Scenario: 无约定目录时的兜底

- **WHEN** 用户未指定路径且当前项目不存在 `articles/` 或 `docs/` 目录
- **THEN** 校验器 SHALL NOT 报错或臆断候选文章位置，而 SHALL 提示用户提供文章路径

### Requirement: 自包含语言策略

校验器 SHALL 将输出语言策略内联在自身说明中，SHALL NOT 通过引用外部规范编号（如 OpenSpec change 内部设计编号 D8）或外部规范文件路径来表达该策略。

#### Scenario: 语言策略内联

- **WHEN** 阅读校验器的输出语言说明
- **THEN** 该说明 SHALL 完整描述语言边界（面向用户内容用简体中文、技术术语与代码标识符保留英文），且 SHALL NOT 出现指向外部文件或编号的引用
