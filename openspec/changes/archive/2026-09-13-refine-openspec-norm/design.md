## Context

动机见 `proposal.md`。判据来自 `AGENTS.md` §六.5（默认值分离）、§六.6（环境示例标平台）、§六.7（主题单一权威）。`AGENTS-openspec` 是触发层规范，核心角色是**把本团队规范绑到 openspec 通用 skill 的阶段上**（§二「Skill 协作规范」钩子表）——已核实 `.opencode/skills/openspec-*` 是 openspec 工具自带的通用 skill，不含本团队检查，故 §二不构成重复，保留。

## Goals / Non-Goals

**Goals:**

- 消除 `AGENTS-openspec` 的复述与易腐枚举（§一、§四）。
- 补齐平台注，保持「每示例就地标注」的一致口径。

**Non-Goals:**

- 不引入「平台默认」概念，不改 `agents-defaults.yaml`。
- 不提取 `AGENTS-openspec` §三 的 config.yaml 模板（属更大范围，另议）。
- 不改 §二（合理 overlay）、不改其他规范。

## Decisions

### D1 §一 指针化

- 决策：`AGENTS-openspec` §一 删除对 §6.1 规则的重述，改为纯指针。
- 理由：§六.7 禁止「复述规则正文」。保留节标题与指针，维持 openspec 语境的可发现性。
- 备选：整节删除——丢一个 openspec 语境锚点，否。

### D2 §四 去固化（学 `AGENTS-feishu` §三）

- 决策：删 skill 名表与固定 CLI 命令枚举；改为「以 openspec 自带 skills / `openspec --help` 为准，本仓库不固化」。
- 理由：skill 名与子命令是随版本变化的**易腐事实**；本仓库已发生过 skill 表列出不存在项的事故。`AGENTS-feishu` §三 是同仓库既有先例，口径统一。
- 备选：① 保留表并靠脚本校验（维护成本、仍易腐）；② 仅保留命令、删 skill 表（不彻底）。均否。

### D3 平台注按「就地标注」，不引入「平台默认」

- 决策：为两处缺失的 shell 示例各补一句平台注，样板同既有 7 处。
- 理由：agents-defaults 的准入要求「存在项目侧声明可兜底」；「平台默认」无对应项目声明，不是「默认值」而是写作约定。暂不把它升为概念/配置，避免语义串味与过度设计。
- 备选：① 立「本体系 shell 默认 Unix」约定（省重复，但新增约定）；② 入 agents-defaults（受众串味）。均暂缓。

## Risks / Trade-offs

- [删 §四 skill 表后失去速查] → 指针到 openspec 自带 skills / `--help`，与 feishu 一致；且表本就易腐。
- [平台注仍逐处重复（将达到 9 处）] → 接受当前重复；若日后确有痛点，再议「默认平台」约定。
- [与 Change A 并行] → 文件无重叠（A 动 skill+spec，B 动 norms），互不影响。
