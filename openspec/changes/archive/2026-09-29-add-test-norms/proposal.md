# Proposal

## Why

测试主题的规则正文散落在 3 个规范文件中（`AGENTS-code.md` §1.5/§3、`AGENTS-project.md` §6.1/§6.2、`AGENTS-openspec.md` 引用），违反体系自身 §六.7「主题单一权威」——测试没有唯一的权威源。且现有条文全部是**单元测试维度**（覆盖率 80%、写 `tests/`、跑对应测试），愿景 `process-vision.md` 承诺的「验证分层」（本地单测 / 系统内接口测试 / 端到端测试，便宜的检查在本地、贵的在远程）没有任何规范落点，`tests/` 目录也无分层结构。

## What Changes

- **新建 `norms/AGENTS-test.md`**（程序项目层）：测试主题的唯一权威源，内容含
  - 测试分层：单元测试 / 系统内测试 / 端到端测试，各层职责、运行时机、成本取向（对齐愿景"验证分层"）
  - 测试目录：`tests/unit/`、`tests/integration/`、`tests/e2e/` 分层结构
  - 测试计划（Test Plan）：文档类型、落点 `docs/testing/<topic>/`、结构要点（引用 IEEE 829 / ISO 29119 权威源）
  - 测试过程：TDD 原则、质量门禁（从 `AGENTS-project.md` §6.1/§6.2 收拢）
  - 语言专项：各语言测试框架约定（从 `AGENTS-code.md` §3 收拢）
- **`AGENTS-project.md` §6.1/§6.2 收拢**：TDD / 质量门禁规则正文移入 `AGENTS-test.md`，原处改为指针引用（§六.7 单一权威）
- **`AGENTS-code.md` §1.5/§3 调整**：测试规则移入 `AGENTS-test.md`，原处改为指针引用
- **`AGENTS-openspec.md` 引用更新**：测试相关钩子表引用指向 `AGENTS-test.md`
- **`agents-defaults.yaml` layout 更新**：`tests/` 按层分目录（unit / integration / e2e）
- **`AGENTS.md` §二 层归属表**：程序项目层新增 `AGENTS-test.md` 一行
- **不改**：openspec change 流程、细化链（§6.3，双层文档产物链重构属后续独立 change）、需求文档类型、验收标准归属（归需求文档，不归测试规范）、skill 逻辑

## Capabilities

<!-- skip_specs: true —— 纯规范体系文档变更（新建测试规范 + 测试规则收拢 + 分层 + 目录更新），不改任何 skill 行为契约；规范内容变更走 skip_specs，符合 AGENTS.md §六.9 -->

### New Capabilities

<!-- 无：不引入新行为能力 -->

### Modified Capabilities

<!-- 无：skill 运行时经根 AGENTS.md 定位规范体系，不写死规范文件/章节；测试规范新建与规则收拢不影响任何 skill 契约 -->

## Impact

- 新建：`norms/AGENTS-test.md`（测试主题单一权威）
- 修改：`AGENTS.md` §二（层表加一行）、`AGENTS-project.md`（§6.1/§6.2 收拢为指针）、`AGENTS-code.md`（§1.5/§3 收拢为指针）、`AGENTS-openspec.md`（引用更新）、`agents-defaults.yaml`（layout 加 tests/ 分层）
- 不修改：`AGENTS-docs.md`、`AGENTS-notebook.md`、`AGENTS-article.md`、`AGENTS-feishu.md`、`AGENTS-language.md`、`openspec/config.yaml`、`cli/`、`skills/`
- 外部影响：无——skill 不写死规范文件/章节路径，审计类 skill 运行时抽取天然兼容；规则正文迁移不改行为
- 行为影响：测试规则从 3 处收拢到 1 处，新增分层定义（此前无）；`tests/` 目录从单一改为分层（新项目遵循，存量项目渐进迁移）
