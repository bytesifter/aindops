# Skill 系统技术方案

## 1. 定位与读者

- **本文**：AndOps 核心程序「skill 系统」（13 个 `and-*` skill + `skills/_shared/` 共享机制）的**技术方案层**——记录族级设计决策与理由，回答「为什么这样设计、边界怎么划」。
- **读者**：需要修改 skill 行为、编排或共享机制的维护者；评估 skill 体系演进方向的决策者。
- **为什么有这份文档**：SKILL.md 与 `references/` 是 skill 的**实现**（agent 运行时加载执行的指令），不是设计文档。在本文之前，族级设计知识（交接契约、报告即契约、判据互补、模块所有权）只散落在各实现内部，无设计/规划承载——本文补齐细化链的「技术方案」层（`../../norms/AGENTS-project.md` §6.3）。
- **权威边界**：本文只承载**设计决策与理由**；[禁止] 复述任何 skill `references/` 行为标准正文（单一权威，`../../AGENTS.md` §六.7）——行为怎么执行一律以指针指向实现侧权威。

## 2. 范围与上游

- **范围**：13 个 skill（三族）+ `skills/_shared/` 运行时机制与契约。
- **上游**（本文引用而非替代）：
  - 系统分层与组件构成：[`../../architecture/application.md`](../../architecture/application.md) §2 / §4 / §5
  - 业务域与能力地图：[`../../architecture/business.md`](../../architecture/business.md) §2 / §3
  - 立项材料与待建方向：[`../../charter.md`](../../charter.md)、需求台账 [`../../../dev-notes/backlog.md`](../../../dev-notes/backlog.md)
  - 运行者视角（怎么用）：[`../../user-guide/ops-skills-manual.md`](../../user-guide/ops-skills-manual.md)

## 3. 拆篇导航

| 拆篇 | 一句职责 | 上游章节 |
|------|---------|---------|
| [governance-loop.md](governance-loop.md) | 治理四件套的交接契约、报告即契约与硬顺序的设计理由 | application.md §5 |
| [audit-family.md](audit-family.md) | 审计五件的判据来源、互补分工与替代守护边界 | application.md §2 / §5 |
| [shared-engine.md](shared-engine.md) | `_shared` 模块所有权、调用方矩阵与契约落点 | application.md §4 |
| [entry-matrix.md](entry-matrix.md) | 13 skill 的执行入口 × 操作对象全量矩阵 | application.md §5 |

## 4. 决策摘要

1. **报告即契约**：治理环各环节以落盘报告为交接物（而非口头状态），证据先于决策——失败也是证据。
2. **硬顺序承载不变量**：discard 在 tidy 之后等顺序约束守护的是「破坏性动作的证据前置」，属规范三分法中的「流程」类，非流程偏好。
3. **审计对象正交**：五审计件分别对准规范自身 / 实现↔设计 / 文档体系 / change↔上游 / 文章，拼合覆盖「规范—设计—实现—变更—产出」五面，互不重叠。
4. **机械判定下沉 `_shared`**：取数与判定交脚本（LLM 只做编排与语义判断），多 skill 共享同一口径（如 merge_check 被 qualify 与 admit 两侧消费）。
5. **入口与对象正交**：执行入口（在哪跑）× 操作对象（作用于谁）两个独立坐标共同构成安全边界的可判定面。

**最后更新**：2026-10-31
**版本**：1.1
**相关文件**：../../architecture/application.md（系统分层与编排）、../../user-guide/ops-skills-manual.md（运行者手册）、../../norms/AGENTS-skill.md（skill 产物规范）
