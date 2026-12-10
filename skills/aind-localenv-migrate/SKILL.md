---
name: aind-localenv-migrate
version: 0.7.4
description: "本机缓存与工作目录迁移（仅本仓 · agent 独跑）：按「当前 OS catalog ∪ 机器声明」的边界做 migrate——预检 → 搬运 / 改道（config-redirect / move-link / official-relocate）→ 对账，失败回滚并记账；系统目录禁迁移，deny-list 是硬地板，必须显式指定目标。一次运行只执行 migrate。当用户要求把缓存或工作目录迁到其他卷、建立重定向时使用。反触发：清理 / 删除（走 aind-localenv-clean）、远程测试机治理（走 aind-machine-provision / aind-machine-repair）、项目环境 / worktree 收敛（走 aind-env-tidy）、分区调整 / 卷管理 / 磁盘扩容 / 硬件故障。"
metadata:
  distribute: false
---

# aind-localenv-migrate 本机迁移（仅本仓 · agent 独跑）

本 skill 是**本机迁移**的唯一入口：把可搬移对象搬到声明目标位置并建立重定向，三段式（预检 → 搬运 / 改道 → 对账），失败回滚。它**只做 migrate**；清理归 `aind-localenv-clean`。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用，不随 CLI 分发。

**执行入口 vs 操作对象**：执行入口 = **本地执行主机**（agent 独跑）；操作对象 = 本机由声明圈定的可搬移对象（用户缓存 / 包管理器缓存 / 系统缓存 / OS 专有对象）。
**标准权威源**：`references/migration-standards.md`（skill 内部唯一权威）。
**引擎**：`./skills/_shared/localenv/scripts/host-govern.ps1 -Action migrate`。
**catalog**：`./skills/_shared/localenv/locations/win.migrate.tsv`（十一列：域 / 源 / 机制 / 参数 / 目标 / 校验 / 回滚 / 风险档 / 影响范围 / 提权 / 备注）。

## 执行入口

**本地执行主机**（当前机器），agent 独跑；不依赖 GUI 交互，幂等可重入；[必须] 显式指定迁移目标。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `migrate` | 流程 | 环境.本地 | gate→execute→destroy | 已迁移 | 风险档/提权 | safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `profile` | 可选 | `apply` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |
| `high_risk` | 可选 | 关（只建议） | 布尔 | 不适用（无引擎消费面） | 取声明默认 |
| `deny_list` | 可选 | 空 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `extra_paths` | 可选 | 空 | 路径 | 不适用（无引擎消费面） | 取声明默认 |
| `data_root` | 可选 | `dev-notes/host` | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `target` | 可选 | 无（[必须] 显式指定） | 文本 | 不适用（无引擎消费面） | 取声明默认 |

- `profile`：操作档：`apply` / `report-only`
- `high_risk`：是否执行 `high` 风险档条目
- `deny_list`：强制跳过路径（含子路径）
- `extra_paths`：机器声明追加的迁移边界
- `data_root`：产物根目录
- `target`：迁移目标卷 / 根

解析链：**本次输入 > `<声明面根>/aindops.yaml` 的 `skills.aind-localenv.*`（clean / migrate 共用的声明块；缺键回退内置兜底）> 内置兜底**；声明结构越界 → 降级为「未声明」并提示。旧键（改名前的 `and-*` 键，以及本 change 前的 `aind-localenv-clean` / `aind-localenv-migrate` 键）不再解析，命中即报迁移告警。


## 安全红线（永久 · 不随档位放宽）

- **动作边界 = 当前 OS catalog ∪ 机器声明**；[禁止] 搬移边界外任何对象。
- **系统目录禁迁移**：`Windows` / `WinSxS` / `System32` / `Windows\Installer` / 驱动存储 [禁止] 迁移，catalog 与执行层双重拒绝。
- **迁移三段式**：预检不过 [禁止] 搬移；对账失败 [必须] 回滚并记账；[禁止] 留下半迁移状态。
- **`high` 风险档默认只建议**；[禁止] 运行期自动打开 `high_risk`。
- **无提权降级**：需提权条目在无管理员权限时 [必须] 降级为只报告。
- **deny-list 是硬地板**；[禁止] 因目标在 catalog 内而绕过。
- **机制闭集**（migrate）：`config-redirect` / `move-link` / `official-relocate`；闭集外 [必须] 拒收并记账，[禁止] 跨族混用。
- 本 skill 只治理**本机文件**；[禁止] 操作 git 对象、项目环境活对象、远程机器或容器。
- 共享块见 `./skills/_shared/references/safety-redlines.md`。

## 需要做的事（义务）

- **[义务]** 一次运行走完「观测 → 执行 → 留痕」；观测与执行都不跨出声明边界。
- **[义务]** 四类产物落 `dev-notes/host/<hostname>/`：`result.json`、`<ts>.md`、`ledger.jsonl`（单次追加一行）、`suggestions.json`。
- **[义务]** 报告按 migrate 分节：已迁移 / 保留 / 跳过 / 回滚 / 失败；每节带原因，失败也是证据。
- **[义务]** 建议覆盖六类信号，其中「回涨」同时覆盖迁移后原路径重新增长。
- **[义务]** 单目标失败记账后继续其余目标；对账失败 → 回滚该目标并记「已回滚」；回滚也失败 → 单列 `failed`、保留现场并停该目标。
- **[义务]** 建议箱状态四态，运行期只读继承，[禁止] 自动改写。

## 停止（目标塌）

平台不在支持列表（v1 仅 Windows）→ 报「不支持」并停；catalog 缺失 → 停并报告；目标未显式指定 → 停；单目标失败 → 记失败、继续；回滚失败 → 单列 `failed` 并停该目标；调用者显式中断。

## 标准驱动

- 迁移侧机制语义、三段式、禁区清单、回滚记账 [必须] 运行时引用 `references/migration-standards.md`。
- 新增操作系统 [必须] 只新增「适配器 + 对应 catalog」，[禁止] 改变机制语义。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 反触发

- 清理 / 删除 → `aind-localenv-clean`。
- 远程测试机的机器供给 / 修复 / 观测 / 执行 → `aind-machine-provision` / `aind-machine-repair` / `aind-machine-observe` / `aind-machine-retire`。
- 项目环境、活 worktree、feature 分支、项目内会话收敛 → `aind-env-tidy`。
- 分区调整、卷管理、磁盘扩容、硬件故障、性能调优 → 不触发本 skill。

## 与共享模块的协作边界

- 共享安全地板与运行时基础定义见 `./skills/_shared/references/`；引擎与 catalog 在 `./skills/_shared/localenv/`。
- 判断（机制闭集命中、预检与对账、风险档与提权门）由本 skill 依 `references/migration-standards.md` 完成。
- 只写本机产物目录；[禁止] 写项目代码、git 对象或其他 skill 的产物目录。
