# Proposal

## Why

`and init` / `and update` 是**机械安装**——部署 AGENTS.md 指针、`/and-*` 命令与 skills 副本，并把项目声明面生成为**空壳**：`.opencode/andops.yaml` 的 `active` 留空、`.opencode/machines/` 只有一个 `.gitkeep`。它不做语义判断：这个项目是否**需要**环境配置、配置项是否**自洽**、`deploy/deploy.sh` 是否**真实现**了契约。

于是"工具装好 → 环境可跑"之间没有承重件。本仓数十份 `dev-notes/test-reports/`、`dev-notes/governance/` 的环境层长期记「未执行」——环路**形式闭合、实质断链**。还叠加一处结构矛盾：`cli/src/opencode.ts` 的 `deployMachinesFace()` 无条件给下游建空 `machines/`，而其唯一消费者 `and-machine`（`metadata.distribute:false`）不可分发，下游"有面无人"。

需要一个新的**智能**自理能力：对 AndOps 在一个项目里的落地做**自检**（判定适用性、语义自洽、契约质量），并**引导配置完成**，让 `and-qualify` 等 skill 真正可用。

## What Changes

- 新增**独立** skill `and-doctor`（**可分发**、智能层；与 `and-machine` 的机器域正交）：职责 = **AndOps 自检 + 引导配置**；对象 = AndOps 在项目里的落地（工具面 / `.opencode` 声明面 / 环境前置）。
- **自检阶梯**（逐阶只读判定 + 红项引导）：工具面/漂移、指针面、声明面（`active`）、机器声明面（`machines/<active>.env` 与键自洽）、项目部署入口（存在性 + 契约**质量**）、执行/目标前置（`bash` / `ssh` / 目标机可达 / 密钥）、机器运行时（只读，委托）。
- **引导分档**：诊断（只读）→ 幂等修复（代跑 `and update` / 生成骨架文件，经确认）→ 人工引导清单（机器事实 / 密钥 / 入口实现由人做）。
- 产出**就绪度报告**（补上愿景闭环红线缺失的"证据落点"）。
- **边界**：机械动作归 `and` CLI；机器写动作（供给 / 修复 / 回收）归 `and-machine`；本 skill 只做智能判定与引导，不做破坏性动作。
- **文档登记**：`docs/ops-skills-manual.md` 增列 skill；`docs/process-vision.md` §五能力现状补"环境就绪 / 配置引导"能力行。

## Capabilities

### New Capabilities

- `and-doctor`: AndOps 自检与配置引导 skill 的采用声明与行为契约——执行上下文、自检阶梯、引导分档、证据落点与边界红线。

### Modified Capabilities

（无 —— 不改动既有 skill / CLI 的 spec 级行为。）

## Impact

- 新增 `skills/and-doctor/`（`SKILL.md` + `references/`，必要时 `scripts/checks/`）。
- 新增 skill spec `openspec/specs/and-doctor/spec.md`（采用声明 + 指针）。
- 文档：`docs/ops-skills-manual.md`（skill 一览 / 生命周期）、`docs/process-vision.md`（§五能力现状）。
- 部署：`and init` / `and update` 按目录发现 `and-*`，**无需改 CLI**；skill 副本与 command 随下次 `and update` 进入 `.opencode/`。
- 无破坏性变更。
