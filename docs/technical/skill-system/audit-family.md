# 审计族：判据来源与互补分工

## 1. 定位与读者

- **本文**：五个只读审计 skill（`and-norm-audit` / `and-implementation-audit` / `and-design-audit` / `and-upstream-audit` / `and-article-validate`）的**判据来源、对象正交设计与替代守护边界**。各 skill 的执行步骤与判定方法论以其 `references/` 与 `SKILL.md` 为权威，本文不复述。
- **上游**：审计校验域在系统分层中的位置见 [`../../architecture/application.md`](../../architecture/application.md) §2（独立于技能执行域、旁路只读）；编排关系见 §5。

## 2. 判据来源（每件审计什么、拿什么当尺子）

| skill | 审计对象 | 判据来源 | 确定性成分 |
|-------|---------|---------|-----------|
| `and-norm-audit` | 规范体系自身（`AGENTS-*.md`） | 八维度（归属加载 / 交叉引用 / 边界重复 / 内部一致 / 可执行性 / 元数据 / 语言政策 / 时效性） | `skills/_shared/tests/check_norms.py` 与 `check_skill_contracts.py` 承载机器可判定项 |
| `and-implementation-audit` | 代码 vs 设计声明 | 四类声明源（`openspec/config.yaml`、规范、架构文档、技术方案）双向对照代码证据 | 无（纯 AI 语义判定） |
| `and-design-audit` | 设计文档体系 | 规范文本运行时抽取文档模型（类型 / 落点 / 结构 / 内容）→ 位置 / 结构 / 内容三关 | 无（门禁冲突 / 空缺即中断） |
| `and-upstream-audit` | 新生成的 openspec change | 细化链（`../../norms/AGENTS-project.md` §6.3）运行时抽取 → L1 引用 / L2 结构 / L3 一致性 | L1 引用完整性走确定性脚本 |
| `and-article-validate` | 技术文章（markdown） | 项目本地规范（经项目根 `AGENTS.md` 抽取规则集）+ 可选外部平台标准，多源独立评审、不混合分数 | 无 |

## 3. 互补设计（为什么是五件而不是一件）

五件的对象**正交**：规范自身 / 实现↔设计 / 文档体系 / change↔上游 / 产出文章，拼合覆盖「规范—设计—实现—变更—产出」全链；对象无重叠，因此反触发矩阵互指（见各 `SKILL.md` description）。备选「一个大审计 skill 全查」被否：单 skill 判据源互相污染（文章规范与代码规范抽取逻辑完全不同），且 `description` 无法承载清晰路由。

## 4. 替代守护边界（只读不变量怎么守）

「只读不自动修」守护的是 LLM 自身裁量行为，无动作路径可卡——按规范采用**替代守护**（`../../norms/AGENTS-skill.md` §四）：显式 `[禁止]` + 判定标准进 `references/` + 报告留痕供人工覆核。

**已知限度（记录而非解决）**：无人阅读报告时，这道守护的实际强度降为 AI 自律。此为审计报告自认的待观察区，后续若需要更强保证，方向是给「写操作」加确定性拦截，而非加更多文字约束。

**最后更新**：2026-10-24
**版本**：1.0
**相关文件**：../../architecture/application.md（审计域分层）、../../norms/AGENTS-skill.md §四（替代守护与三分法）
