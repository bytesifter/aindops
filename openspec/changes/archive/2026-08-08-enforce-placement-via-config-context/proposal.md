## Why

程序项目代码文件乱放频发，根因有二：

1. **检查时机过晚**：现有规范只在归档前检查目录结构一致性（AGENTS-openspec.md §二、AGENTS-project.md §6.2），写代码时无任何约束，问题到归档才暴露。
2. **锚定遗留文件**：规范将 `openspec/project.md` 作为目录结构权威源，但该文件是 openspec 正在淘汰的遗留文件。openspec v1.7 的 `legacy-cleanup` 明确提示：「将 project.md 内容迁至 config.yaml 的 `context` 字段后删除该文件」，并指出 context「在每次 openspec 请求时注入，比旧 project.md 方式更可靠」。

规范锚定遗留文件、且检查时机过晚，导致放置问题无法在写代码时被约束。

## What Changes

- **BREAKING** 归档一致性检查对象变更：`openspec/project.md` -> `openspec/config.yaml` 的 `context` 字段（AGENTS-openspec.md §二、AGENTS-project.md §6.2 同步修改）
- 新增 propose 阶段存在性门禁：程序项目的 config.yaml `context` 必须包含目录结构描述，否则阻止 propose 完成
- 利用 openspec 原生注入：`context` 在 propose 与 apply 阶段自动注入 AI 上下文（instructions.js `<project_context>` 块），写代码时即可见目录结构，无需额外「读 project.md」行为钩子
- 新增 config.yaml 模板（要求 + 占位符，不含具体目录），覆盖 `context` 与可选 `operations.apply.guidance`
- 删除对 project.md 的所有引用与模板化（不模板化废弃文件）
- 新增迁移说明：已有 project.md 的项目，将有用内容迁至 config.yaml context 后删除该文件

## Capabilities

### New Capabilities

- `file-placement-enforcement`: 通过 config.yaml context 建立目录结构权威源，在 propose（存在性）与 archive（一致性）设阻断门禁，并利用 openspec 原生注入使放置规则在写代码时即可见

### Modified Capabilities

（无。`openspec/specs/` 当前为空，无既有 capability 被修改）

## Impact

- **受影响规范文件**：AGENTS-openspec.md（§二 archive 检查改对象 + 新增 config.yaml 模板节）、AGENTS-project.md（§6.2 质量门禁表同步）
- **受影响项目**：所有采用本规范体系的程序项目。已有 `openspec/project.md` 的需执行迁移；新建项目直接用 config.yaml context
- **依赖**：openspec v1.7+ 的 config.yaml context 注入机制（`instructions.js` 的 `<project_context>` 块，propose 与 apply 均注入）
- **非目标**：不引入机器级强制（pre-commit / CI / opencode 插件），仍为 AI 自检层面的阻断；真正的机器校验属后续工具层工作，本变更不覆盖
