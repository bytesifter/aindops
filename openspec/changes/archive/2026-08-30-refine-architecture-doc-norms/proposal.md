## Why

架构文档落点当前为平铺 glob `docs/*-architecture.md`，与 `technical/` 目录形态不对称，且无类型约束——myagent 的 `interface-architecture.md`（对外接口契约）混入架构文档族即暴露此问题。需要：① 架构落点目录化（`docs/architecture/`）；② 架构类型枚举化（必备 5 类 + 可选 2 类，枚举外不属架构）；③ 规范未定义的文档类型必选人工确认（理论不应存在）。

## What Changes

- **架构落点目录化**：`docs/*-architecture.md` → `docs/architecture/`（AGENTS-docs.md、AGENTS-project.md §6.3、AGENTS-openspec.md、doc-lifecycle-flow spec、openspec-upstream-audit spec 共 7 处）
- **架构类型枚举**：AGENTS-docs.md 定义枚举——必备：业务/应用/部署/数据/技术；可选：安全/集成与开放；**枚举外类型不属架构**（如 `interface-architecture.md`）
- **未定义文档类型必选人工确认**：AGENTS-docs.md 新增通用规则——文档类型 SHALL 有规范落点/枚举归属；未定义类型审计标注需人工确认（归档/迁移/新增类型），理论不应存在
- **不标注接口文档归属**：规范只声明枚举外不属架构，interface 等未定义类型走人工确认，不指定具体去处

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `doc-lifecycle-flow`: 细化链中架构文档落点 `docs/*-architecture.md` → `docs/architecture/`
- `openspec-upstream-audit`: proposal 上游引用中架构文档 `docs/*-architecture.md` → `docs/architecture/`

## Impact

- 修改 `AGENTS-docs.md`（§1.2 目录树架构条目改目录 + 枚举说明；新增未定义文档类型规则；§2.3 架构文档族按枚举；§三 映射表架构行；版本元信息）
- 修改 `AGENTS-project.md` §6.3（架构落点）与 `AGENTS-openspec.md` §二（架构落点）
- 修改两套主 spec（doc-lifecycle-flow、openspec-upstream-audit）架构落点措辞
- 微调 `skills/audit-design-system/references/audit-criteria.md`（按枚举判类型归属、未定义类型标注人工确认）
- myagent 项目迁移（4 篇架构移入 docs/architecture/、interface 人工确认）属项目活，不在本 change
