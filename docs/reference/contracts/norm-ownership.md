# 规范归属契约

## 1. 定位与读者

- **本文**：规范归属契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/norm-ownership-contract.md`](../../../skills/_shared/references/norm-ownership-contract.md)。
- **读者**：项目接入者、规范作者、CLI 维护者。
- **不覆盖**：规范正文（归各 `norms/AGENTS-*.md`）；分发命令细节（归 `cli/README.md`）。

## 2. 三类归属

| 类 | 谁拥有 | 分发 |
|---|---|---|
| core 契约 | AndOps | 单源指针 |
| business 约定 | 业务项目 | 副本（可改，哈希 blocked / refresh） |
| 声明值 | 业务项目 | data（andops.yaml / config context / project.yaml / machines） |

## 3. 优先级与两基址

```text
core 契约 > business 约定 > default / 声明值
```

core 基址 = AndOps 源仓；business 基址 = 目标项目根；skill 指针 [必须] 标 `[core]` / `[business]`。

## 4. 混合文件

`AGENTS-test` / `AGENTS-docs` 物理拆 core 契约 + business 约定；`AGENTS-writing` 语言 core / 文风 business。

## 5. 自举缝

- **定义环产出规范 / skill**：规范与 skill 是定义环固化出来的 durable 对象，不是独立于产品的“规则库”。
- **分发环装配**：CLI 把 core 指针 + business 副本 + 声明面装配到目标项目；`and update` 只刷新未改的 business 规范。
- **产物归属**：core 契约归 AndOps 源仓；business 约定归目标项目；声明值归项目 / 机器。
- **自举纪律**：规范 / skill 变更走“旧基线 + 新规则双跑 → 独立审计 → 版本冻结”，不以新规则自证。

## 6. 边界

- 业务约定 [禁止] 重定义 core 主题。
- core [禁止] 复制到项目（会漂移）。
- 项目根 `AGENTS.md` 是组合根（core 指针 + business 规范 + 声明值）。
- 自举缝不改变 core / business / 声明值的既有归属，只说明它们如何进入分发环。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）
