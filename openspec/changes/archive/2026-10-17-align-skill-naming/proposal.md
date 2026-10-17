# Proposal

## Why

`norms/AGENTS-skill.md` §二 对 skill 命名**只有一行**：`and-<name>`（`and-` 为保留前缀）——**`<name>` 该怎么起，规范是空的**。现有 12 个 skill 因此长出**三种语法**，并暴露两类破口：

- **形状不可预测**：后缀分三种长相——只报动作（`qualify` / `admit` / `tidy` / `discard` / `release` / `readiness`）、只报对象（`machine`）、对象+动作（`norm-audit` 等审计族）。看名字猜不出家族。
- **历史遗留与缺段**：`and-validate-article` 是唯一的"动作在前"残骸（旧 `audit-norms` 时代的段序）；`and-machine` 有对象无动作（它是唯一"整个域 = 一个 skill"者）；`and-readiness` 的第三段是**状态词**而非动作。

这不是新问题——治理报告里留有一份会话「Skill 命名规范混乱问题探讨」（2026-10-10 起，10-13 回收）。规则缺位是根因；补一行规则即可收敛。

## What Changes

- **立规则**：skill 名 [必须] 为 **`and-<对象>-<动作>`**——段2 = 作用**对象**，段3 = 施加**动作**；两段 [必须] 都在，段序固定（对象在前、动作在后）。写入 `norms/AGENTS-skill.md` §二。
- **按规则改名 8 个 skill**（**五处对齐**：skill 目录名 = `SKILL.md` 的 `name` = openspec spec ID = command 名 = `.opencode/skills/` 副本目录名）：

  | 现名 | 新名 | 对象 | 动作 |
  |------|------|------|------|
  | `and-qualify` | `and-feature-qualify` | feature | qualify |
  | `and-admit` | `and-feature-admit` | feature | admit |
  | `and-discard` | `and-feature-discard` | feature | discard |
  | `and-tidy` | `and-env-tidy` | env | tidy |
  | `and-readiness` | `and-env-ready` | env | ready |
  | `and-release` | `and-version-release` | version | release |
  | `and-machine` | `and-machine-manage` | machine | manage |
  | `and-validate-article` | `and-article-validate` | article | validate（修段序） |

  **不变（4 个，已合规）**：`and-norm-audit` / `and-design-system-audit` / `and-implementation-audit` / `and-openspec-upstream-audit`。
- **[BREAKING] 下游影响**：`and-qualify` / `and-admit` / `and-discard` / `and-tidy` / `and-readiness` / `and-release` 六个**可分发** skill 改名后，下游项目里的 `/and-qualify` 等调用与文本引用全部失效（`and update` 只刷副本、不修下游引用），须在 `dev-notes/requirements/align-skill-naming/README.md` 列**下游承接项**。`and-machine` 为「仅本仓」（`distribute: false`），不波及下游。
- **不改行为**：本 change 只改**标识（名字与路径）**与**一条命名规则**；各 skill 的执行入口 / 门禁 / 义务 / 停止纪律语义**不变**。

## Capabilities

### New Capabilities

（无。）

### Modified Capabilities

（无——本 change 为**命名规范 + 标识改名**：命名规则属**规范**（`norms/AGENTS-skill.md`），按 `AGENTS.md` §六.9 规范变更走 `skip_specs`；skill 改名为**标识 / 路径**变更，skill 行为 spec（`openspec/specs/and-*`）为**指针式**且自带"行为标准变更不同步 spec"条款，按 `rename-skills-and` 先例作文件移动、spec 内容仅同步名字。）

> 本 change 无 spec 级行为变更（`.openspec.yaml` 置 `skip_specs: true`）。

## Impact

- **规范**：`norms/AGENTS-skill.md`（§二 命名规则）。
- **skill 标识重命名**：`skills/`（8 目录）、`openspec/specs/`（8 spec 目录按文件移动）、`.opencode/commands/`（8 command 文件）、`.opencode/skills/`（8 副本目录）。
- **skill 内部自引用**：各 skill 的 `SKILL.md` / `references/*-standards.md` / `scripts/` / `tests/` 内对自身名的引用（尤其 `and-machine` 的脚本与测试、`and-readiness` 的 `check.sh`）。
- **跨 skill 引用**：各 skill 的「反触发」节互指（如 `and-readiness` 反触发里列 `and-qualify` / `and-admit` / `and-tidy` / `and-machine`）。
- **共享模块**：`skills/_shared/references/{base-definition,safety-redlines}.md`、`skills/_shared/tests/*`。
- **团队文档 / CLI**：`docs/{roadmap,ops-skills-manual,architecture/README}.md`、`norms/{AGENTS-deploy,AGENTS-glossary,AGENTS-code}.md`、`cli/`（模板与注册清单）、`.opencode/{andops.yaml,.andops-manifest.json}`、`.opencode/machines/*.env`（注释）。
- **不涉及**：生产部署、机器域行为、任何 skill 的逻辑语义、`openspec/changes/archive/**` 与 `articles/**` 历史。
