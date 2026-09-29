# Proposal

## Why

v1 文章（`articles/ai-native-software-engineering-shape.md`）存在两个可指认的框架性缺陷：其一，参与度矩阵锚在 Sheridan 自动化阶梯上，视觉上把"类别转变"读成了"程度转变"——没有正面回答"AI-native 是更高的自动化吗"；其二，只有"设计视角"（能力就绪后组织该长什么样），把"审计最慢"当作一行流水账带过，未识别出它是结构性闸门。进一步澄清后确认：AI 写码端到端远未到自动驾驶意义上的 L4（当前约 L2-L3），矩阵必须框定为"设计蓝图"而非"现状报告"。用户希望保留 v1 原文、以独立文件产出 v2，以便日后对照观察思想演进。

## What Changes

- **新增 `articles/ai-native-software-engineering-shape-v2.md`**：v2 首篇重构版（九节连贯编号正文），v1 文件保持不变（版本化模型：无后缀 = v1 起点，`-v2` 后缀 = v2）。
- 五处结构性升级（对比 v1）：
  - **E1 不是更高自动化**：题眼前置"不是更自动化的开发"，§三 显式论证轴1（自动化=已知流程内谁执行，程度问题）/ 轴2（AI-native=流程来源由人切换为 AI 生成，类别问题）。
  - **E2 验收拆两层 + 审计提为出口闸门**：§六 将验收拆为客观证据层（AI 可查）与价值层（人拍板），消解"AI 验收 vs 价值抉择"张力；§七 审计与证据独立成节，论证"审计决定其他环节能 AI 化多快"（先建证据闸门，再放执行自动化）。
  - **E3 两端收尾**：§九 人新角色扩为"判断者 + 出资者 + 证据把关"，收在"入口价值抉择 / 出口证据审计"两端，对齐 `docs/process-vision.md` 的"人守两端"。
  - **O3 队列 ↔ 证据共振**：§八 目标日清依赖每日证据回流，与出口闸门衔接。
  - **§四 矩阵升级**：参与度矩阵补充自动驾驶分级（SAE J3016）的三个结构概念——运行域（ODD）/ 后备（fallback）/ 交接（handoff），并明确"矩阵是设计蓝图，不是现状报告"（端到端当前约 L2-L3，L4 仅窄切片）。
- 理论锚点：补引 Parasuraman、Sheridan & Wickens 2000（IEEE TSMC-A 30(3): 286-297，"按阶段独立定级"的学术背书）与 arXiv 2506.12469（agent 自主度按用户角色五级：操作者/协作者/顾问/审批者/旁观者）；沿用 v1 锚点（Sheridan & Verplank 1978、Fitts' List / HABA-MABA + arXiv 2505.04722、Meaningful Human Control、SE 3.0 / arXiv 2410.06107、Human-in/on-the-loop）。
- 观点陈述显式标注为作者主张/观察（AGENTS-article.md §3.4 ②），可核实出处标 ①，推理标 ③，无无中生有断言。
- **不纳入**：L4/自动驾驶"落地视角"（责任/信任/经济/生态，留给未来续作独立 change）；人才市场观察（"大厂停招纯前端"）经用户决定不纳入。
- **BREAKING**：无（纯新增文章产物，不影响任何规范或 skill 行为契约）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为 `articles/` 技术文章产物（触发层，撰写 articles 类文章）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）与 AGENTS-article.md（文章不建行为 spec）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **新增**：`articles/ai-native-software-engineering-shape-v2.md`（九节连贯编号正文，约 2800-3500 字）。
- **不修改**：`articles/ai-native-software-engineering-shape.md`（v1 冻结）、`AGENTS-*.md` 规范文件、`skills/`、`openspec/specs`、`docs/process-vision.md`。
- **系统/环境**：无（纯文章产物）。
- **测试**：文章按 AGENTS-article.md 规范自检（连贯编号正文 / 标题内容化 / 事实纪律 ① ② ③ / 红线），并用 validate-article skill 校验。
