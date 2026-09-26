## Why

文章系列写作时，写作规划（飞书文档的 10 段式公式）把公式内部标签（题眼 / 学什么 / 收束 / 前置依赖 / 延伸思考）直接用作读者可见标题，读者无法仅凭标题预判内容，读起来突兀。根源在于规范体系（层1）缺乏「写作规划 + 文章规范」——没有规定「公式段名 ≠ 读者可见标题、读者标题应内容化」。校验 skill（层3）只能事后检出，无法在写作时预防。需建立层1规范，从写作时根治。

## What Changes

- 规范体系（myagents.md）新增 `AGENTS-writing.md`（层1规范），覆盖两部分：
  - **写作规划规范**：规定写作规划怎么写（定位 / 文章清单 / 大纲 / 公式 / 优先级 / 节奏）；大纲必须为每个章节给出内容化的读者可见标题，公式段名仅作内部标记
  - **文章规范**：标题内容化（公式段名 ≠ 读者标题）、公式渲染规则（题眼→内容化标题）、文章类型骨架、文章质量标准
- 确立三层模型：**层1规范（写作）→ 层2规划（飞书文档遵循层1）→ 层3校验（validate-article 独立）**
- 不改 validate-article skill（保持自包含，`fix-validate-article-independence` 不受影响）；不改飞书文档内容本身（它应遵循层1重新组织）

## Capabilities

### New Capabilities

- `writing-norms`: 写作规划与文章规范（层1）。规定「写作规划怎么写」与「读者可见标题须内容化」等文章质量标准，作为 LLM 写作时的遵循依据，从写作时预防公式标签漏进读者标题

### Modified Capabilities

（无 —— 本 change 新增层1规范，不改动 validate-article 能力）

## Impact

- 新增 `AGENTS-writing.md`（myagents.md 规范体系根目录）
- 新增 `openspec/specs/writing-norms/spec.md`（主 spec，归档时同步）
- 不影响 validate-article skill、不影响任何代码、依赖
- 后续层2规划（飞书写作规划文档）与文章写作流程应遵循该规范
