## 1. 同步审计 skill 口径

- [x] 1.1 更新 `skills/audit-norms/references/audit-dimensions.md` ② 条：判环收敛为「同一主题的双向规则依赖」，并把单向 / 可达 / 无环显式标注为审计通用项（给出判定问句与依据说明）；验证：② 条含「同一主题双向规则依赖」且 ② 的无依据子项标注为通用项
- [x] 1.2 更新 `skills/audit-norms/SKILL.md` 八维度表中 ② 的描述与依据，使其与 `audit-dimensions.md` 一致；验证：两处 ② 口径一致，无「一律禁止成环」表述
- [x] 1.3 如 `skills/audit-norms/sync.sh` 依赖已部署副本，执行并核对；验证：部署目录 `~/.config/opencode/skills/audit-norms/` 与源一致（无旧口径残留）

## 2. 验收

- [x] 2.1 用更新后的 skill 对规范体系重跑审计；验证：`AGENTS-language`↔`AGENTS-project`、`AGENTS-ts`↔`AGENTS-ts-vue` 不再被判为不合规（可判为无害并说明）
- [ ] 2.2 归档本 change 后确认主 spec 已合并；验证：`openspec show norm-audit --type spec` 的 ② 含「规则依赖」「通用项」新措辞，且「既有元规则」清单与 §六 一致
