# Design

## Context

本 change 修复 `and-norm-audit` 在 `organize-norms-directory` 重构后的规范定位失效。动机见 proposal.md - Why。现状：skill Step 0 写"确认存在 `AGENTS.md` 与 `AGENTS-*.md`"（同目录假设）；重构后 AGENTS.md 在根、AGENTS-*.md 在 norms/。其他 4 个 skill 已核实无此问题（只读 AGENTS.md 路由表定位适用规范）。

## Goals / Non-Goals

**Goals:**
- and-norm-audit 规范定位改为经根 AGENTS.md 路由表解析，消除同目录假设
- 审计维度的判定语义不变，只改定位方式

**Non-Goals:**
- 不改其他 skill（无此问题）
- 不改规范正文、cli、docs
- 不改变审计维度定义

## Decisions

### D1 定位方式：经路由表解析路径

**决策**：Step 0 从"确认存在 AGENTS.md 与 AGENTS-*.md"改为"读根 AGENTS.md 路由表（§二 层归属表），按条目路径定位各 AGENTS-*.md 与 agents-defaults.yaml"。

**理由**：符合 skill 自身"规范驱动、不写死路径"原则；对 norms/ 子目录或未来任意布局自适应；与其余 4 个 skill 的定位模式一致。

**备选**：在审计输入中指定 norms/ 目录——需调用方传参，且 AGENTS.md（根）与规范（norms/）跨目录，难单一目录覆盖，否决。

### D2 引用目标检查同步

**决策**：`references/audit-dimensions.md` 的确定性检查（§六.4 引用目标存在）从"`./AGENTS-x.md` 是否存在"改为"按路由表解析规范文件所在目录后，判断引用路径目标存在"。

**理由**：规范文件内引用 `./norms/AGENTS-y.md`（重构后），检查必须按实际目录解析，否则误报断链。

## Risks / Trade-offs

- [路由表条目与文件实际位置漂移] → 审计的确定性检查会检出（引用目标不存在），符合审计目的
- [历史规范引用未更新导致的误报] → 属审计应发现的真实问题，非本 change 引入

## Migration Plan

1. apply：改 SKILL.md Step 0 + references/audit-dimensions.md 引用检查
2. 验证：在 AndOps 仓库跑 and-norm-audit，确认能经路由表定位 norms/ 下文件、审计通过
3. 归档同步主 spec norm-audit
4. 回滚：git 恢复 SKILL.md 与 references

## Open Questions

无——定位方式与引用检查同步已确认。
