## ADDED Requirements

### Requirement: 默认值与规范分离

可迭代的默认值（工具版本、默认目录结构等）SHALL 集中在仓库根的 `agents-defaults.yaml`。规范文件 SHALL 只引用该文件，SHALL NOT 在规则正文中写死具体工具版本号或某一种目录结构。项目以其自身声明文件（如 `go.mod`、`pyproject.toml`、`package.json`）为准；配置文件的值为项目未声明时的默认。

#### Scenario: 版本不写死在规范

- **WHEN** 规范需要表达语言或工具版本要求
- **THEN** 规范 SHALL 引用 `agents-defaults.yaml`，SHALL NOT 内联具体版本号

#### Scenario: 项目声明优先

- **WHEN** 项目声明文件与 `agents-defaults.yaml` 的默认值不一致
- **THEN** 以项目声明文件为准，默认值仅作未声明时的兜底

#### Scenario: 目录结构给出默认而非唯一

- **WHEN** 规范描述目录结构
- **THEN** 该结构 SHALL 表述为可被项目调整的默认值，SHALL NOT 表述为「所有项目统一」的硬性要求
