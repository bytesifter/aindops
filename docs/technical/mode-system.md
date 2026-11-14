# mode 系统

## 1. 定位与读者

- **本文**：AndOps 2.x **mode 级类型系统**的技术方案——6 档权限、flow / capability 判据、mode 声明与 checker。
- **读者**：skill 作者、维护者。
- **不覆盖**：系统坐标系见 [`../architecture/system-model.md`](../architecture/system-model.md)；mode schema 正文见 [`../../skills/_shared/references/mode-schema.md`](../../skills/_shared/references/mode-schema.md)。

## 2. 类型属于 mode，不属于 skill

一个 skill = 一组 mode 的包；`profile` / `action` 是 mode 选择器：

```text
skill（包）
  ├─ mode: qualify        flow      交付
  ├─ mode: report-only    capability 环境
  └─ mode: provision      flow      环境.机器
```

- 同一 skill 可同时有 flow 与 capability mode（如 `and-machine-manage` / `and-env-tidy`）。
- 类型表不再按 skill 打一个标签；每个 mode 声明自己的 `type / line / path / terminal / gate / contracts`。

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

## 4. flow / capability 判据

```text
flow       = 同线跨格子的路径 + 终态 + 门 + 停止纪律
capability = 单格，无 gate 动作；只读或受控写自身产物；可带内部方法
```

- `flow` 行必须有 `终态` 与 `门`；`capability` 行两者为 `—`，路径不得含 `gate`。
- `capability` 可带**内部方法**（`references/` 中的步骤 / 检查表）；方法不是流程状态机，不因“有步骤”改判 flow。
- 一个 skill 至少一个 mode；`id` 同 skill 内唯一。
- 档位（`delivery` / `unit-only` / `smoke` / `apply` / `report-only`）是 mode 内部参数，不改变 mode 类型。

## 5. 示例

`and-machine-manage`：

| mode | 类型 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|
| provision | 流程 | 环境.机器 | prepare→execute→assess | 基线就绪 | 确认/G7 |
| observe | 能力 | 环境.机器 | observe→assess | — | — |
| act | 能力 | 环境.机器 | execute | — | — |
| retire | 流程 | 环境.机器 | gate→destroy | 已退役 | G7 |

`and-env-tidy`：

| mode | 类型 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|
| apply | 流程 | 环境 | observe→assess→execute | 环境收敛 | 信号/人工 |
| report-only | 能力 | 环境 | observe→assess | — | — |

`and-feature-discard`：

| mode | 类型 | 线 | 路径 | 终态 | 门 |
|---|---|---|---|---|---|
| apply | 流程 | 环境 | gate→destroy | 授权对象已删 | 人工/复验 |
| report-only | 能力 | 环境 | observe→assess | — | — |

## 6. checker

[`../../skills/_shared/tests/check_skill_contracts.py`](../../skills/_shared/tests/check_skill_contracts.py) 的 `mode_issues()` 断言：

- 每个 `and-*` skill（占位除外）含 `**模式**` 表；
- 至少一行 mode，`id` 非空且唯一；
- 类型 ∈ {流程, 能力}；
- 流程有终态与门；能力无终态/门，路径不含 `gate`；
- `线` ∈ 5 线（可带子域）；`路径` token ⊆ 6 权限；`契约` ∈ 契约族或 `—`；
- [禁止] skill 级「流程类 / 能力类 / 入口层」标签进入 `SKILL.md` / description。

## 7. 边界

- mode schema 不定义行为；行为归 `SKILL.md` 正文与 `references/`。
- mode 声明不改变流程语义；P2 只补声明，P3-P5 才动行为。
- 入口层（`deploy.sh`）不是 skill，不写 mode 表。

**最后更新**：2026-11-14
**版本**：2.1
**相关文件**：[../architecture/system-model.md](../architecture/system-model.md)、[../../skills/_shared/references/mode-schema.md](../../skills/_shared/references/mode-schema.md)、[../../skills/_shared/tests/check_skill_contracts.py](../../skills/_shared/tests/check_skill_contracts.py)
