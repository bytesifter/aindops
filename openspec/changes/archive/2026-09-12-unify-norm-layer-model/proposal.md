## Why

将 `AGENTS-article.md` 升为横切层后，暴露出规范体系的系统性缺陷：层归属信息在 `AGENTS.md`、`AGENTS-project.md`、`AGENTS-notebook.md` 多处复制，改一处其余漂移（`AGENTS-project.md` 的两张加载表就漏掉了 article）；「横切层 = 所有项目必须加载」与 article 仅按 `articles/` 产物适用相矛盾；元数据、模态标记、引用格式全无统一约定；`AGENTS-article.md` 自身也存在 §一 表述越界/自相矛盾、§3.4 出处闸门与 §3.7 事实核查冲突、出处闸门无常识豁免、量化词表易误报、发布红线与校验 skill 不一致等问题。

需要为规范体系本身立一部「元规则」并收敛单一权威源，同时修正文章规范，使后续批次（B2 清理、B3 边界、B4 纠错）有稳定基线。

## What Changes

- 新增 `norm-layer-model` 能力：定义四层模型、层归属单一权威源、项目类型加载规则、元数据标准、模态标记、引用格式。
- **BREAKING**：工具层更名为触发层，成员为 `AGENTS-article.md`（存在 `articles/` 时）、`AGENTS-feishu.md`（遇飞书链接时）、`AGENTS-openspec.md`（执行 openspec 操作时）。
- **BREAKING**：`AGENTS-article.md` 归属从横切层改为触发层。
- 修改 `writing-norms`：补全类型骨架全版；新增事实纪律（出处闸门，含常识豁免）、紧口径量化断言、内容质量四维、发布红线（与校验 skill 对齐）、事实核查纪律；`AGENTS-article.md` §一 去除越界表述。
- 更新 `AGENTS.md` / `AGENTS-project.md` / `AGENTS-notebook.md` / `AGENTS-comments.md` / `AGENTS-docs.md` / `AGENTS-feishu.md` 的层清单、加载表收敛为指针、补齐元数据。

## Capabilities

### New Capabilities
- `norm-layer-model`: 规范体系的层归属与加载模型、元数据、模态标记、引用格式元规则。

### Modified Capabilities
- `writing-norms`: 补全与修正文章内容规范（类型骨架全版、事实纪律、内容质量、发布红线、事实核查纪律）。

## Impact

- 修改规范文件：`AGENTS.md`、`AGENTS-project.md`、`AGENTS-notebook.md`、`AGENTS-article.md`、`AGENTS-comments.md`、`AGENTS-docs.md`、`AGENTS-feishu.md`
- 修改主 spec：新增 `norm-layer-model`，修改 `writing-norms`
- 明确不含（留给后续批次）：`language` 死引用与循环引用（B2）、父子规范边界与 `articles/` 三方结构（B3）、语言栈规范内容硬错（B4）、全量空格与模态替换（B5）
- 不修改任何代码
- 沿用已归档 change（未同步）后的干净基线：主 spec 无 `article-norm`，`writing-norms` 层关系需求本次不涉及 skill 依赖问题
