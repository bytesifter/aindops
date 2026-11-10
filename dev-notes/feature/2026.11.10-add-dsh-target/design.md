# 技术决策摘要

## 背景与约束

- AndOps 原本只装配 opencode 宿主；DSH（DeepSeek Harness）是第二个宿主，技能面存在（`.dsh/skills`），**没有命令面**（`commands/` 不存在）。
- 声明类文件（`andops.yaml` / `machines/` / `exec-env.local.env`）必须只有一份，落点由「含 `andops.yaml` 的宿主目录」决定（R-2）。
- 迭代身份原先由分支名反查；worktree/分支与迭代并无内在 1:1（R-4）。

## 决策摘要

| 编号 | 决策 | 覆盖 |
|---|---|---|
| D1 | 宿主差异做成数据表 `HOST_PROFILES`（宿主目录 / 技能子目录 / 命令面 / 机器面 / 清单名），不做接口层 | R-1 |
| D2 | 声明面根 = 含 `andops.yaml` 的宿主目录；双份判分裂，`and-env-ready` 记红 | R-2 |
| D3 | 部署清单单份（落声明面根），记 `targets` + 逐宿主 `faces`；旧扁平结构按 opencode 迁移 | R-3 |
| D4 | `and update` 缺省遍历 manifest 的 `targets`；`--target` 显式只更一个 | R-3 |
| D5 | 迭代身份改为声明制：页脚 `**批次**` + `**change 清单**`，删 `**分支**` 全 ref | R-4 |
| D6 | 门禁改为「携带 change ↔ 迭代清单」双向核对；档位 `delivery` / `smoke` / `removal` | R-5 |
| D7 | DSH 状态读取面另案（`add-dsh-state-reader`），本迭代只登记 | R-6 |

## 关键取舍

- **数据表 vs 接口**：两宿主到第三宿主只需加一行数据 + 一个读取模块；接口层会引入不必要的抽象成本（否决）。
- **单份清单 vs 每宿主一份**：单份避免"两个真相"，代价是清单落点要按声明面根判定（D3）；选单份。
- **删分支绑定 vs 保留基数**：保留基数会误伤"规划态 change"（本次实际踩到）；改为声明核对，代价是合并回滚粒度变大（接受）。
- **`removal` 独立档 vs 并入 smoke**：smoke 是"弱证据交付"，与"交付物就是删除"不是一回事，独立成档（D6）。

## 下游承接项

- `add-dsh-state-reader`：R-6 的读取面实现（独立 worktree、独立迭代声明）。
- 清理器安全缺陷（opencode 批量 `worktree remove --force --force`）：另案，不与本迭代合并。

## 填写规则

本文件收技术决策与取舍，逐条标注覆盖的 R 标识；不复述需求正文，不写任务清单（归 change `tasks.md`）。
