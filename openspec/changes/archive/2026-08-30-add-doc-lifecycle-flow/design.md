# design.md - add-doc-lifecycle-flow

## Context

程序项目迭代（myagent 为例）的流程缺口：`AGENTS-project.md` §六 只有代码开发流程（TDD/质量门禁），无文档产物生命周期；`AGENTS-docs.md` 只规定格式与变更映射，无技术方案落点；proposal 上游引用无强制，change 可脱离 愿景→架构 凭空产生。详见 proposal.md - Why。

本设计覆盖三个规范文件的修改点 + 一个新审计 skill（面向新 change，生成后手动执行）。

## Goals / Non-Goals

**Goals**
- 在 AGENTS-project.md 定义文档产物生命周期流程（细化链 + 升级从愿景逐层向下 + 开工前上游确认）。
- 在 AGENTS-openspec.md 增加 proposal 上游引用完整性检查（技术方案为升级类必须层）。
- 在 AGENTS-docs.md 定义技术方案文档落点（升级类必须有）与变更映射。
- 新建 audit-openspec skill，对新 change 沿细化链做四维审计，用户生成后手动执行。

**Non-Goals**
- 不改既有代码开发流程（TDD/质量门禁等现有条目原样保留）。
- 不改文档格式要点（markdown 规范等既有条目）。
- 审计 skill 不做自动修复（只读体检 + 提示方向）。
- 存量 change 不审计、不回填上游引用；新规范从新 change 生效。
- 文档现实对齐（change 与代码相符）不在审计射程——那是 openspec specs + 测试的职责，审计只查 change 与上游设计的一致性。

## Decisions

### D1: 流程规范放 AGENTS-project.md（而非 AGENTS-docs.md）

**决策**：文档产物生命周期流程（细化链、上游确认义务）写入 `AGENTS-project.md` §六 新增 6.3；`AGENTS-docs.md` 只负责"文档长什么样"（落点/结构/格式）。

**理由**：与用户明确定位一致——"project 定义流程，docs 定义文档"。AGENTS-project.md 已有 §六 程序项目开发流程（含 6.1 TDD / 6.2 质量门禁），文档生命周期流程同属"项目开发流程"，放同一章节内聚；AGENTS-docs.md 保持"文档产物规范"单一职责，不混入流程。

**备选**：
- *流程写入 AGENTS-docs.md*：职责混淆（docs 应管产物形态不管流程），且与"文档规范"主题冲突。否决。

### D2: 上游引用 = proposal 显式声明（方案 B）

**决策**：proposal 的 Why/Impact 显式引用三层上游（愿景任务 ID / 架构章节 / 技术方案路径），审计 skill 靠这些引用反推上游链做四维检查。缺失层须显式标注"该层不存在"。

**理由**：引用是审计的锚点——有引用才能核对"change 是否忠实继承上游"。三层上游引用为**从零建立**的强制（现无 roadmap 引用先例可扩展），机制上以 proposal 显式引用为审计锚点，让审计可机械化核对（grep proposal 中的引用路径）。

**备选**：
- *按 spec 名反向映射上游*（方案 A）：靠命名猜测归属，脆弱且多对多模糊。否决。
- *技术方案目录归属*（方案 C）：依赖 docs/technical/ 成熟，当前技术方案层尚未建立。否决（作为 D2 的前置演进）。

### D3: 审计 skill 镜像 validate-article 三层结构

**决策**：`skills/audit-openspec/` 复用 validate-article 的成熟结构——L1 引用完整性（`lint.py` 确定性脚本，grep proposal 的三层引用）+ L2 结构质量（AI 判断四维：存在/清晰/粒度/偏差）+ L3 一致性核查（change vs 上游文档 vs 代码现状）。每层输出 通过/缺失/偏差 + 依据。

**理由**：validate-article 是规范仓库已验证的 skill 模板（L1 脚本 + L2/L3 AI 判断 + references/ 权威源），镜像它降低新 skill 的设计成本，且保持校验工具风格一致。

**备选**：
- *仅 L1 脚本化*：存在/清晰/粒度/偏差多是语义判断，脚本难以覆盖。否决。
- *仅 AI 判断无脚本*：引用完整性可确定性检查，纯 AI 判断易漏。否决（两层结合）。

### D4: 审计只读 + 修复建议

**决策**：审计 skill 只报告（四维 通过/缺失/偏差 + 依据 + 修复建议），不自动改 change 或上游文档；修复由人决策。镜像 validate-article"L2/L3 永远只报告"的惯例。

**理由**：审计对象是文档产物（change 与规范），自动改写会掩盖人的设计意图；"报问题不改"让审计可安全地在任意阶段执行。

### D5: 技术方案落点 = docs/technical/<topic>/（升级类必须）

**决策**：`AGENTS-docs.md` 新增技术方案目录约定 `docs/technical/<topic>/`，README.md 为方案总览（含决策摘要），复杂方案按需拆篇（<detail>.md）；每篇开头须引用其上游架构文档章节。技术方案对**升级类 change 为必须层**——升级迭代须生成对应技术文档，不得以 change 的 design.md 临时充当；仅常规修正允许显式标注"该层不存在"。变更-文档映射表新增技术方案类变更行。

**理由**：升级从愿景逐层向下细化到技术文档，技术方案是设计链的最末层与 change 的直接边界；topic 目录让一个方案可拆多篇保持单一主题；引用上游章节使技术方案挂在细化链上（D2 的引用锚点有落点）。

### D6: 审计触发 = 手动执行独立命令

**决策**：audit-openspec 为独立命令，由用户在 change 生成后**手动执行**验证，不接入 openspec-propose/apply/archive 自动门禁；面向新生成的 change，存量 change 不在射程内。

**理由**：审计是人工工作流的一环（生成 change → 手动审计 → 修正 → 实施），非自动门槛；存量 change 无上游引用，审计它们需要语义推断上游，成本高且非当前痛点。手动执行让 skill 可安全地在任意阶段对任意 change 运行。

## Risks / Trade-offs

- [存量 change 无上游引用] → 存量 change 不审计、不回填历史引用（Non-Goals），新规范从新 change 生效。
- [技术方案层在 myagent 尚未建立（无 docs/technical/）] → 升级从愿景逐层向下细化时自然产出首个技术文档；审计对"声明缺位但已说明"不判硬性缺失。
- [上游引用强制增加 propose 负担] → 三层引用多为既有信息（愿景任务、架构章节可定位），成本低；缺失层可显式标注，非硬性阻塞。
- [审计四维"清晰度/粒度"主观] → L2 由 AI 判断 + 引用依据，允许人工覆核；确定性部分（存在性/引用完整性）由 L1 脚本保证。

## Migration Plan

1. 修改 AGENTS-project.md（§六 新增 6.3 文档产物生命周期流程）。
2. 修改 AGENTS-openspec.md（§二 propose 检查新增上游引用完整性行）。
3. 修改 AGENTS-docs.md（§一 技术方案落点 + §三 变更映射）。
4. 新建 skills/audit-openspec/（SKILL.md + lint.py + references/），镜像 validate-article 结构。
5. 用 audit-openspec 对本 change 自身做一次审计（dogfood），确认 skill 可用。

**回滚**：三处规范修改相互独立可单条回退；审计 skill 是新增目录，删除即回滚；本 change 不改任何既有规范条目。

## Open Questions

- **上游引用格式**：三层引用是否需要统一格式（如 proposal 中一个固定引用块），还是自由文本引用？首版自由文本 + 关键路径可 grep。
