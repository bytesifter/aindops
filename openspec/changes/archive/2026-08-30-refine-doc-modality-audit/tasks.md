## 1. AGENTS-docs.md 规范层

- [x] 1.1 §1.2 目录树按模态拆分：docs/、getting-started/ 标无条件 [必须]；roadmap.md/*-architecture.md/technical/ 标「有升级迭代则必须」；user-guide/api-reference/developer-guide/assets/articles 标「有对应文档类型则必须」
- [x] 1.2 §2.2 检查清单「目录结构符合规范（docs/、articles/）」→「（docs/ 必建；子目录按文档类型有无）」
- [x] 1.3 更新版本/最后更新日期元信息

## 2. skill 层（design-system-audit）

- [x] 2.1 `skills/audit-design-system/SKILL.md` Step 2 位置关：按抽取落点模态判断（无条件必须 → 缺失即不合规；有条件必须 → 先判条件）
- [x] 2.2 `SKILL.md` Step 5 报告：修改方向保留规范 [必须]/[推荐] 语气；不引入严重度分级、不发明豁免
- [x] 2.3 `references/audit-criteria.md` 抽取方法论：显式识别落点模态（无条件必须/有条件必须[有X则必须]）
- [x] 2.4 `references/audit-criteria.md` 三关判定标准：位置关按模态判断；报告口径补充语气规则

## 3. 部署与验证

- [x] 3.1 重新部署 skill 到 `~/.config/opencode/skills/audit-design-system/`
- [x] 3.2 自测：对 myagent 重跑——预期 user-guide//developer-guide//assets/ 缺失不再报不合规（条件不满足）；getting-started/（[必须]）缺失仍报不合规；api-reference/ 视 myagent 是否有对外 API
