# 内容面审计：norm 面（范围收敛本轮触碰面）

- 审计对象：`norms/flow/AGENTS-test-flow.md` §1.1 / §1.2 新增判据（v1.2）、`norms/core/AGENTS-glossary.md`「里程碑台账」条目命名史注记（v1.8）
- 审计 skill：`aind-norm-audit`（八维度；范围收敛至本轮改动面，非全量规范体系）
- 时点：2026-12-09 ｜ 档位：delivery

| 维度 | 结论 | 判据与证据 |
|---|---|---|
| ① 归属与加载 | pass | 测试计划 / 证据流程归 flow 层（`./AGENTS.md` §2.1）；判据落 `AGENTS-test-flow.md` §1.1 团队增量，随测试流程命中加载。glossary 属 core 层条目，本仓即 AINDops 本体，无偏离问题 |
| ② 交叉引用 | pass | §1.1 新增句指向 `../../skills/aind-feature-qualify/references/verify-standards.md` §七（路径可解析、§七 存在）；按 norms→skills 白名单属**产物规则指针**（偏差记账落点在彼处），不复述判据正文。§1.2 仍引 `./norms/flow/AGENTS-deploy.md` §五。glossary 指向 `./norms/core/retired-names.yaml`（`roadmap` 条目在案） |
| ③ 边界与重复 | pass | 「通过标准以证据根判据陈述」只写义务，证据体例/必含字段仍归 §1.2 与 `report-contract.md`，无重复正文；`steps` 句只写落点，不复述 summary 字段清单 |
| ④ 内部一致性 | pass | §1.1 义务与 §1.2 证据根定义同向；与 §2.4「静态检查独立于测试层」无冲突（检查器证据走 `static_checks`，不进层证据 `counts`） |
| ⑤ 可执行性 | pass | 新判据为语义义务，执行面 = 准出报告体例与人工/AI 判读（§七）；静态检查可执行性由 `static_checks` 声明 + 门禁四态承担，本轮实测七项 rc=0 |
| ⑥ 元数据 | pass | `AGENTS-test-flow.md`：最后更新 2026-12-09 / 版本 1.2（随修订升）；`AGENTS-glossary.md`：最后更新 2026-12-09 / 版本 1.8（单行修订随升），两文件「最后更新 / 版本 / 相关文件」字段齐备 |
| ⑦ 语言政策 | pass | 新增句均为简体中文；技术术语保留英文（`steps` / `summary.json` / `static_checks` / `exempt`）；无中英夹杂新句；模态统一 `[必须]` / `[禁止]` / `[推荐]` |
| ⑧ 时效性 | pass | 条文指向现行实现：`check_report_schema.py --evidence-root`（本轮实测）、`deploy.sh` e2e `steps`/`timing`（本轮实测 `steps` 七键）、`static_checks` 七项声明（本轮实测）；旧计划注记引用的 `dev-notes/governance/20261126-142045/evidence` 实际存在 |

## 结论

- **findings：0**（八维度全 pass，无 CRITICAL / WARNING / SUGGESTION）
- 查重：本轮 norm 面改动与 `checker-consistency` 批（F-177 报告 schema 表头对齐）对象不同（本人本轮改判据义务与命名注记，未动 schema 表头），无同源重复
- 边界说明：本次审计范围收敛为本轮触碰的两个 norms 文件；全量规范体系审计不在本轮范围
