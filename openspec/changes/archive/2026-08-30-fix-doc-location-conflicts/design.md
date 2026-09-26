## Context

audit-design-system 门禁在 myagent 项目中断，根因是规范不自洽（架构落点冲突、愿景落点空缺）。规范是审计的活尺子，必须先修规范才能放行。动机与范围见 proposal.md。本设计固化经探索确认的 8 项规范修订决策。

现状约束：
- 细化链规范（doc-lifecycle-flow / openspec-upstream-audit）中：架构已是 `docs/*-architecture.md`，愿景在 openspec-upstream-audit 已是 `docs/roadmap.md`——只需把 AGENTS 规范与 doc-lifecycle-flow 对齐到已定措辞
- 规范参考 GitHub/Standard Readme 惯例：developer-guide/ 目录保留
- AGENTS 规范文件带 版本/最后更新 元信息，改动须同步更新

## Goals / Non-Goals

**Goals:**
- 统一架构落点为多文件 `docs/*-architecture.md`
- 定义愿景落点为 `docs/roadmap.md`
- 对齐 AGENTS-docs/project/openspec 与 doc-lifecycle-flow 主规范
- 修完门禁放行，myagent 项目文件零改动即合规

**Non-Goals:**
- 不改 `design-system-audit` spec 与 `audit-design-system` skill（规范驱动，抽取自动跟随）
- 不改 myagent 项目（项目已是规范修复后的事实标准）
- 不动技术方案落点（`docs/technical/<topic>/` 五处规范一致，已验证）
- 不定 roadmap-archive/ 归档约定（项目特有结构，留后续）

## Decisions

### D1：架构落点统一为 `docs/*-architecture.md`

链规范（doc-lifecycle-flow、openspec-upstream-audit、AGENTS-project §6.3、AGENTS-openspec）已一致采用，AGENTS-docs.md 三处落后（目录树、变更映射表、编写要点）改为多文件表述；developer-guide/ 保留承载开发贡献 development.md（GitHub/Standard Readme 惯例）。

### D2：愿景落点定义为 `docs/roadmap.md`

openspec-upstream-audit 主规范已用该措辞，属「已定义一侧未扩散」。把 AGENTS-project §6.3（细化链 + 升级流程）、AGENTS-openspec §二、doc-lifecycle-flow 主规范（细化链 + 升级流程）全部对齐到 `docs/roadmap.md`。

### D3：AGENTS-docs.md 结构对齐

- §1.2 目录树补 `roadmap.md` 与 `*-architecture.md` 两个 docs/ 根文件条目，developer-guide/ 注释改为「开发贡献/本地开发（development.md）」
- §三 映射表架构行改 `docs/*-architecture.md`，新增「愿景/路线图变更 → docs/roadmap.md」行
- §2.3 架构结构要求多文件化：架构文档族整体覆盖 概览/组件/数据流/部署，单篇按视角含相应组成（避免对 business-architecture.md 等单篇误报缺部署说明）
- §1.1 根目录文件表补 AGENTS.md（[必须]，指针式入口），对齐 AGENTS.md §五

### D4：doc-lifecycle-flow 主规范通过 MODIFIED delta 改

愿景措辞两处（细化链定义、升级逐层向下场景）随本 change 的 MODIFIED delta 归档后进入主规范，与 AGENTS 规范同步。

## Risks / Trade-offs

- [AGENTS 规范与 openspec spec 是两套文件，改动需同步，漏一处又变不对称] → 本 change 把两套改动都列进 tasks，apply 后自测（audit-design-system 对 myagent 重跑验证门禁放行）
- [`*-architecture.md` 作为目录树条目是文件 glob，与传统树只列子目录风格不同] → 接受，树是落点权威，明确列出该文件形态
- [developer-guide/ 与 CONTRIBUTING.md 内容边界靠人把握] → 树注释明确「开发贡献/本地开发」，边界清晰化

## Migration Plan

apply 阶段直接修改 4 个文件（AGENTS-docs.md、AGENTS-project.md、AGENTS-openspec.md、openspec/specs/doc-lifecycle-flow/spec.md），版本元信息同步更新。无代码/服务迁移。归档时 doc-lifecycle-flow MODIFIED delta 合入主规范。

## Open Questions

- roadmap-archive/ 归档约定是否要入规范：留待后续，不影响本 change
