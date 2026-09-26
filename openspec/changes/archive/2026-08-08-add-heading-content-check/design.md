## Context

validate-article 的 L2 可读性（SKILL.md）只查标题层级，不查「标题内容化」；层1规范 `AGENTS-article.md §3.1` 已要求标题内容化，但校验 skill 未对齐。已写文章（01/02）的 `## 题眼` 类标题校验检不出。本 change 在 skill 自包含地补上该检查。动机见 `proposal.md - Why`（纯 skill 级，skip_specs）。

## Goals / Non-Goals

**Goals:**

- validate-article 能检出「标题未内容化」（纯功能标签标题）并给内容化替代建议
- 检查逻辑自包含于 skill（references/article-types.md），不依赖 `AGENTS-article.md`，可独立分发
- 对齐层1规范 §3.1/§3.2 的语义

**Non-Goals:**

- 不改 spec（skip_specs，无 spec 行为契约变化）
- 不改 lint.py（L1 保持确定性，标题内容化是 L2 语义判断）
- 不改 AGENTS-article.md（层1规范保留为本项目知识）

## Decisions

### D1: 标题内容化放 L2（AI 判断），非 L1（lint.py）

**选择**：在 SKILL.md 的 L2 可读性子维度加入「标题内容化」检查，由 AI 判断标题是否总结本节内容。

**理由**：「标题是否内容化」是语义判断（需读标题 + 小节内容对比），确定性脚本难可靠判定；且保持 lint.py 零改动、零耦合，符合既有设计（L1=确定性小头，L2/L3=AI 主体）。

**备选**：lint.py 加词表匹配纯功能标签（确定性但把作者公式词硬编码进通用 skill，引入耦合，不取）。

### D2: 自包含——references 自带标题内容化指南

**选择**：在 `references/article-types.md` 新增「标题内容化」一节，含公式段功能 → 内容化标题示例；不引用 `AGENTS-article.md`。

**理由**：validate-article 是可分发产物，须自包含；层1规范（AGENTS-article.md）是项目知识。二者内容重叠但各自独立维护（符合「校验独立」架构），分发后不依赖本项目规范。

### D3: 判定阈值——允许「功能 + 内容」前缀

**选择**：判定「读者能否仅凭标题预判本节内容」；纯功能标签（题眼/学什么/收束/前置依赖/延伸思考）不合格；元信息章节（目标/前置/总结）允许「功能 + 内容」前缀（如「总结：…」）。

**理由**：与层1规范 §3.1/§3.2 阈值一致，避免过度标记常规标题。

## Risks / Trade-offs

- **[层1 与校验内容重叠漂移]** validate-article 的标题内容化指南与 AGENTS-article.md §3.1/§3.2 各自维护，可能漂移 -> 明确二者独立，改动时尽量保持一致；可接受成本，避免强耦合。
- **[AI 判断主观性]** 标题是否内容化无绝对标准 -> 报告给出依据（读标题+内容对比）而非纯打分，允许人工覆核。

## Migration Plan

无迁移。实现步骤：改 SKILL.md L2 可读性 -> article-types.md 加一节 -> 重跑 sync.sh -> 用文章 01 验证能检出 `## 题眼` 类标题。
