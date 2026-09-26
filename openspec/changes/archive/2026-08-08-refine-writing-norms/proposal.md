## Why

层1规范（`add-writing-norms` 已实现，尚未归档）有两处需修正：

1. **命名不合规范**：`AGENTS-writing.md` 用动词后缀，不符合规范体系 `AGENTS-<名词>` 的命名模式（comments / docs / java / python 等均为名词），且与层3校验 skill `validate-article` 不配对。应改名 `AGENTS-article.md`。
2. **发布节奏超出职责**：`发布节奏`（发布排期）属操作/排期层的事，而层1规范只管写作质量；保留它与「层1只管写作」的定位冲突，应移除。

## What Changes

- 重命名 `AGENTS-writing.md` → `AGENTS-article.md`，并更新 `AGENTS.md` 索引中的对应条目与描述
- 移除 `AGENTS-article.md` 中的「发布节奏」：写作规划规范表格行、层2规划描述、LLM 检查清单
- 同步更新主 spec `writing-norms`：写作规划规范结构需求不再要求发布节奏

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `writing-norms`: 修改「写作规划规范结构」需求——写作规划 SHALL 不再要求「发布节奏」，仅要求定位、文章清单、逐篇大纲、公式、优先级；并调整对规范文件的指称（AGENTS-article）

## Impact

- 重命名 `AGENTS-writing.md` → `AGENTS-article.md`
- 修改 `AGENTS.md` 索引（程序项目层条目）
- 修改主 spec `openspec/specs/writing-norms/spec.md`
- 不影响 validate-article skill、不影响任何代码
