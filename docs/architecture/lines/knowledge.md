# 知识线

## 1. 定位与读者

- **本文**：知识线的**线契约**——对象、状态、owner、门、证据、缝。系统模型见 [`../system-model.md`](../system-model.md)。
- **读者**：设计 / 文档 / 审计作者。
- **不覆盖**：文档结构规则见 `norms/AGENTS-docs.md`；change 工作台见 `norms/AGENTS-openspec.md`。

## 2. 对象与状态

```text
章程 / 架构 / 设计 / change / 迭代文档 / 文章
愿景 -> 立项 -> 变更 -> 设计 -> 归档
```

## 3. Owner 与门

| 阶段 | owner | 门 | 证据 |
|---|---|---|---|
| 变更 / 归档 | openspec（外部） | upstream / design | change 工件 |
| 审计 | 5 审计（能力） | 内容面 / doc triad | 审计报告 |
| 迭代文档 | qualify / admit | doc triad | 迭代三件套 |

## 4. 缝

- **S1 知识 ↔ 交付**：change / 迭代文档 / 内容面 → 交付门禁；doc triad + content audit。
- **S8 知识内部**：审计 ↔ 生产者；5 审计只读，不自动修。

## 5. 边界

- 不做代码执行 / 部署 / 回收。
- 不做 gate；审计只出 findings（严重度 / 优先级分级 [禁止]）。
- 不做 change 合并；归交付线。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[../system-model.md](../system-model.md)、[../../../skills/and-norm-audit/SKILL.md](../../../skills/and-norm-audit/SKILL.md)
