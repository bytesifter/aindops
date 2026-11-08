# 迭代技术方案：add-deploy-wait-semantics

> 方案总览（决策摘要）。完整决策与取舍、风险与回滚见 openspec change `add-deploy-wait-semantics` 的 design.md（D1-D6），本文件不复制其正文。
> 本文件是**迭代层技术方案文档（权威）**（`norms/AGENTS-docs.md` §1.8）；openspec change `add-deploy-wait-semantics` 引用本文档。
> 最后更新：2026-11-05

## 一、决策摘要

- **落点裁决（D1）**：义务正文收进 `norms/AGENTS-deploy.md` §3.3（跨项目唯一权威），不放项目 spec——放项目 spec 的后果是每个入口仓复述同一义务正文，与 §六.7 主题单一权威正面冲突；项目层只留引用 + 项目特有面（等待点清单、探针绑定）。
- **只立结果义务、成对立法（D2）**：早失败义务（可判定失败 [必须] 提前非零退出、[禁止] 超时唯一出口）与判定权威禁令（事件 / 日志线索 [禁止] 单独构成判定）成对出现——只立前者留「事件到 = 就绪」误读空间，只立后者空喊边界；机制词（watch / 轮询）一个不进正文。
- **不立墙钟指标（D3）**：墙钟是环境相关结果（换机即变），按 deploy.md §1.1「结果在界外」不进规范；提速验收数字归各实现 change。
- **判据枚举归实现（D4）**：状态码枚举随载体演化必腐（§六.6 事实纪律），`agents-defaults.yaml` 无可分离数值默认值（§六.5 无事可做）。
- **诊断质量折叠进主句（D5）**：「指明失败对象与首要原因」作为早失败义务子句，不新立独立条目（test.md §3.2 已有 reason 义务，少一处主题重复）。
- **节号追加 + 术语登记（D6）**：§3.3 追加于 §3.2 之后，既有锚零顺移；新术语按指针式登记进 glossary §二。

## 二、引用关系

- 需求文档：`dev-notes/requirements/add-deploy-wait-semantics/README.md`（R-1/R-2）；测试计划：`dev-notes/test-plans/add-deploy-wait-semantics/README.md`。
- openspec change `add-deploy-wait-semantics` 的 design.md 是决策明细权威，本文件是其迭代层摘要面。
