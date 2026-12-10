# mode 系统

## 1. 定位与读者

- **本文**：AINDops 1.3 **mode 级类型系统**的技术方案——6 档权限、流程 / 能力判据、环声明、mode 声明与 checker。
- **读者**：skill 作者、维护者。
- **不覆盖**：系统模型见 [`../architecture/system-model.md`](../../architecture/system-model.md)；mode schema 正文见 [`../../skills/_shared/references/mode-schema.md`](../../../skills/_shared/references/mode-schema.md)。

## 决策摘要

- **mode 层长期保留**：类型表不再按 skill 打标签，每个 mode 声明自己的 `type / 环 / 线 / path / terminal / gate / contracts` —— 类型属于 mode 而非 skill；被否替代：按 skill 单一标签（会迫使同一 skill 的多用途被强行压成一个类型，§2）。
- **环不是 mode 类型**：环是归属字段，一个环由多个流程 / 能力组成 —— 把环扩成第三类会让「类型」与「归属」两类判据纠缠；被否替代：`流程 / 能力 / 环` 三类并列（§4）。
- **判定与放行分离**：能力最高到 `assess`，`gate` / `destroy` 是流程专属 —— 能力持有放行权等于让判据自我放行；被否替代：能力也可带 `gate`（§3）。
- **档位不改变类型**：`delivery` / `unit-only` / `smoke` / `apply` / `report-only` 是 mode 内部参数 —— 档位是同一 mode 的执行深度；被否替代：一档一 mode（命令面与契约会膨胀，§4）。
- **一 skill 一 mode 为当前形态**：包内回摆仅在同一对象、同一门、同一终态、动作不可分时发生 —— 否则拆包优于合包；被否替代：默认多 mode 复用（§2）。

上游锚：`../../architecture/system-model.md` §6「6 档权限」、§7「mode / contract / carrier」、§3「五个活动环」。

## 2. skill 与 mode（包与格子）

一个 skill = 一组 mode 的包；`profile` / `action` 是 mode 选择器：

```text
skill（包）
  ├─ mode: qualify        flow       环=实现   线=交付
  ├─ mode: report-only    capability 环=环境   线=环境
  └─ mode: provision      flow       环=环境   线=环境.基础设施
```

- 同一 skill 可同时有 flow 与 capability mode——但当前形态是例外（一 skill 一 mode）；回摆仅在「同一对象、同一门、同一终态、动作不可分」时发生（判据见 §2 末条与 `../../norms/core/AGENTS-skill.md` §三）。
- 类型表不再按 skill 打一个标签；每个 mode 声明自己的 `type / 环 / 线 / path / terminal / gate / contracts`。
- `mode` 层**长期保留**；当前形态 = 一 skill 一 mode（判据 `../../norms/core/AGENTS-skill.md` §三）。包内多 mode 仅在「同一对象、同一门、同一终态、动作不可分」时回摆。

## 3. 6 档权限

| 权限 | 语义 | 是否 gate |
|---|---|---|
| `observe` | 只读取数 | 否 |
| `assess` | 只读出结论 | 否（可出建议） |
| `prepare` | 受控写自身产物 | 否 |
| `execute` | 推进自身状态 | 否 |
| `gate` | 放行 / 阻断另一对象 | 是（流程专属） |
| `destroy` | 不可逆删除 / 回收 | 是（需授权） |

**判定（assess）与放行（gate）分离**：能力可出 findings / 建议处置；放行动作只能由流程或入口执行。

## 4. 流程 / 能力 / 环

```text
流程 = 环内跨格子的路径 + 终态 + 门 + 停止纪律
能力 = 单格，无 gate 动作；只读或受控写自身产物；可带内部方法
环   = 跨线活动组合，不是 mode 类型；由流程编排 skill 串联
```

- `flow` 行必须有 `终态` 与 `门`；`capability` 行两者为 `—`，路径不得含 `gate`。
- `capability` 可带**内部方法**（`references/` 中的步骤 / 检查表）；方法不是流程状态机，不因“有步骤”改判 flow。
- 环不是 mode 类型：一个环可由多个流程 / 能力组成；每个 mode 声明一个主环，跨环服务在正文说明。
- 类型仍只有“流程 / 能力”两类；`环` 是归属字段，不扩成第三类。
- 一个 skill 至少一个 mode；`id` 同 skill 内唯一。
- 档位（`delivery` / `unit-only` / `smoke` / `apply` / `report-only`）是 mode 内部参数，不改变 mode 类型。

## 5. 示例

`aind-machine-provision`：

| mode | 类型 | 环 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|---|
| provision | 流程 | 环境 | 环境.基础设施 | prepare→execute→assess | 基线就绪 | 确认/G7 |
| observe | 能力 | 环境 | 环境.基础设施 | observe→assess | — | — |
| act | 能力 | 环境 | 环境.基础设施 | execute | — | — |
| retire | 流程 | 环境 | 环境.基础设施 | gate→destroy | 已退役 | G7 |

`aind-env-tidy`：

| mode | 类型 | 环 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|---|
| apply | 流程 | 环境 | 环境 | observe→assess→execute | 环境收敛 | 信号/人工 |
| report-only | 能力 | 环境 | 环境 | observe→assess | — | — |

`aind-feature-discard`：

| mode | 类型 | 环 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|---|
| apply | 流程 | 环境 | 环境 | gate→destroy | 授权对象已删 | 人工/复验 |
| report-only | 能力 | 环境 | 环境 | observe→assess | — | — |

## 6. checker

[`../../skills/_shared/tests/check_skill_contracts.py`](../../../skills/_shared/tests/check_skill_contracts.py) 的 `mode_issues()` 当前断言：

- 每个 `aind-*` skill（占位除外）含 `**模式**` 表；
- 至少一行 mode，`id` 非空且唯一；
- 类型 ∈ {流程, 能力}；
- 流程有终态与门；能力无终态/门，路径不含 `gate`；
- `线` ∈ 5 条对象登记（可带子域）；`路径` token ⊆ 6 权限；`契约` ∈ 契约族或 `—`；
- [禁止] skill 级「流程类 / 能力类 / 入口层」标签进入 `SKILL.md` / description。

1.3 目标增量（待后续 change 实现，不在本 change 改 checker）：

- `环` ∈ {定义, 实现, 环境, 发布, 运营, 全环}；
- 每个 mode 一个主环；跨环服务在 description / 正文说明；
- `环` 是归属字段，不改变 `type` 的两类判定。

## 7. 边界

- mode schema 不定义行为；行为归 `SKILL.md` 正文与 `references/`。
- mode 声明不改变流程语义；本页只补声明，不改行为。
- 入口层（`deploy.sh`）不是 skill，不写 mode 表。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[../../architecture/system-model.md](../../architecture/system-model.md)、[../../reference/mode-matrix.md](../../reference/mode-matrix.md)、[../../../skills/_shared/references/mode-schema.md](../../../skills/_shared/references/mode-schema.md)
