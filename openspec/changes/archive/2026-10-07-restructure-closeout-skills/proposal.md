# Proposal

## Why

收口与看管三件套（现 `and-verify` / `and-integrate` / `and-dev-governance`）经多轮迭代后暴露出一组**同源的结构问题**——它们都来自"指令式（执行步骤 0..N）"的设计：

- **名字不符能力**：`and-verify` / `and-integrate` / `and-dev-governance` 的名字与其真实能力（准出 / 准入收口 / 环境收敛）不对应；`and-dev-governance` 尤甚。
- **无正式入参**：三个 skill 都没有参数与档位入口（第 1 轮已确认：命令无 `$ARGUMENTS`，参数仅靠"用户口头说、LLM 自己传"）。
- **默认值错层**：`session_idle_days`（skill 运行参数）躺在 `norms/agents-defaults.yaml`（规范默认值文件），违反该文件的自身定位（只收 工具版本 / 目录结构）。
- **报告模板不全**：admit/tidy 有模板，qualify 没有；且深度随档位变化未表达。
- **无项目声明面**：运维 skill 有一整类"项目提供、skill 消费"的事实（部署入口 / 环境 seed / 测试命令 / 参数）没有承载物，skill 只好靠"项目 AGENTS / 约定"松散声明。

本次把它们**一次重构为声明式**：只讲目标、入口、入参、边界、义务，让 AI 编排；同时正名、参数化、补模板、立项目声明面。

## What Changes

- **改名（标识）**：`and-verify → and-qualify`、`and-integrate → and-admit`、`and-dev-governance → and-tidy`；**skill 目录名 = SKILL.md name = spec ID = command 名 = `.opencode/` 副本目录名** 五处对齐。
- **声明式重构**：三个 `SKILL.md` 从「执行步骤」改为「**目标（可判定终态）/ 执行入口 / 入参 / 安全红线 / 需要做的事（义务，标注 门禁·义务·条件性义务·非门禁）/ 停止**」；对应 `references/*-standards.md` 口径同步为"终态 + 义务"。
- **入参 + 档位**：定义参数与档位——qualify/admit 用 `delivery`(默认)/`smoke`，tidy 用 `apply`(默认)/`report-only`；默认值三级来源：**本次输入 > 项目声明 > skill 默认**。
- **安全红线（永不随档位放宽）**：部署/集群变更必须经项目声明的部署入口；不可逆动作需人工确认；执行入口与"只写自己目标域"。
- **默认值迁移**：`session_idle_days` 迁出 `norms/agents-defaults.yaml` → 归 skill 默认 / 项目声明面。
- **报告模板**：补 `and-qualify` 的测试报告模板；统一头部元信息；模板加"摘要 / 明细"两层以承载档位。
- **项目声明面（新增）**：`.opencode/andops.yaml` 承载 部署入口 / 环境 seed / 测试命令 / skill 参数。
- **清理**：旧 command 文件、旧 skill 目录、旧 spec 目录、`agents-defaults.yaml` 的 `governance:` 段、`.opencode/skills/` 旧副本残留。
- **不改**：`openspec/changes/archive/**`（历史）、`articles/**`（已发）、`dev-notes/**` 历史报告与历史迭代需求。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本 change 为 skill 内部重构 + 标识改名：skill 行为正文在 `references/`；spec ID 改名按 `rename-skills-and` 先例作**文件移动**（spec 内容仅同步名字）；按本仓库约定，skill 行为变更不产生 spec delta。）

> 本 change 无 spec 级行为变更（`skip_specs: true`）。

## Impact

- **标识重命名**：`skills/`（3 目录）、`openspec/specs/`（3 目录）、`.opencode/commands/`（3 文件）、`.opencode/skills/`（3 目录 + `_shared`）
- **内容**：三个 `SKILL.md` + 三个 `references/*-standards.md`；`skills/_shared/references/{deploy,gate,classify}-contract.md`；`skills/_shared/worktree_*.py`（注释/Docstring）；`skills/and-release/SKILL.md`、`openspec/specs/andops-cli/spec.md`（互引旧名）
- **模板**：`skills/_shared/templates/*`（+ `.opencode/` 副本）
- **规范/文档**：`AGENTS.md`、`norms/AGENTS-glossary.md`、`norms/AGENTS-docs.md`、`norms/AGENTS-openspec.md`、`norms/agents-defaults.yaml`、`docs/ops-skills-manual.md`、`docs/process-vision.md`
- **新增**：`.opencode/andops.yaml`
- **不动**：`openspec/changes/archive/**`、`articles/**`、`dev-notes/governance/*`、`dev-notes/requirements/*`、`dev-notes/test-reports/*`
