# Design

## Context

本 change 创建团队级愿景文档 `docs/process-vision.md`（myagents.md 仓库）。动机见 proposal.md - Why。目标仓库现状：根目录为 AGENTS-*.md（agent 行为规范）+ openspec/（已治理 5 个 audit/validate 类 spec + 6 个 change）+ skills/，尚无 docs/ 目录、无"产研流程"领域内容。已有 `ai-native-process-test-framework` 定义了三阶段测试框架规范，本愿景在其上层提供参照系。

## Goals / Non-Goals

**Goals:**
- 愿景文档内容去项目化，不绑定任何具体项目、不出现具体部署载体/技术选型。
- 明确愿景与产品路线图"两张地图"分开演进的关系。
- 为愿景后续演化预留治理载体（本 change 即 myagents.md openspec 治理下的首例流程领域 change）。

**Non-Goals:**
- 不修改任何项目代码（myagent 等）。
- 不将愿景放入 openspec/（愿景是散文文档，非契约 spec）。
- 不纳入具体项目的环境配置、CI 管线、测试套件等实现细节（那是各项目自己的事）。

## Decisions

### D1 载体：docs/ 下普通 markdown 文档

**决策**：愿景文档放 `myagents.md/docs/process-vision.md`，普通 markdown，不进 openspec/、不进 articles/。
**理由**：愿景是散文（给人读、定方向），不是契约（可校验 spec）。对标 myagent 的 `docs/roadmap.md`（产品愿景是文档，openspec specs 是其下契约层）。articles/ 定位为宣传文章，不承载愿景。
**备选**：放 openspec/ 内——错位（愿景非契约）；放 articles/——定位不符。

### D2 去项目化纪律

**决策**：愿景内容不出现任何具体项目名、部署载体名（如 helm/k8s）、技术选型名。仅保留通用概念（四层流程、三阶段环境、成熟度阶梯）。
**理由**：团队级规范跨项目适用，绑定具体项目即失效。对齐 `ai-native-process-test-framework` 先例（tasks 3.1 已明确全文去项目化）。
**备选**：直接引用 myagent 现状作为示例——违背团队级定位，否决。

### D3 两张地图关系

**决策**：产品路线图（项目级，各项目自持）与产研流程愿景（团队级，本文件）分开演进；项目引用愿景但不改写它；愿景文档内明确此关系。
**理由**：两类内容生命周期、归属、受众不同，混写互相污染（产品细节 vs 流程细节）。
**备选**：愿景并入某项目 roadmap——绑定单一项目，否决。

### D4 内容结构：七节

**决策**：愿景文档按七节组织：定位一句话 / 两张地图 / 核心命题（流程四层+环境三阶段+纪律）/ 角色分工 / 范围边界 / 成熟度演进 / 治理约定。
**理由**：七节各自自洽、覆盖团队级产研流程的完整命题，文档结构即内容清单，便于演进与核对。
**备选**：自由散文——结构不可核对，否决。

### D5 与 ai-native-process-test-framework 的关系

**决策**：愿景为上层参照系（回答"往哪走"），test-framework 等为契约层规范（回答"具体怎么做"）。愿景文档在治理约定一节说明此关系。
**理由**：避免重复定义；test-framework 已存在且去项目化，愿景引用而非替代它。
**备选**：愿景内重写三阶段框架——重复，否决。

### D6 治理模式：openspec change 驱动

**决策**：愿景文档的创建与修订经 myagents.md openspec change 驱动（本 change 为首例），沿用既有 6 个 change 的模式；文档自身含治理约定（更新/版本化）。
**理由**：myagents.md 是活 openspec 项目，change 轨迹可审、可回溯；roadmap 更新先例一致。
**备选**：直接改文档无 change——无轨迹，否决。

### D7 skip_specs（对齐 §六.9）

**决策**：本 change 在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。
**理由**：`AGENTS.md` §六.9 规定规范/文档内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约；愿景是散文文档，非 skill 行为契约，建 `process-vision` 行为 spec 即违规。
**备选**：建行为 spec 描述文档内容——违反 §六.9，否决。

## Risks / Trade-offs

- [愿景文档与提案内容漂移] → 七节结构即内容清单，归档后按 proposal What Changes 核对。
- [与 test-framework 重复或冲突] → D5 明确上下层关系，愿景只引用不重写。
- ["去项目化"执行不彻底] → 实现任务含自检项（全文扫描具体项目名/载体名）。

## Migration Plan

1. 创建 `docs/` 目录与 `docs/process-vision.md`，按七节写入去项目化内容（对应 proposal What Changes）。
2. 自检：全文无具体项目名/部署载体/技术选型；关系说明到位。
3. 按需在 AGENTS-docs 或 README 加入愿景文档指针（可选，实现时定）。
4. 无回滚需求（纯新增文档；误改可 git revert）。

## Open Questions

无（愿景内容七节、载体、治理模式均已在此前探索中定稿）。
