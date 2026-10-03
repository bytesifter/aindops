# Design

## Context

现状（见 `proposal.md - Why`）：`dev-notes/` 五子域中 requirements / proposals 是孤儿，只有 defaults.yaml 一行注释。探索阶段已确认三项决策（D1/D2/D3），本文档记录「如何落到规范正文」。约束来自规范体系：模态 `[必须]/[推荐]`（§六.3）、主题单一权威（§六.7）、规范与 spec 边界走 `skip_specs`（§六.9）、默认值分离（§六.5）、文件尾部元数据（§六.2）。

## Goals / Non-Goals

**Goals:**
- `AGENTS-docs.md` §1.8 迭代层补全 requirements / proposals 的落点、目录分组、文件命名
- 明确「dev-notes/docs 完整文档权威 vs openspec 加工/引用层」边界
- `agents-defaults.yaml` `layout.dev_notes` 注释同步
- 只改规范正文，不触碰任何 spec / skill / 代码

**Non-Goals:**
- 不定义报告/计划/方案的内容模板细节（探索阶段用户明确「暂时不考虑模板」）
- 不动 test-plans / test-reports / governance 既有规则（本 change 只补 requirements / proposals + 边界声明）
- 不定「迭代需求 vs openspec proposal 语义去重」的具体机制（粒度边界已由 add-doc-layers-and-test-report 确定，本 change 沿用）

## Decisions

### D1：全部子域按 feature 分目录（方案 B）

**选择**：requirements 与 proposals 均按 `<feature>/` 分目录，与 test-plans / test-reports 同构；`<feature>` = 一次迭代/change 的功能点，kebab-case。

```
dev-notes/
  requirements/<feature>/README.md + 按需拆篇
  proposals/<feature>/README.md + 按需拆篇
  test-plans/<feature>/README.md
  test-reports/<feature>/unit-report.md | integration-report.md | e2e-report.md
```

**理由**：形成「需求(WHAT) → 方案(HOW) → 计划(验证) → 报告(证据)」一条 feature 证据链，与 AI-native 三阶段框架的「方案互锁」对齐；一个 feature 一个目录，可扫读、可审计。探索阶段曾考虑方案 A（requirements 按 topic）——否决：topic 引入了未定义的中间概念，谁决定需求归属哪个 topic 无依据，且破坏同层同构。

### D2：dev-notes/docs 是完整文档（权威），openspec 是加工/引用层

**选择**：在 `AGENTS-docs.md` §1.8 迭代层声明边界：`dev-notes/` 与 `docs/` 承载完整文档（权威），openspec 落地层（`openspec/changes/<x>/` 的 proposal / design）是加工工具层，引用迭代层/规划层文档而非替代。

**理由**：与 `AGENTS-project.md` §6.3「技术方案不得以 change 的 design.md 临时充当」一致；也符合用户理念「openspec 加工团队规范/项目，不是成果物」。明确边界避免两套文档漂移（add-doc-layers-and-test-report 标注的 Risk 缓解在此收口）。

### D3：文件命名对齐 test-plans 的 README + 按需拆篇

**选择**：requirements / proposals 每目录 `README.md`（总览：需求清单 + 优先级 + 判据摘要 / 方案决策摘要）+ 按需拆篇（复杂需求/方案单一主题一篇，kebab-case）。

**理由**：与 test-plans §3.1 既有模式完全一致，同层同构；固定名会束缚（一个 feature 的需求/方案复杂度和切法因 feature 而异）。拆篇文件名不预定义，由作者按主题命名。

## Risks / Trade-offs

- [存量项目已有自定义 requirements/proposals 结构] → 规范只定新落点，不做强制迁移（渐进式：新遵循、存量显式迁移），对齐 add-doc-layers-and-test-report 的渐进迁移策略。
- [requirements 按 feature 与 openspec proposal 语义重叠未彻底消除] → D2 边界声明已收口方向（dev-notes 权威、openspec 引用）；具体去重机制不在本 change 范围。
- [README 单文件承载总览信息过多] → 允许按需拆篇（D3），README 只留总览 + 决策摘要，详情进拆篇。

## Migration Plan

纯规范正文修改，无代码部署。实施即改写 `norms/AGENTS-docs.md` §1.8 与 `norms/agents-defaults.yaml` `layout.dev_notes` + 更新元数据；不涉及回滚逻辑（git 可 revert）。

## Open Questions

无——探索阶段已确认全部决策（方案 B、权威/引用边界、README + 拆篇命名、渐进迁移）。
