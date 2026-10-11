# Proposal

## Why

`refine-and-doctor` 把 `and-doctor` 收窄到「`.opencode` 配置层」，只审 / 修配置声明。于是：

- 它**诊断不了项目的其余面** —— 机器、skill、项目实现、制品，出了问题它看不见；
- **项目层配置无人能修** —— `deploy/envs/<env>.env` 这类项目层配置，ops 三件套明文「无修复能力」、而 `and-doctor` 的对象又不含 `deploy/`，留了一条缝；
- **名字与范围脱节** —— 「配置层自理」撑不起它该管的「项目就绪」。

需要把它**重画为项目的智能诊断器**：**诊断宽**（配置 / skill / 机器 / 项目实现 / 制品）、**修复窄**（只配置）、**整备**（制品预热与声明生成），并更名以配其范围。本 change 与「镜像与出网规范」（change `align-image-supply-and-config-declaration`，A）同批产生：A 定缝规范，本 change 定诊断器。

## What Changes

- **更名**：`and-doctor` → **`and-readiness`**。
- **重画为「项目智能诊断器」**（诊断宽 / 修复窄 / 整备）：
  - **诊断（只读 · 宽）**：配置（工具面 · 机器层面 · 项目层面）· skill · 机器 · 项目实现 · 制品。
  - **修复（写 · 窄）**：仅**配置问题**（缺补 / 错正），[禁止] 修**能力问题**（实现 / 运行态缺陷 —— 因不懂 `deploy/` 实现）。
  - **整备**：经**入口**驱动制品预热（`warm`）+ 生成声明（机器指针 `.opencode/machines/active`、项目级声明 `deploy/project.yaml`）。
  - **报告**：就绪度报告（人读 + `--json`）+ 红项引导到责任方。
- **红线重画**：由「[禁止] 审 `deploy/*` 实现 / [禁止] 判运行态」改为「[禁止] **机器写** / [禁止] **改实现**；**只读诊断**机器与实现的可观测形态」。
- **BREAKING（语义）**：`and-doctor` 退役（更名 + 重画范围）。

## Capabilities

### New Capabilities

- `and-readiness`: 项目的**智能诊断 + 配置自理**能力 —— 宽诊断（配置/skill/机器/项目实现/制品）+ 窄修复（只配置）+ 整备（制品预热、声明生成）+ 就绪度报告。取代 `and-doctor`。

### Modified Capabilities

- `and-doctor`: **退役**（更名并重画为 `and-readiness`；原「仅 `.opencode` 配置层」作用对象与「[禁止] 审 `deploy/*`」红线作废）。

## Impact

- **skill**：`skills/and-doctor/` → `skills/and-readiness/`（`SKILL.md` / `references/` / `scripts/checks/check.sh`）；`.opencode/` 副本同步。
- **spec**：`openspec/specs/and-readiness/`（新增采用）· `openspec/specs/and-doctor/`（退役）。
- **文档**：`docs/ops-skills-manual.md`、`docs/process-vision.md`。
- **依赖（同批）**：change A（镜像与出网规范）—— `deploy/project.yaml` 的**规范定义**与「镜像清单」在 A；本 change 只定 readiness 的**诊断/生成**能力。
- **非目标**：不改 `and-machine` 的机器供给 / 镜像本地化（归 A）；不改生产部署；不引入机器→项目程序化通道。
