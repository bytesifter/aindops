# Proposal

## Why

两篇技术方案的上游锚与上层设计对不上（F-194）：

1. `docs/technical/shared-engine/README.md:16` 仍写「§7「mode / contract / carrier」（引擎是 carrier 之一）」——`system-model.md` §7 的现行标题是「mode / contract / 承载形态」，且 §3 明文 [禁止] 把引擎脚本 / 声明面 / 规范 / 契约称作「载体」；锚句把引擎塞回「carrier 之一」，与禁令直接冲突。
2. `docs/technical/norm-ownership/README.md:16` 把「四层由 1.2 的 business / defaults 演化」挂在 `system-model.md` §10；该节实际讲的是 1.2 对象线 → 1.3 活动环，不含规范层演化；真正的迁移记录在 `compatibility.md` §7「版本策略」（规范层模型 3.x 迁移）。

细化链的推导依据不可复核，后续方案可能按错位架构落实现。

## What Changes

- `shared-engine/README.md`：上游锚改「§7「mode / contract / 承载形态」（引擎属「机制部分」的承载形态，[禁止] 称其为「载体」）、§5「对象登记」」。
- `norm-ownership/README.md`：上游锚改「§2「坐标系」；四层由 1.2 的 business / defaults 演化见 `compatibility.md` §7「版本策略」（规范层模型 3.x 迁移）」。
- 两文件页脚「最后更新」刷至 2026-12-10（版本保持产品版本 1.3.0）。

## Capabilities

### New Capabilities

（无——`.openspec.yaml` 声明 `skip_specs: true`；纯文档锚点修正，依据根 `AGENTS.md` §六.9「openspec 不设 specs」。）

### Modified Capabilities

（无——同上，文档结论与规则不变。）

## Impact

- `docs/technical/shared-engine/README.md`、`docs/technical/norm-ownership/README.md`。
- 无代码 / skill / norms 改动；无下游迁移。

## 触碰路径

```text
docs/technical/shared-engine/README.md
docs/technical/norm-ownership/README.md
```
