## Context

层1规范 `AGENTS-writing.md`（`add-writing-norms` 实现，未归档）有两处需修正：文件名用动词后缀不合规范体系命名模式、且与层3校验 skill 不配对；`发布节奏` 属排期操作而非写作质量，与「层1只管写作」定位冲突。动机见 `proposal.md - Why`，需求见 `specs/writing-norms/spec.md`。

## Goals / Non-Goals

**Goals:**

- 文件名改为名词 `AGENTS-article.md`，符合 `AGENTS-<名词>` 模式，与 `validate-article` 配对
- 移除写作规划规范中的「发布节奏」
- 同步主 spec 与 AGENTS.md 索引

**Non-Goals:**

- 不改写作规划规范的其他组成（定位 / 文章清单 / 大纲 / 公式 / 优先级 保留）
- 不改 validate-article skill
- 不重写 AGENTS-article.md 内容（仅改文件名与移除发布节奏）

## Decisions

### D1: 重命名 AGENTS-writing → AGENTS-article

**选择**：`AGENTS-writing.md` 改名为 `AGENTS-article.md`，更新 `AGENTS.md` 索引条目与文件内标题。

**理由**：规范体系采用 `AGENTS-<名词>` 命名（comments / docs / java / python）；`writing` 是动词，`article` 是名词，符合模式；且与层3 `validate-article` 以「article」一词配对语义一致；内容主体是「文章」而非泛化写作行为。

**备选**：保留 `AGENTS-writing`（动词后缀、不配对、较模糊）。

### D2: 移除发布节奏

**选择**：从写作规划规范移除「发布节奏」，写作规划仅保留定位 / 文章清单 / 逐篇大纲 / 公式 / 优先级。

**理由**：发布节奏（排期）属操作层，而层1只管写作质量；保留它会混入非写作职责。优先级（按价值/依赖排序）属规划本身的选择，保留。

**备选**：一并移除优先级（用户明确保留优先级，故不采用）。

## Risks / Trade-offs

- **[旧名残留]** `AGENTS-writing.md` 被 `add-writing-norms` change 的 proposal/design/tasks 引用（历史产物）-> 不改历史 change 文档，仅在本次交付物与主 spec 修正；`add-writing-norms` 归档时其文档保留旧名属历史事实。
- **[区分度]** `AGENTS-article` 与 `AGENTS-docs`（含 articles/ 目录格式）易混淆 -> 在 `AGENTS-article.md` 开头加一句分工说明（docs=文档格式，article=文章内容质量）。

## Migration Plan

无迁移。实现步骤：重命名文件 -> 更新 AGENTS.md 索引 -> 移除 AGENTS-article.md 内发布节奏（3 处）-> 同步主 spec -> 验证。
