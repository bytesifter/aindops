## Why

`openspec/specs` 里有 4 个「规范内容类」spec，把**规范文档内容**硬做成了**行为 spec**：

- `norm-layer-model`(10)、`writing-norms`(13)、`doc-lifecycle-flow`(2)、`file-placement-enforcement`(5)

它们与 `AGENTS-*.md` 重复，且随规范演进而漂移（例：`norm-layer-model` 的「共享与语言方言分离」始终没落到 `AGENTS.md` §六）。按**方向乙**：规范文件是文档，规范改动走 `skip_specs`，权威在 `AGENTS.md`；这些 spec 冗余无益，应正规退役。

同时补一条边界规则防复发：**规范内容不做行为 spec，只有 skill 行为做 spec**。

## What Changes

- **移除 4 个能力**（`REMOVED` 全部需求）：`norm-layer-model`、`writing-norms`、`doc-lifecycle-flow`、`file-placement-enforcement`。
- `AGENTS.md` §六 增第 9 条边界规则：「规范内容不做行为 spec（走 `skip_specs`）；`openspec/specs` 只保留 skill 行为契约」。
- 保留 5 个 skill 契约 spec（`validate-article`、`audit-*` 等）。

## Capabilities

### New Capabilities
（无）

### Removed Capabilities
- `norm-layer-model`：治理元规则，迁移至 `AGENTS.md` §二/§六
- `writing-norms`：文章写作规范，迁移至 `AGENTS-article.md`
- `doc-lifecycle-flow`：文档细化链，迁移至 `AGENTS-project.md` §6.3 / `AGENTS-docs.md` §1.7
- `file-placement-enforcement`：目录源与门禁，迁移至 `AGENTS-openspec.md` §三 与 `AGENTS.md` §二

### Modified Capabilities
（无——不动任何 skill spec）

## Impact

- 删除主 spec 目录：`openspec/specs/{norm-layer-model,writing-norms,doc-lifecycle-flow,file-placement-enforcement}/`
- 修改规范文件：`AGENTS.md`（§六 增第 9 条）
- 不影响：skill（无人读这些 spec）、`AGENTS-*.md` 正文、`audit-openspec/lint.py`（仅注释提及）
- 归档 change 的历史 delta 原样保留
- 不修改任何代码
