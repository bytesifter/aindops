# 治理线

## 1. 定位与读者

- **本文**：治理线的**线契约**——对象、状态、owner、门、证据、缝。系统模型见 [`../system-model.md`](../system-model.md)。
- **读者**：收口 / 治理作者、台账维护者。
- **不覆盖**：台账 schema 见 `dev-notes/issues.md` / `backlog.md`；定级判据见 `norms/AGENTS-priority.md`；操作标准见 `skills/and-workitem-ledger/references/ledger-standards.md`。

## 2. 对象与状态

```text
问题 F / 需求 D / 优先级
发现 / 提出 -> 查重 -> 定级 -> 派发 / 暂缓 -> 关闭
```

## 3. Owner 与门

| 阶段 | owner | 门 | 证据 |
|---|---|---|---|
| 登记 / 定级 / 关闭 | `and-workitem-ledger`（能力） | 无（不是门禁） | 台账 + 报告 |
| 触发 | `and-feature-admit` / `and-env-tidy` / `and-feature-discard` | — | 收口 / 治理报告 |
| 人工 | 人 | 暂缓复议点 | 台账 |

- 台账 **不参与准出 / 准入门禁**；分数只用于排序与取数。
- `P0 + 暂缓` 非法；`暂缓` 必须写可判定复议触发点。
- 已合并载体回收的**授权形态与可还原性前置**（乙档 = 已合并且内容可还原）见 [contracts/reclaim.md](../contracts/reclaim.md) §3；通道分流演练判据见 `and-feature-discard` 内部标准 §九（[禁止] 在本文件复述判据正文）。

## 4. 交接缝（S2 治理 ↔ 交付）

```text
qualify 报告「实施发现 + 待登记清单」
  -> master 侧触发 and-workitem-ledger
  -> 登记 / 定级 / 派发 / 暂缓 / 关闭
  -> 收口报告留痕（编号 / 评分 / 档位 / 去向）
```

- 下游 [必须] 逐条核对：已登记 / 合并 / 暂缓；[禁止] 静默丢。
- feature 侧只写待登记清单；不改台账。

## 5. 边界

- 不做代码修复、不做 gate、不合并。
- 不定义台账 schema（在文件头）；不定义记法（在 `AGENTS-priority.md` §七）。
- 跨台账分数不可比。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)、[../../../skills/and-workitem-ledger/SKILL.md](../../../skills/and-workitem-ledger/SKILL.md)
