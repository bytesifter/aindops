# Proposal

## Why

v2 文章（`articles/ai-native-software-engineering-shape-v2.md`）存在两个可指认的框架性缺陷：其一，标题与题眼"岗位消失之后，软件工程还剩什么"把"岗位消失"当作既定前提，而该前提既与团队精炼后的模型相悖（AI 替代的是技能，不是岗位），又落入网上"岗位消失"恐慌叙事（标题党/焦虑型话语）的语境——主流权威（梅宏、黄仁勋、吴恩达、Anthropic 报告）正一致反驳"岗位消失"，标题站在了被反驳的那一极，按自家 AGENTS-article.md §3.7 红线审查有"夸张"嫌疑；其二，组织模型仍锚在"环节 × 参与度"上，把"环节"当作基本单元，而团队讨论后确认：软件工程真正的组织单元是技能（skill），岗位/角色只是"技能束 + 承载者（人）"的历史封装，环节只是技能的自然分组，应弱化为叙事骨架。

## What Changes

- **新增 `articles/ai-native-software-engineering-shape-v3.md`**：v3 技能中心重构版（九节连贯编号正文），v1/v2 文件保持不变（版本化模型：无后缀 = v1，`-v2` = v2，`-v3` = v3，保留思想演进对照）。
- 五处结构性升级（对比 v2）：
  - **E1 标题重构（避开恐慌语境）**：标题改为"AI 替代的是技能，不是岗位"，题眼从"岗位消失之后还剩什么"改为"软件工程的组织单元，从来不是岗位"；正文删除"岗位消失"前提，替换为"承载者切换"（岗位失去'必须由人承载'的根基，而非岗位消失）。
  - **E2 组织单元从环节移到技能**：§二 从"岗位 = 环节镜像"改写为"岗位 = 技能束 + 承载者（人）"；§四 组织坐标从"环节 × 参与度"升级为"技能 × 深度"，人/AI 都是技能承载者（结构对称），深度是同一技能的深浅（两个工程师同技能深度不同；AI 按构建配置的深度），混合承载 = 按深度分层，深度尽头 = 运行域（ODD），出域交接。
  - **E3 环节退场**：§五 明确环节（定义/执行/评审/验收/审计）降为叙事骨架、是技能的自然分组而非组织坐标，向读者自指 v2 模型的局限。
  - **E4 两端去角色化**：§七 将 v2"人守两端"从"角色特权"改写为"技能深度的现状陈述"——价值判断、最终验收、证据审计目前只有人达到必要深度；原始需求这项技能当前 AI 达不到（团队底线，绝不交出）。
  - **E5 功能分配挂技能坐标**：§六 将 Fitts' List 明确为"每个技能分别由谁承载、承载到多深"，分界线移动源于"机器擅长什么"前提变化。
- 保留 v2 全部强项：ODD/后备/交接、Fitts' List（含 arXiv 2505.04722）、MHC（Meaningful Human Control）、证据闸门/审计最慢、价值队列/目标日清（删角色化比喻如"PO 级别的 bug 日清"）。
- 理论锚点：沿用 v2 全部锚点（Sheridan & Verplank 1978、Parasuraman 2000、SAE J3016、arXiv 2410.06107、arXiv 2505.04722、arXiv 2506.12469、MHC、Human-in/on-the-loop），不新增虚构出处。
- 观点陈述显式标注为作者主张/观察（AGENTS-article.md §3.4 ②），可核实出处标 ①，推理标 ③，无无中生有断言。
- **不纳入**：L4/自动驾驶"落地视角"（责任/信任/经济/生态，留给未来续作独立 change）；"技能分类学/技能谱系表"的完整枚举（本文只给示例谱系，完整清单属成熟度专项范畴，避免本文范围过大）。
- **BREAKING**：无（纯新增文章产物，不影响任何规范或 skill 行为契约）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。

> 本 change 为 `articles/` 技术文章产物（触发层，撰写 articles 类文章）。按 `AGENTS.md` §六.9（规范内容变更走 `skip_specs`，`openspec/specs` 仅保留 skill 行为契约）与 AGENTS-article.md（文章不建行为 spec）在 `.openspec.yaml` 声明 `skip_specs: true`，不建行为 spec。

## Impact

- **新增**：`articles/ai-native-software-engineering-shape-v3.md`（九节连贯编号正文，约 3000-3800 字）。
- **不修改**：`articles/ai-native-software-engineering-shape.md`（v1 冻结）、`articles/ai-native-software-engineering-shape-v2.md`（v2 冻结）、`AGENTS-*.md` 规范文件、`skills/`、`openspec/specs`、`docs/process-vision.md`。
- **系统/环境**：无（纯文章产物）。
- **测试**：文章按 AGENTS-article.md 规范自检（连贯编号正文 / 标题内容化 / 事实纪律 ①②③ / 红线），并用 validate-article skill 校验。
