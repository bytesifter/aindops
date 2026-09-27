# Spec Delta

## MODIFIED Requirements

### Requirement: and install 部署到目标项目

`and install` SHALL 以**当前工作目录**为目标项目部署（方案 A）：用户在目标项目内执行 `and install --repo <AndOps仓库>`。目标项目路径 SHALL 取当前目录，不再以位置参数传入。AGENTS.md 部署 SHALL 走模板渲染（见 AGENTS.md 规范入口拷贝）；command 与 skills 配置行为不变。当前目录无效（不存在/不可写/非目录）时 SHALL 报错并停止。

#### Scenario: 全新目标项目安装

- **WHEN** 用户在尚无任何 AndOps 配置的目标项目目录内执行 `and install --repo <AndOps>`
- **THEN** CLI SHALL 生成 AGENTS.md 指针、部署全部 and-* command 文件、写入 skills 数组配置，并报告每项完成状态

#### Scenario: 无效目标路径

- **WHEN** 当前工作目录不存在或不可写
- **THEN** CLI SHALL 报错说明原因并停止，不产生部分部署

#### Scenario: 当前目录为目标

- **WHEN** 用户在目标项目目录内执行 `and install --repo <AndOps>`
- **THEN** CLI SHALL 以当前目录为目标，部署 AGENTS.md 指针、command、skills 配置

#### Scenario: 缺失仓库参数

- **WHEN** 用户执行 `and install` 且未提供 `--repo`
- **THEN** CLI SHALL 使用默认 AndOps 仓库路径（`D:/code/myagents.md`）并提示

### Requirement: AGENTS.md 规范入口拷贝

`and install` SHALL 从 `cli/templates/AGENTS.md.template` 读取模板，替换 `{{PROJECT_NAME}}`（目标项目名）与 `{{ANDOPS_REPO}}`（AndOps 仓库路径）占位符，生成目标项目的 `AGENTS.md` 指针。目标项目已存在 `AGENTS.md` 时 SHALL 中断该步骤并提示人工先处理，SHALL NOT 自动覆盖、不询问覆盖、不合并。SHALL NOT 拷贝 AndOps 仓库根的完整 AGENTS.md。

#### Scenario: 首次拷贝

- **WHEN** 目标项目无 `AGENTS.md`
- **THEN** CLI SHALL 读模板、替换 `{{PROJECT_NAME}}` 与 `{{ANDOPS_REPO}}` 占位符，生成目标项目 AGENTS.md 指针（引用 AndOps 规范体系路径），无残留占位符

#### Scenario: 已存在 AGENTS.md

- **WHEN** 目标项目已存在 `AGENTS.md`
- **THEN** CLI SHALL 报告存在并中断该步骤，提示人工先处理，SHALL NOT 覆盖或自动改写
