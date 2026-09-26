## Why

细化链（愿景 → 架构 → 技术方案）的**层落点**与**必须性**目前在三处重复：`AGENTS-project.md §6.3`（图内联路径 + 必须性）、`AGENTS-docs.md §1.2/§1.7`（再列一次）、`agents-defaults.yaml layout.docs`（当成可覆盖默认值再列一次），违 `AGENTS.md` §六.7「主题单一权威」与 §六.5「默认值分离」。且 `audit-openspec` 已改为运行时抽取细化链，需要**单一权威源**，现状迫使其合并多源、甚至可能触发冲突门禁。故将 `AGENTS-project.md §6.3` 固化为细化链唯一权威。

## What Changes

- **`AGENTS-project.md §6.3` 定为细化链唯一权威**：层清单、层间顺序、各层落点、必须性（哪类 change 需要哪层）、缺位规则全部在此承载；补显式小标题便于抽取。
- **`AGENTS-docs.md §1.2` 去重**：删除与链重复的落点与「有升级迭代则必须」表述，改为指针「细化链落点与必须性见 `AGENTS-project.md §6.3`」；§1.7 已指向 §6.3，保持不动。
- **`agents-defaults.yaml layout.docs` 按决策 (i) 处理**：保留目录内容（配置只是"内容"），补注「链相关目录（愿景/架构/技术方案）为**强制落点**，权威见 `AGENTS-project.md §6.3`，非可覆盖默认」。
- **BREAKING**：无（规范内容收敛，外部行为不变）。

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

（无——纯规范内容变更，行为契约不变；按 `AGENTS.md` §六.9，本变更 `.openspec.yaml` 设 `skip_specs: true`）

## Impact

- 规范文件：`AGENTS-project.md`、`AGENTS-docs.md`、`agents-defaults.yaml`
- 不修改 `skills/`、不修改 `.githooks/`、不修改任何主 spec
- 顺带效果：`audit-openspec` 的细化链抽取获得单一权威源，无需再合并多源
