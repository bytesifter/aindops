## Why

audit-design-system 在 myagent 项目执行时门禁中断，根因是规范自身不自洽：架构文档落点两处说法不一（AGENTS-docs.md 单文件 `docs/developer-guide/architecture.md` vs 链规范多文件 `docs/*-architecture.md`），愿景落点无路径定义（只称「roadmap」）。规范是 skill 的活尺子，规范不自洽则审计永远中断，必须先修规范。

## What Changes

- **架构落点统一为多文件**：`docs/*-architecture.md`（AGENTS-docs.md 目录树、变更-文档映射表、编写要点对齐；developer-guide/ 保留承载开发贡献 development.md）
- **愿景落点定义为** `docs/roadmap.md`：AGENTS-project.md §6.3、AGENTS-openspec.md §二、doc-lifecycle-flow 主规范全部对齐（openspec-upstream-audit 已是该措辞，不重复改）
- **AGENTS-docs.md §1.2 目录树**补 `roadmap.md` 与 `*-architecture.md` 条目
- **AGENTS-docs.md §三 变更-文档映射表**：架构行改指向 `docs/*-architecture.md`，新增「愿景/路线图变更 → docs/roadmap.md」行
- **AGENTS-docs.md §2.3 编写要点**：架构文档结构要求多文件化（架构文档族整体覆盖，单篇按视角含相应组成）
- **AGENTS-docs.md §1.1 根目录文件表**：补 AGENTS.md（[必须]，指针式入口）

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `doc-lifecycle-flow`: 愿景落点要求从「roadmap/北极星」（无路径）改为「docs/roadmap.md」，细化链定义与升级流程的愿景措辞同步对齐

## Impact

- 修改 `AGENTS-docs.md`（§1.1/§1.2/§2.3/§三 + 版本元信息）
- 修改 `AGENTS-project.md` §6.3（愿景措辞 + 版本元信息）
- 修改 `AGENTS-openspec.md` §二（愿景措辞 + 版本元信息）
- 修改 `openspec/specs/doc-lifecycle-flow/spec.md`（愿景措辞）
- 不改动 `design-system-audit` spec 与 `audit-design-system` skill（规范驱动，无需改）；myagent 项目文件不动（修完规范即天然合规）
