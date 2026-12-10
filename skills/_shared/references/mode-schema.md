<!-- andops:snapshot from norms/core/mode-schema.md @ f6d598b0b5dc -->
﻿# mode 声明 schema（mode 类型契约）
> 类型：**契约**

本文件是 AINDops 2.x **skill mode 声明**的唯一权威：定义 mode 字段、flow / capability 判据、SKILL.md 声明格式与 checker 规则。一个 skill = 一组 mode 的包。系统模型见 `./docs/architecture/system-model.md`。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、字段

| 字段 | 必填 | 语义 |
|---|---|---|
| `id` | 是 | mode 标识，同 skill 内唯一；`profile` / `action` 是选择器 |
| `type` | 是 | `flow` / `capability` |
| `line` | 是 | 所属线：`交付` / `环境` / `知识` / `治理` / `分发`（可带子域，如 `环境.机器`） |
| `path` | 是 | 权限路径：`observe` / `assess` / `prepare` / `execute` / `gate` / `destroy` 的组合 |
| `terminal` | flow 必填 | 终态；capability 写 `—` |
| `gate` | flow 必填 | 门；capability 写 `—` |
| `contracts` | 是 | 消费的契约族（`report` / `evidence` / `declaration` / `ledger` / `reclaim` / `safety` / `verification` / `norm-ownership` / `readiness`）；无则 `—` |

## 二、判据

```text
flow      = 同线跨格子的路径 + 终态 + 门 + 停止纪律；可编排能力与入口
capability = 单格，无 gate 动作；只读或受控写自身产物；可被任意流程调用
```

- `type=flow`：`terminal` 与 `gate` 不得为 `—`。
- `type=capability`：`terminal` 与 `gate` 必须为 `—`；`path` 不得含 `gate`。
- capability 可带**内部方法**（`references/` 中的步骤 / 检查表）；方法不是流程状态机，不因“有步骤”把 capability 改判 flow。
- 一个 skill [必须] 至少一个 mode；可多个。
- `profile` / `action` 是 mode 选择器，不是同一流程的档位；档位（如 `delivery` / `unit-only`）是 mode 内部参数，不改变 mode 类型。

## 三、SKILL.md 声明格式

在「执行入口」段末尾插入：

```markdown
**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `qualify` | 流程 | 交付 | execute→gate | 可合并分支 | 入口/三件套/证据 | evidence, verification |
```

- 表头列名固定；一行一个 mode。
- 流程行必须有终态与门；能力行用 `—`。
- [禁止] 用 skill 级「流程类 / 能力类」替代 mode 表。

## 四、checker 规则

`./skills/_shared/tests/check_skill_contracts.py` 的 `mode_issues()` 断言：

1. 每个 `aind-*` skill（占位除外）含 `**模式**` 表。
2. 至少一行 mode；`id` 非空且同 skill 内唯一。
3. `type` ∈ {`流程`, `能力`}。
4. 流程行 `终态` 与 `门` 非 `—`；能力行两者为 `—`。
5. `路径` 非空。
6. `线` ∈ 5 线（`交付` / `环境` / `知识` / `治理` / `分发`，可带子域，如 `环境.机器`）。
7. `路径` token ⊆ 6 权限（`observe` / `assess` / `prepare` / `execute` / `gate` / `destroy`）；capability 路径不含 `gate`。
8. `契约` ∈ 契约族（`report` / `evidence` / `declaration` / `ledger` / `reclaim` / `safety` / `verification` / `norm-ownership` / `readiness`）或 `—`。
9. [禁止] skill 级「流程类 / 能力类 / 入口层」标签出现在 `SKILL.md` 正文或 description。

## 五、边界

- mode schema 不定义 skill 行为；行为归各 `SKILL.md` 正文与 `references/`。
- mode schema 不定义报告/证据/台账格式；归契约族。
- 入口层（`deploy.sh`）不是 skill，不写 mode 表。
- `description` 只说做什么 / 输入 / 输出 / 反触发；类型只进 mode 表，[禁止] 用「流程类 / 能力类 / 入口层」贴 skill 标签。

**最后更新**：2026-12-10
**版本**：2.2
**相关文件**：`./docs/architecture/system-model.md`、`./skills/_shared/tests/check_skill_contracts.py`、`./docs/technical/mode-system/README.md`
