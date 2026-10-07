# Design

## Context

见 `proposal.md - Why`。补充当前事实（已核对本仓库）：

- 三件套 `SKILL.md` 现结构：`硬边界 / 执行步骤 Step0..N / 停止纪律 / 标准驱动 / 反触发`。
- 各 skill 的 spec（`openspec/specs/<id>/spec.md`）：`Purpose` + 若干 `Requirement/Scenario`（采用声明 + 少量 requirement），并自带场景「行为正文变更不同步 spec」。
- **双副本**：`skills/` 与 `.opencode/skills/` 各一份（历史 `and-skills-single-source` 踩过僵尸副本）。
- 旧名命中（排除历史/已发）见 proposal Impact；改名须**五处对齐**。
- spec 策略先例：`rename-skills-and` 用 `skip_specs: true`，spec 目录改名按文件移动、**spec 内容不变**。

## Goals / Non-Goals

**Goals:** 声明式结构；正名（qualify/admit/tidy）；入参与档位；默认值归位；报告模板补齐；项目声明面。

**Non-Goals:**

- 不改 `and-release`（占位）。
- 不改 `openspec/changes/archive/**`、`articles/**`、`dev-notes/**` 历史。
- **不改三 skill 的核心行为语义**（入口门禁 / 门禁判定 / 合并 / 归档 / 清理 仍同），只改**表达方式 + 名字 + 入参**。
- 不在本次改 CLI（`and init/update`）去生成项目声明面——只立约定与文件。

## Decisions

**D1 改名映射（五处对齐：skill 目录 / SKILL.md name / spec ID / command / `.opencode/` 副本目录）**

| 旧 | 新 |
|----|----|
| `and-verify` | `and-qualify` |
| `and-integrate` | `and-admit` |
| `and-dev-governance` | `and-tidy` |

**D2 声明式结构（`SKILL.md` 骨架，替换「执行步骤」）**

```
【<name>】一句能力
目标（终态，AI 判定）
执行入口（安全项，不可参数化）
入参（参数 + 档位 + 默认来源）
安全红线（共享块，见 D7）
需要做的事（义务清单：标注 [门禁]/[义务]/[条件性义务]/[非门禁]）
停止（目标塌）
（保留：标准驱动 / 反触发 / 与共享模块协作边界）
```

**D3 入参 + 档位**

参数与档位：

| skill | 参数 | 默认 | 档位 |
|-------|------|------|------|
| and-qualify | `layers` | 按 AGENTS-test（unit 必跑） | `delivery`(默认)/`smoke` |
| and-admit | `only` | 全部 | `delivery`(默认)/`smoke` |
| and-tidy | `idle_days`、`recycle_scope` | 见默认来源 | `apply`(默认)/`report-only` |

默认值三级来源：**本次输入 > 项目声明（`andops.yaml`）> skill 默认**。

档位差异（`delivery` vs `smoke`）：

| 检查项 | delivery | smoke |
|--------|----------|-------|
| 入口门禁 / 部署经入口 / 不可逆确认 | ✓ | ✓（安全，永不放松） |
| 分层测试 | 全层 | 仅关键路径 |
| 测试报告兑现（G3） | ✓（缺报告→阻断） | ✗（不看报告） |
| 集成验证 | 三层全跑 | 仅 unit |
| 报告 | 完整 | 摘要 |

**D4 默认值迁移**：`session_idle_days` 从 `norms/agents-defaults.yaml` 的 `governance:` 段迁出，归 **skill 默认 + 项目声明面覆盖**；`agents-defaults.yaml` 回归只收规范默认（toolchain/layout），删除该段。各处指针（`gate-contract` / `classify-contract` / standards）同步。

**D5 报告模板**：补 `and-qualify` 分层测试报告模板；统一头部元信息（时间 / 应用 / 执行入口 / 标准版本 / 档位）；模板加**摘要 / 明细两层**以承载档位。归属 `_shared/templates/`（+ `.opencode/` 副本同步）。

**D6 项目声明面（新增）**：文件 `.opencode/andops.yaml`，承载 `deploy.entry` / `env.seed` / `test.{unit,integration,e2e}` / `skills.<name>.<param>`。`deploy-contract.md` 的「项目声明部署入口」改为指向本文件。**本次只立约定与示例文件，不改 CLI 生成。**

**D7 安全红线（共享块，永不随档位放宽）**：执行入口；部署/集群变更必须经项目声明的部署入口（[禁止] 直连 k8s）；不可逆动作需人工确认；只写自己目标域。落在 `_shared/references/`（新增或并入 `deploy-contract`），三 skill 指针引用。

**D8 双副本与清理**：`skills/` ↔ `.opencode/skills/` 同步；旧 command 文件 / 旧 skill 目录 / 旧 spec 目录 / `agents-defaults` 的 `governance:` 段 删除；收口时命令数 == skill 数。

**D9 spec 策略 = `skip_specs: true`**：沿用 `rename-skills-and` 先例——spec ID 改名作文件移动（spec 内容仅同步名字），行为正文在 `references/`，不产生 spec delta。

## Risks / Trade-offs

- **[风险] 一次改动面极大（跨 ~50 文件），易漏** → 缓解：tasks 分组 + 收口验证（grep 旧名=0；五处对齐；双副本一致；command==skill）。
- **[风险] 改名不彻底 → 僵尸副本 / 悬空引用** → 缓解：`git mv` 保 rename 识别 + 全量 grep 旧名。
- **[风险] 声明式放宽导致漏做** → 缓解：义务尽量可核对（脚本或 AI 判定）+ 安全红线独立成块、不受档位影响。
- **[风险] `.opencode/andops.yaml` 与 `openspec/config.yaml` 混淆** → 缓解：明确职责——前者=项目对 skill 的声明；后者=openspec 工具的配置。
- **[取舍] 不改 CLI 生成 `andops.yaml`** → 首次需手工创建；接受（后续迭代可补）。

## Migration Plan

- 改名用 `git mv`（保 rename 识别）；spec 目录同。
- 建议在同一 change 内分两阶段执行：**先内容重构**（D2/D3/D5/D4），**后标识改名与清理**（D1/D8）——减少"新名旧内容"并存窗口。
- 回滚：`git revert`。

## Open Questions

（无。）
