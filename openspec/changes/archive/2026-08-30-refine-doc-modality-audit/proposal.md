## Why

audit-design-system 在 myagent 审计时暴露两个根因问题：① 规范 AGENTS-docs §1.2 把「有对应文档类型才需要的目录」（user-guide/、api-reference/ 等）一刀切标 [必须]，导致缺目录被误报；② 审计报告把 [必须] 软化成「建议」、发明「低危」分级，越出规范授权。答案不是给 skill 留怀疑规范的出口，而是把规范写精确（目录模态化）、skill 严格执行、报告保留规范语气。规范不精确 + 不严格执行正是迭代反复出问题的根源。

## What Changes

- **规范层（AGENTS-docs.md）**：§1.2 目录树按模态拆分——`docs/`、`getting-started/` 无条件 [必须]；`roadmap.md`、`*-architecture.md`、`technical/` [有升级迭代则必须]；`user-guide/`、`api-reference/`、`developer-guide/`、`assets/`、`articles/` [有对应文档类型则必须]；§2.2 检查清单同步统一
- **skill 层（design-system-audit）**：位置关按抽取模型落点的模态判断（无条件必须 → 缺失即不合规；有条件必须 → 先判定条件再判断）；报告修改方向保留规范 [必须]/[推荐] 语气、不发明严重度分级与规范外豁免
- **明确排除**：roadmap-archive 归档约定不入规范（项目特有结构，留项目自行处理）

## Capabilities

### New Capabilities

（无）

### Modified Capabilities

- `design-system-audit`: 「三关校验」增加位置关按落点模态判断（无条件/有条件必须）；「报告口径与只读不自动修」收紧修改方向——保留规范 [必须]/[推荐] 语气、禁止发明严重度分级与豁免

## Impact

- 修改 `AGENTS-docs.md`（§1.2 目录树模态化 + §2.2 检查清单 + 版本元信息）
- 修改 `skills/audit-design-system/SKILL.md` 与 `references/audit-criteria.md`（位置关模态判断、报告语气），归档时更新 `openspec/specs/design-system-audit/spec.md`
- 重新部署 skill 到用户级目录；对 myagent 重跑验证（user-guide/ 等缺失不再误报；getting-started/ [必须] 缺失仍报不合规）
- 不改动 myagent 项目文件；不引入审视/软化机制（严格执行规范）
