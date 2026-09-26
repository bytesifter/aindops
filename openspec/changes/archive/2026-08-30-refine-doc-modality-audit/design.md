## Context

audit-design-system 在 myagent 审计暴露两个根因：规范目录模态粒度错（[必须] 一刀切）+ skill 报告语气失控（软化 [必须]、发明严重度）。修正方向已定：规范写精确（模态化）、skill 严格执行、报告保留规范语气，不引入审视/软化机制。动机与范围见 proposal.md。

现状约束：
- 主规范 `design-system-audit` 已含 6 条要求，本轮 MODIFIED 两条（三关校验、报告口径）
- AGENTS-docs.md §1.2 目录树刚在 fix-doc-location-conflicts 中补过 roadmap.md/*-architecture.md，本轮在其上叠加模态
- skill 为规范驱动（无 lint.py），改动在 SKILL.md 与 references/audit-criteria.md

## Goals / Non-Goals

**Goals:**
- AGENTS-docs §1.2 目录树模态化：docs/、getting-started/ 无条件必须；细化链三件（roadmap/architecture/technical）有升级迭代则必须；其余按对应文档类型有无
- skill 位置关按落点模态判断
- skill 报告修改方向保留规范 [必须]/[推荐] 语气，不发明严重度与豁免
- 对 myagent 重跑：user-guide/ 等缺失不再误报；getting-started/（[必须]）缺失仍报不合规

**Non-Goals:**
- 不引入审视标注/软化机制（严格执行规范）
- roadmap-archive 归档约定不入规范
- 不改 myagent 项目文件
- 不动 门禁/抽取 逻辑（冲突/空缺中断语义不变）

## Decisions

### D1：目录树模态分配

| 落点 | 模态 | 判定条件 |
|------|------|---------|
| `docs/` | [必须] 无条件 | 总是 |
| `getting-started/` | [必须] 无条件 | 总是 |
| `roadmap.md` / `*-architecture.md` / `technical/` | 有升级迭代则必须 | 项目是否做升级迭代（细化链） |
| `user-guide/` / `api-reference/` / `developer-guide/` / `assets/` / `articles/` | 有对应文档类型则必须 | 项目是否有该文档类型（基于代码/文档/配置现状） |

依据：细化链要求升级类迭代产出 愿景/架构/技术方案，故三件随升级迭代；入门文档是每个项目应有，故 getting-started 无条件必须；其余按文档类型有无，消除「无用户文档却要求建 user-guide/」的误报。

### D2：位置关模态判断

抽取模型时识别落点模态（无条件必须 / 有条件必须）；位置关：无条件必须 → 缺失即不合规；有条件必须 → 先基于项目现状判定条件，满足则缺失不合规、不满足则通过。判定条件所需项目事实（是否升级迭代、是否有对外 API、是否有用户文档）来自代码/README/config 现状。

### D3：报告语气收紧

修改方向必须保留规范自身语气：[必须] →「按 §x 必须…」；[推荐] →「按 §x 建议…」；规范未定改法 → 引规范原文不发明。报告不引入严重度/优先级分级、不发明规范外豁免。

### D4：不引入审视标注

「规范自洽却可疑」不设专门出口——规范不精确是人的修法（未来事项），skill 只严格执行。规范冲突/空缺仍由门禁中断，其余一律按抽取模型严格执行、如实报告。

## Risks / Trade-offs

- [有条件必须的「条件」判定依赖 AI 对项目现状的判断，可能误判] → 条件判定基于明确项目事实（是否有对外 API/用户文档/升级迭代），报告附规范依据；条件不确定时如实报告现状供人复核
- [getting-started/ 无条件必须可能对极小项目过严] → 用户明确要求必须；若未来发现过严属规范问题，走规范修订
- [模态分散在树注释里，AI 抽取可能漏读] → references 抽取方法论显式列出模态识别规则；自测验证对 myagent 抽取结果

## Migration Plan

apply 修改 AGENTS-docs.md（§1.2 树模态化 + §2.2 检查清单 + 版本元信息）、skills/audit-design-system/SKILL.md 与 references/audit-criteria.md，重新部署到用户级目录；归档时 design-system-audit MODIFIED delta 合入主规范。对 myagent 重跑自测。

## Open Questions

- 无（讨论已收敛）
