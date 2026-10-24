# Proposal

## Why

`and-design-audit` 只读审计（2026-10-24 会话，双口径文档审计报告）发现本项目设计文档体系存在六处缺口与失配：三处 [必须] 档位置违规（根 `LICENSE` 缺失、`docs/getting-started/` 无条件必建而未建、`docs/technical/` 细化链必需层整层缺失）、两处文档类型归属失配（`docs/architecture/README.md` 为枚举外类型、`docs/ops-skills-manual.md` 直落 `docs/` 根无类型落点）、一处声明面失配（`openspec/config.yaml` context 引用不存在的 `AGENTS-worktree-governance.md`）。

其中 `docs/technical/` 的缺失最重：skill 系统是本项目核心「程序」（SKILL.md + references 为其实现），按细化链（`./norms/AGENTS-project.md` §6.3）应具备「愿景 → 架构 → 技术方案 → 实现」的完整上游，当前其族级设计知识（四件套交接契约、报告即契约、审计族判据互补、共享引擎口径、执行入口矩阵）没有任何设计/规划文档承载，只散落在各 skill 实现内部。现在补齐，使文档体系回归规范合规，并为后续 skill 升级提供细化链上游。

## What Changes

- 新建根 `LICENSE`（[必须]，`./norms/AGENTS-docs.md` §1.1；许可证类型默认 MIT，记录为假设，可由人调整）
- 新建 `docs/getting-started/`（`installation.md` + `quick-start.md`；内容源自根 `README.md` 快速开始与 `cli/README.md`，不复述其细节）
- 删除 `docs/architecture/README.md`（枚举外类型，人已裁决）：系统概览段并入 `docs/architecture/business.md` §1；`docs/roadmap.md` 三处引用改指 `business.md`
- 迁移 `docs/ops-skills-manual.md` → `docs/user-guide/ops-skills-manual.md`（运行者手册归位 user-guide 类型落点，人已裁决）：同步活引用三处——`./norms/AGENTS-skill.md` §三 指针路径、根 `README.md`、`docs/architecture/business.md`
- 新建 `docs/technical/skill-system/` 技术方案层：`README.md`（总览 + 决策摘要）+ 四拆篇（治理环交接契约 / 审计族判据互补 / 共享引擎口径 / 执行入口矩阵），每篇引用 `docs/architecture/application.md` 上游章节（`./norms/AGENTS-docs.md` §1.7）
- 修正 `openspec/config.yaml` context 悬空指针：`AGENTS-worktree-governance.md §八` → `skills/and-env-tidy/references/governance-standards.md §八`（现行权威，见 `../AGENTS.md` §二 注记）

不改变：skill 行为与各 skill `references/` 行为标准正文（单一权威不动）、守卫脚本与 CLI 代码、`.opencode/` 装配面、历史产物（归档 change、治理报告、测试证据不改写）。

## Capabilities

### New Capabilities

（无——本 change 为纯文档与声明面修正，无 spec 级行为变化，已声明 `skip_specs: true`。）

### Modified Capabilities

（无——不触碰任何 skill 行为契约；`./norms/AGENTS-skill.md` 仅指针路径更新，规则正文不变，属规范内容变更，按 `../AGENTS.md` §六.9 与 `./norms/AGENTS-openspec.md` §一 走 skip_specs，不建行为 spec。）

## Impact

- 文档面：`docs/`（新增 `getting-started/`、`user-guide/`、`technical/skill-system/`；移除 `architecture/README.md`）、根 `LICENSE`（新）、根 `README.md`（引用行）、`docs/architecture/business.md`（概览段并入 + 手册引用行）、`docs/roadmap.md`（三处引用改指）
- 规范面：`./norms/AGENTS-skill.md` §三 与「相关文件」行的手册指针路径更新（仅路径，规则正文不动）
- 声明面：`openspec/config.yaml` context 一行指针修正
- 不涉及：`cli/` 代码、`skills/` 实现与守卫脚本、`.opencode/` 装配面、归档与迭代层历史产物
