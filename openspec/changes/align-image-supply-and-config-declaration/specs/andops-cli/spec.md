# Spec Delta

## MODIFIED Requirements

### Requirement: 项目声明面 scaffold（init）

`and init` SHALL 在目标项目生成项目声明面 `.opencode/andops.yaml`（读取 `cli/templates/andops.yaml.template`），含 `env`（环境层适用性，可选）与 `skills.and-tidy.idle_days` 默认值——作为项目**可迭代默认值与环境层适用性**的声明。**当前机器指针 SHALL NOT 出现在本文件**：其唯一归属为机器层 `.opencode/machines/active`。目标项目已存在该文件时 SHALL NOT 覆盖（其内容归项目所有），仅报告。模板缺失时 SHALL 跳过该步骤并报告，[禁止] 臆断生成。

#### Scenario: 全新项目 init 生成声明面

- **WHEN** 目标项目无 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL 从模板生成 `.opencode/andops.yaml`（含 `skills.and-tidy.idle_days`，**不含 `active`**）并报告完成

#### Scenario: 已存在声明面不覆盖

- **WHEN** 目标项目已存在 `.opencode/andops.yaml` 且执行 `and init`
- **THEN** CLI SHALL NOT 覆盖其内容，仅报告其存在

#### Scenario: 模板缺失跳过

- **WHEN** `cli/templates/andops.yaml.template` 缺失
- **THEN** CLI SHALL 跳过声明面生成并报告，其余部署步骤照常执行

#### Scenario: 机器指针不出现在声明面

- **WHEN** 检查 `and init` 生成的 `.opencode/andops.yaml`
- **THEN** 其中 SHALL NOT 含 `active` 键；当前机器指针唯一位于 `.opencode/machines/active`
