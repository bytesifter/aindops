# Proposal

## Why

`@andops/cli` 的 `and install` 当前直接拷贝 AndOps 仓库根 AGENTS.md（完整规范路由表）到目标项目，但团队项目实际采用**指针式** AGENTS.md（如 myagent：一行指向用户级规范体系）。形态不匹配，且：
- 目标项目已有 AGENTS.md 时直接问"覆盖？"，可能覆盖项目自己的规范声明（如 go-example、py-example 有项目级规范）
- 执行位置语义模糊（install 用参数指定目标、update 用当前目录，不一致）
- CLI 无任何使用文档（cli/ 无 README，`and --help` 只有骨架），团队不知道怎么做

需要改为**指针模板渲染**：`and install` 读模板、替换路径占位符、生成项目 AGENTS.md 指针。

## What Changes

- **新增 `cli/templates/AGENTS.md.template`**：指针模板，含占位符 `{{PROJECT_NAME}}`、`{{ANDOPS_REPO}}`
- **修改 `cli/src/opencode.ts` 的 `copyAgentsMd`**：
  - 不再拷贝仓库根 AGENTS.md，改为读模板 → 替换占位符 → 写目标项目 AGENTS.md
  - 目标已有 AGENTS.md → **中断报错**，提示人工先处理（不自动覆盖/选择）
- **修改 `cli/src/index.ts` 执行位置**：方案 A——`and install` 以**当前目录**为目标项目（cd 到目标执行，like git）；`--repo` 仍指定 AndOps 仓库路径
- **新增 `cli/README.md`**：安装方式、执行位置、使用示例、模板说明
- 根 README 补"快速开始"节（可选）

## Capabilities

### New Capabilities

<!-- 无：修改既有 andops-cli 行为契约 -->

### Modified Capabilities

- `andops-cli`: AGENTS.md 部署从"拷贝完整规范"改为"模板渲染指针"；目标已有 AGENTS.md 时中断待人工处理；install 执行位置改为当前目录（方案 A）

## Impact

- 新增：`cli/templates/AGENTS.md.template`、`cli/README.md`
- 修改：`cli/src/opencode.ts`（copyAgentsMd 重写）、`cli/src/index.ts`（install 参数模型）
- 可选修改：根 `README.md`（快速开始节）
- 不修改：command 部署、skills 数组配置、其他 skill
- 行为变化：`and install <target>` 改为 `cd <target> && and install`（方案 A）
