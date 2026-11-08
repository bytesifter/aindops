# 迭代需求：define-audience-faces-converge-templates

- 分支：feature/define-audience-faces-converge-templates
- 批次：2026.11.08

## 需求清单

- R-1 `norms/AGENTS-writing.md` 新增「§十一 产物受众三面」条款（机器读面 / 交接面 / 人读面的定义、纪律与旧词映射），glossary 补三条目，旧名台账登记三旧词
- R-2 四份报告模板（governance / integration / qualify / test）按三面重排：fence 外受众声明 + 骨架头部声明行 + 要点示范句 + 格子锚点化填写规则，渲染面权威关系不动
- R-3 三件套模板 fence 外受众声明，骨架与 `docs_triad` 判据零扰动
- R-4 审计家族五家报告结构迁入 `skills/_shared/templates/`：五份新模板 + 五家 standards 指针化 + and-worktree-audit SKILL.md 措辞同步
- R-5 模板双根归置：两根 README 身份声明 + `AGENTS-docs.md` 双根规则与「骨架即规则正文」定位 + cli 三份分发模板声明行
- R-6 `check_skill_contracts.py` 新增 I8 模板受众声明守卫；旧词（双面结构 / 两面口径 / 两件套）活跃面清零

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 词表正典化是 R-2~R-6 的引用前提 |
| R-2 | P0 | 报告可读性问题的直接治理对象 |
| R-3 | P0 | 门禁判据面的声明义务 |
| R-4 | P1 | 延续 2026-10-06 报告迁移先例的收尾 |
| R-5 | P1 | 仓库组织收敛 |
| R-6 | P1 | 机械守卫兜底 |

## 判据摘要

- 规范条款：`AGENTS-writing.md` §11.1-§11.3 锚存在，glossary 指针可达，台账解析通过
- 模板重排：声明行与示范句在位，`docs_triad` 判据零扰动，pytest 既有断言全过
- 审计家族：五指针齐，standards 不复述分区清单
- 守卫：I8 对无声明模板报错，全量守卫三命令退出码 0

## 下游承接项

无（本迭代改动全部在本仓 norms / skills / cli / docs 内，无下游项目契约义务）。
