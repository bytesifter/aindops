# 契约族导航

## 1. 定位与读者

- **本文**：`docs/architecture/contracts/` 的**契约族导航**——列出 2.x 的契约族、每族的权威、消费者与边界。
- **读者**：AndOps 维护者、skill 作者、需要理解跨缝交接的评审者。
- **不覆盖**：契约正文在 `../../../skills/_shared/references/`；本文只做导航，不复述正文。

## 2. 契约族清单

| 契约 | 回答的问题 | 权威 | 消费者 |
|---|---|---|---|
| [report.md](report.md) | 报告 envelope / schema / 生命周期 / 校验 | `../../../skills/_shared/references/report-contract.md` | 全部流程 |
| [evidence.md](evidence.md) | 证据单元 / 字段 / 路径 / 消费 | `../../../skills/_shared/references/evidence-contract.md` | qualify / admit / 审计 |
| [declaration.md](declaration.md) | 声明面 / 归属 / 优先级 / 缺省 | `../../../skills/_shared/references/declaration-contract.md` | 全部 skill / 入口 |
| [ledger.md](ledger.md) | F/D 登记 / 定级 / 派发 / 关闭 | `../../../skills/_shared/references/ledger-contract.md` | admit / tidy / discard / ledger |
| [reclaim.md](reclaim.md) | 回收对象 / 可删性 / 四态账 | `../../../skills/_shared/references/reclaim-contract.md` | admit / tidy / discard |
| [norm-ownership.md](norm-ownership.md) | core / business / 声明值 / 分发 | `../../../skills/_shared/references/norm-ownership-contract.md` | CLI / 全部 skill |

## 3. 共同边界

- 契约只定义**规则**，不定义 skill 编排；编排归 `lines/` 与各 `SKILL.md`。
- 契约只被**指针引用**；skill / docs [禁止] 复述契约正文。
- 契约族之间不互相复制；同一主题只有一个权威（单一权威原则）。
- 契约变更随 change 走；行为正文变更 [必须] 提升版本。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)（系统模型）、[../../README.md](../../README.md)（文档地图）
