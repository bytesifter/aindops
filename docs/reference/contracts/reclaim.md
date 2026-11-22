# 回收契约

## 1. 定位与读者

- **本文**：回收契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/reclaim-contract.md`](../../../skills/_shared/references/reclaim-contract.md)；对象类型 / 寿命 / 归属 / 阶段 owner 的唯一权威在 [`../../../skills/_shared/references/lifecycle-object-contract.md`](../../../skills/_shared/references/lifecycle-object-contract.md)（A/B/C 三表）。
- **读者**：admit / tidy / discard 作者、环境维护者。
- **不覆盖**：删除前置判据与终态核查（归 `skills/_shared/references/safety-redlines.md` §三）；入口 `recycle` 判据（归 `norms/AGENTS-deploy.md` §3.2）。

## 2. 对象与 owner

对象类型、`lifetime`（ephemeral / durable / released）与 `owner`（repo / host / machine）以 A 表为唯一权威；回收动作只作用于 `ephemeral`。每对象一个主回收（admit，本轮）与一个兜底（`and-feature-discard`，漏项 / 存量）；**会话由 admit / tidy 收口**（`archive-session`：经宿主工具直驱，工具不可用回退宿主 UI；discard 经逐对象授权后执行 `delete-session`），tidy 不删除会话。

## 3. 授权三档

- 甲：未合并对象 → 逐对象授权 + 丢失清单。
- 乙：已合并载体残留**且内容可还原**（判据① 全满足，或命中「工具生成忽略物」例外并逐目录列明）→ 批量清单 + 一次授权 + 全量尖端 SHA；含不可还原件者降为**逐对象授权**（`path=authorized`，走通道 3）。
- 丙：已合并集群残留 → 入口 `recycle --ns --branch` 显式指认。

## 3.1 删除通道（判据正文在 `skills/_shared/references/safety-redlines.md` §三）

- **通道 1「已干净」**：无未跟踪 / 无忽略 / 无修改件 → 直接 `worktree remove` + `branch -d`。
- **通道 2「白名单清理」**：有件但逐件带 `same-path-equal` / `blob-reachable` 证据（忽略件并入、目录级 `!!` 需二次展开）→ 取证清单落报告 → `git clean -fd --` / `git restore --` → 再删。
- **通道 3「甲档」**：含不可还原件 → 保留 + 丢失清单，逐对象授权后方可强制删除。
- **通道分流演练**：通道 1 / 2 / 3 各 ≥1 对象执行一轮，逐条四态 + `path` + `proof`（判据与证据落点见 `../../../skills/and-feature-discard/references/discard-standards.md` §九）。

## 4. 四态账

四态账是 `reclaim` 动作的状态投影（C 表 `reclaimed` / `not_applicable` / `kept|blocked` / `failed`）；所有载体共用同一词汇；[禁止] 各写一套。可删性判据与载体无关，载体只决定执行命令。**会话不走四态账**（host 对象：归档用 `archived` / `blocked-host`；删除用 `deleted`）。

## 5. 环终态处置

| 处置 | 适用对象 | 环 |
|---|---|---|
| `reclaim` | 临时对象（ephemeral） | 实现 / 环境 |
| `keep` | 仍在用的 durable 对象 | 定义 / 环境 |
| `promote` | 能力 / 规范 / skill 等成果对象 | 定义 |
| `archive` | 历史 / 已结束对象 | 全部环 |
| `release` | 发布环的 durable 对象 | 发布 |

- 实现环主链：`qualify → admit`；admit 成功后全部 `ephemeral` 必须终态（deleted / archived / blocked）。
- 环境环旁路：`tidy`（盘点孤儿 + 闲置会话归档）、`discard`（授权删除孤儿 / 已归档会话）。
- 发布环：`release` 把 `durable` 转为 `released`；回滚走发布环，不在回收页处理。
- 回收与发布分离：`release` 不是 `reclaim`；不要把发布对象当临时对象删除。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[README.md](README.md)（契约族导航）、[../../architecture/system-model.md](../../architecture/system-model.md)（系统模型）、[lifecycle-object.md](lifecycle-object.md)（对象生命周期）
