# 对象生命周期契约

## 1. 定位与读者

- **本文**：对象生命周期契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/lifecycle-object-contract.md`](../../../skills/_shared/references/lifecycle-object-contract.md)。
- **读者**：skill 作者、环境维护者、收口 / 回收流程作者。
- **不覆盖**：回收判据与授权（归 `reclaim-contract.md` / `safety-redlines.md`）；对象登记总表见 [`../../reference/objects.md`](../../reference/objects.md)。

## 2. A / B / C 三表

| 表 | 内容 | 用途 |
|---|---|---|
| **A** | 对象类型 / 寿命 / 归属 / 阶段 owner | 对象是什么、归谁 |
| **B** | 动作（register / advance / close / reclaim / release） | 对象能做什么 |
| **C** | 运行期实例与终态 | 本轮实际对象的状态 |

- 唯一权威：`../../../skills/_shared/references/lifecycle-object-contract.md`。
- 本页只做投影；[禁止] 在本页另造对象类型或终态词汇。

## 3. 寿命与归属

| 字段 | 取值 | 含义 |
|---|---|---|
| `lifetime` | `ephemeral` / `durable` / `released` | 临时 / 耐用 / 已发布 |
| `owner` | `repo` / `host` / `machine` | 仓库 / 宿主 / 机器 |
| 终态 | `reclaim` / `keep` / `promote` / `archive` / `release` | 回收 / 保留 / 固化 / 归档 / 发布 |

- `ephemeral` 对象在环终态 [必须] `reclaim` 或 `archive`。
- `durable` 对象在环终态 [必须] `keep`、`promote` 或 `archive`。
- `released` 对象在发布环终态 [必须] `release`、`archive` 或 `rollback`。

## 4. 五种终态处置

| 处置 | 适用对象 | 含义 |
|---|---|---|
| `reclaim` | 临时对象 | 删除 / 回收，回到基线 |
| `keep` | 仍在用的 durable 对象 | 保留，等待下一轮 |
| `promote` | 能力 / 规范 / skill 等成果对象 | 从候选提升为固化产物 |
| `archive` | 历史 / 已结束对象 | 归档，保留证据 |
| `release` | 发布环的 durable 对象 | 从候选版本转为已发布 |

## 5. 与环的关系

- 定义环产出 `durable` 成果对象（需求 / 方案 / 规范 / skill），终态 `promote` 或 `keep`。
- 实现环回收 `ephemeral` 对象（分支 / worktree / 会话 / ns / 镜像 tag），终态 `reclaim` 或 `archive`。
- 环境环回收基础设施与项目环境的临时对象；成果对象 `keep` / `archive`。
- 发布环把 `durable` 制品转为 `released`，终态 `release` / `archive` / `rollback`。
- 运营环产出反馈 / 事故对象，终态 `archive` 或进入定义环。

**最后更新**：2026-11-20
**版本**：1.3.0
**相关文件**：[../system-model.md](../system-model.md)（系统模型）、[../../reference/objects.md](../../reference/objects.md)（对象登记）、[reclaim.md](reclaim.md)（回收契约）
