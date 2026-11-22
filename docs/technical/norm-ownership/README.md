# 规范归属

## 1. 定位与读者

- **本文**：core / business / 声明值的技术方案投影；权威契约见 [`../../skills/_shared/references/norm-ownership-contract.md`](../../../skills/_shared/references/norm-ownership-contract.md)。
- **读者**：规范作者、CLI 维护者、项目接入者。
- **不覆盖**：规范正文见 `norms/`；CLI 命令见 `cli/README.md`。

## 2. 三类

| 类 | 谁拥有 | 分发 | 例 |
|---|---|---|---|
| core 契约 | AndOps | 单源指针 | skill / deploy / test 契约 / priority |
| business 约定 | 业务项目 | 副本可改 | code / writing 文风 / article / test 栈约定 |
| 声明值 | 业务项目 | data | andops.yaml / config context / project.yaml / machines |

## 3. 优先级

```text
core 契约 > business 约定 > default / 声明值
```

core 基址 = AndOps 源仓；business 基址 = 目标项目根；skill 指针标 `[core]` / `[business]`。

## 4. 分发

- `and init`：core 指针 + business 副本 + 声明模板。
- `and update`：core 刷新；business 未改刷新、已改 blocked；`--force-norms` 显式覆盖。
- 业务文件头 `<!-- andops:business-norm -->`。

## 5. 边界

- 业务约定 [禁止] 重定义 core 主题。
- core [禁止] 复制到项目。
- 项目根 `AGENTS.md` 是组合根。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[../../reference/contracts/norm-ownership.md](../../reference/contracts/norm-ownership.md)、[../../../cli/README.md](../../../cli/README.md)
