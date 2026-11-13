---
name: and-localenv-govern
version: 0.6.0
description: "本地 agent 开发环境治理（仅本仓 · agent 独跑 · 机制闭集 · 自进化建议）：对当前 Windows 主机按「当前 OS catalog ∪ 机器声明」的边界做两件事——清理（`clean`：年龄门 + 删前复验 + 应用状态回收）与迁移（`migrate`：预检 → 搬运 / 改道 → 对账，失败回滚，必须显式指定）；清理既管文件路径也管 agent 应用的持久状态（项目档案 / worktree 注册表 / 孤儿会话 / 数据库备份，经 `app-reclaim` 适配器执行并产出回滚脚本）；两动作共用 deny-list 地板与风险档 / 提权门；一次运行只执行一个动作，落 result.json / Markdown 报告 / 单行账本 / 建议箱四类产物，建议箱由账本历史派生六类信号（含孤儿候选 `orphan-app`）但永不参与执行。当用户要求清理本机磁盘垃圾、释放 C 盘空间、清理临时目录 / 包管理器缓存 / 系统更新缓存 / 回收站、清理 agent 应用历史状态（如 opencode 项目档案 / worktree 注册表）、把缓存或工作目录迁到其他卷、复核主机治理建议时使用。反触发：远程测试机治理（走 and-machine-manage）、项目环境 / worktree / 分支 / 会话收敛（走 and-env-tidy）、feature 准出与合并（走 and-feature-qualify / and-feature-admit）、分区调整 / 卷管理 / 磁盘扩容、硬件故障或性能调优、普通 git 操作。"
metadata:
  distribute: false
---

# and-localenv-govern 本地 agent 开发环境治理（仅本仓 · agent 开发环境 · agent 独跑 · 机制闭集 · 自进化）

本 skill 是**本机 agent 开发环境**治理的唯一入口：以「当前 OS catalog ∪ 机器声明」为边界，按动作分两条腿——清理（`clean`）删除声明边界内的可再生内容与应用持久状态，迁移（`migrate`）把可搬移对象搬到声明目标位置并建立重定向。一次运行只执行一个动作，一次运行产出证据产物与建议箱。

**仅本仓**：frontmatter 标记 `metadata.distribute: false`——本 skill **仅 andops 安装 / 使用**，不随 CLI 分发到目标项目；其动作直接作用于执行机本身，跨项目、跨用户，不属于任何单个目标项目。

**执行入口 vs 操作对象**：执行入口 = **本地执行主机**（agent 独跑，单次运行内全自动）；操作对象 = 本机由声明圈定的垃圾对象、可搬移对象（用户缓存 / 包管理器缓存 / 系统缓存 / OS 专有对象）与 agent 应用的持久状态（数据库行 / 注册表行 / 应用自有备份）。

**标准权威源**：`references/cleanup-standards.md`（清理）与 `references/migration-standards.md`（迁移），skill 内部唯一权威，随 skill 分发。
**执行载体**：`scripts/host-govern.ps1`（Windows PowerShell 5.1 收件箱组件，无外部依赖）；应用状态由 `scripts/app/<tool>.ps1` 适配器实现，sqlite 访问器按能力探测（`sqlite3` → `node:sqlite` → `bun:sqlite`）。
**catalog**：`locations/win.clean.tsv`（八列：域 / 对象 / 机制 / 参数 / 风险档 / 影响范围 / 提权 / 备注）与 `locations/win.migrate.tsv`（十一列：域 / 源 / 机制 / 参数 / 目标 / 校验 / 回滚 / 风险档 / 影响范围 / 提权 / 备注）。

## 边界（三层，互不重叠）

| 层 | 对象 | 归属 |
|----|------|------|
| **本机环境**（跨项目） | 本机磁盘上的缓存 / 临时目录 / 系统对象，以及 agent 应用的全局持久状态（项目档案、worktree 注册表、孤儿会话、数据库备份） | 本 skill |
| **项目 git 实体** | 单个项目内的 worktree、feature 分支、会话收敛、合并与归档 | `and-env-tidy` / `and-feature-qualify` / `and-feature-admit` |
| **远程机器** | 测试机的机器供给 / 修复 / 观测 / 执行 | `and-machine-manage` |

判据：**对象属于「本机的、跨项目的」就归本 skill**。同一个 worktree 概念有两种归属——本 skill 只回收**已失去项目上下文的注册残行与空壳目录**，不创建、不合并、不删除仍属于某项目的活 worktree；后者归 `and-env-tidy`。

## 目标（终态，AI 判定）

本机在声明边界内的垃圾被清理、可搬移对象被迁到声明的目标卷，且**每一轮都可复核**：画像、候选、动作结果（删除 / 迁移 / 保留 / 跳过 / 回滚 / 失败）与原因全部落盘；未知占用只进建议箱等人确认。

## 执行入口

**本地执行主机**（当前机器），agent 独跑；不依赖 GUI 交互，幂等可重入。

**模式**（`profile` / `action` 选择；类型属于 mode，不属于 skill）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `clean` | 流程 | 环境.本地 | gate→execute→destroy | 已清理 | 风险档/提权 | safety |
| `migrate` | 流程 | 环境.本地 | gate→execute→destroy | 已迁移 | 风险档/提权 | safety |


## 入参

| 参数 | 含义 | 默认 |
|------|------|------|
| `action` | 动作：`clean` / `migrate`（单次只一个，`all` 不接受） | `clean` |
| `profile` | 操作档：`apply` / `report-only` | `apply` |
| `age_days` | 年龄门天数（整树机制取子树最大最后写入时间；`file-sweep` 逐文件取单个文件时间）。机器级默认；条目 `param` 声明的正整数优先 | 14 |
| `high_risk` | 是否执行 `high` 风险档条目 | 关（只建议） |
| `deny_list` | 强制跳过路径（含子路径） | 空 |
| `scan_roots` | 未知发现的扫描根 | 空 |
| `extra_paths` | 机器声明追加的删除边界 | 空 |
| `unknown_min_bytes` | 未知目录大小阈值 | 200MB |
| `scan_depth` | 未知发现下探深度 | 2 |
| `max_suggestions` | 单次开放建议条数上限 | 5 |
| `subtree_cap` | 子树遍历条目上限（整树机制） | 50000 |
| `file_cap` | 逐文件遍历的文件条目上限（仅 `file-sweep` 生效） | 200000 |
| `subtree_seconds` | 单目标墙钟上限（秒）；计数与删除两阶段各自计时，名义最坏为其两倍 | 60 |
| `probe_roots` | 存活探针扫描面（容器根，目录级只读观测；展开后判定直接子目录） | 四容器：`%USERPROFILE%` / `%LOCALAPPDATA%` / `%APPDATA%` / `%PROGRAMDATA%` |
| `probe_depth` | 探针下探深度（目录级；1 常开，2 覆盖 vendor/app 两层形态） | 1 |
| `probe_budget_seconds` | 孤儿体积结算的**全局**墙钟预算（秒）：只对判为 `orphan` 的目录结算体积，耗尽记「未结算」不阻塞 | 20 |
| `app_database` | 应用状态库路径（空则用适配器默认位置） | 空 |
| `app_active_window_days` | 应用对象判「活跃」的时间窗（天）：窗内更新过或正在忙的会话会挡住归档 | 7 |
| `data_root` | 产物根目录 | `dev-notes/host` |

解析链：**本次输入 > `.opencode/andops.yaml` 的 `skills.and-localenv-govern.*` > 内置兜底**。声明缺失或结构越界（超出最小 YAML 子集）→ 降级为「未声明」并提示，[禁止] 猜测解析。

## 安全红线（永久 · 不随档位放宽）

- **动作边界 = 当前 OS catalog ∪ 机器声明**；[禁止] 删除或搬移边界外任何对象（观测可读任意位置，动作不行）。
- **系统域禁裸删**：系统域只允许 `official-cmd` 或 `special`；`age-sweep` / `file-sweep` [禁止] 用于系统域，catalog 与执行层双重拒绝。
- **系统目录禁迁移**：`Windows` / `WinSxS` / `System32` / `Windows\Installer` / 驱动存储 [禁止] 迁移，catalog 与执行层双重拒绝。
- **`high` 风险档默认只建议**；[禁止] 运行期自动打开 `high_risk`，只由机器声明或本次输入显式开启。
- **无提权降级**：需提权条目在无管理员权限时 [必须] 降级为只报告，[禁止] 静默提权。
- **deny-list 是硬地板**：命中即跳过，[禁止] 因目标在 catalog 内而绕过。
- **删前复验**：整树机制在删除时刻 [必须] 重新计算子树最大最后写入时间，`file-sweep` [必须] 逐文件重新读取最后写入时间，[禁止] 只信扫描快照。
- **只删文件不删目录**：`file-sweep` [禁止] 删除目标目录自身或任何子目录，[禁止] 进入 Junction / SymbolicLink 目录；单文件删除失败 [必须] 计入 `files_failed` 后继续。
- **迁移三段式**：预检不过 [禁止] 搬移；对账失败 [必须] 回滚并记账；[禁止] 留下半迁移状态。
- **建议箱不参与执行**：clean / migrate / scan [禁止] 读取 `suggestions.json`；建议只供人复核后改声明。
- **机制闭集**：清理 `age-sweep` / `file-sweep` / `official-cmd` / `admin-gated` / `special` / `app-reclaim`，迁移 `config-redirect` / `move-link` / `official-relocate`；机制不在对应闭集内 [必须] 拒收并记账，[禁止] 猜测执行，[禁止] 跨族混用。
- **app 行不吃路径门**：`app-reclaim` 的对象是应用标识而非路径，跳过边界 / deny-list / 系统域裸删三道路径门；补偿的是 catalog 强制 `elevated=no`、风险档门与逐候选复核。
- **应用动作回滚强制**：可逆应用动作 [必须] 产出回滚脚本（`dev-notes/host/<hostname>/rollback/`），不可逆动作 [必须] 在报告里标注且 [禁止] 伪造回滚脚本；`project` 类行 [禁止] 硬删，只能置 `time_archived`。
- 本 skill 只治理**本机文件与应用持久状态**；[禁止] 操作 git 载体、项目环境的活对象、远程机器或容器。

（共享块见 `../_shared/references/safety-redlines.md`。）

## 需要做的事（义务）

- **[义务]** 一次运行走完「观测 → 执行 → 留痕」；观测与执行都不跨出声明边界。
- **[义务]** 四类产物落 `dev-notes/host/<hostname>/`：`result.json`、`<ts>.md`、`ledger.jsonl`（单次追加一行）、`suggestions.json`。
- **[义务]** 报告按动作分节：`clean` 为删除 / 部分删除 / 保留 / 跳过 / 失败，`migrate` 为已迁移 / 保留 / 跳过 / 回滚 / 失败；`clean` 条目行 [必须] 带 `files_deleted` / `files_retained` / `files_failed` 三计数，存在条目重叠时注明排除的子路径；`app-reclaim` 动作另出「应用回收」节，列出候选、跳过 / 失败计数、sqlite 访问器与回滚脚本路径；每节带原因，失败也是证据。
- **[义务]** 建议覆盖 `unknown-large` / `regrowth` / `frequent-skip` / `zero-yield` / `threshold-drift` / `orphan-app` 六类信号，每条带出现次数 / 累计字节 / 最后出现；「回涨」同时覆盖迁移后原路径重新增长；`orphan-app` 与其余五类的开放名额各自独立计数。
- **[义务]** 未知目录只建议、[禁止] 删除；低置信度建议进「观察中」，开放建议条数受上限约束。
- **[义务]** 孤儿候选只建议、[禁止] 删除：存活探针产出的 `orphan` 目录 [禁止] 进清理候选与执行器，只进报告「孤儿候选」节与建议箱等人复核；检测点目录（分发器 marker 在场）[必须] 附「删除将同时移除分发器托管内容与检测点记录」的副作用告警。
- **[义务]** 探针失败必须落 `undetermined`：任一路信号采集失败时对应目录 [禁止] 判 `orphan`，结论 [必须] 降级 `undetermined` 并附失败路由与原因；报告 [必须] 给出「采集了几路、失败几路」，[禁止] 把探针失败渲染成「无孤儿」。
- **[义务]** 建议箱状态四态（`open` / `observing` / `promoted` / `dismissed`）；`promoted` / `dismissed` 只由人写入，运行期按 `(kind, target)` 只读继承，[禁止] 自动改写。
- **[义务]** 单目标失败记账后继续处理其余目标，[禁止] 因单目标失败中止整轮。

## 停止（目标塌）

平台不在支持列表（v1 仅 Windows）→ 报「不支持」并停，[禁止] 任何删除或搬移动作；catalog 缺失 → 停并报告；单目标失败 → 该目标记失败、继续其余目标；迁移对账失败 → 回滚该目标并记「已回滚」；回滚也失败 → 单列 `failed`、保留现场并停该目标，[禁止] 静默吞掉；声明结构越界 → 降级为未声明并继续（用兜底）；调用者显式中断。

## 标准驱动

- 清理侧机制语义、年龄门与删除判定、风险档 / 提权行为矩阵、扫描有界与防环、证据产物与建议回路、`app-reclaim` 适配器契约 [必须] 运行时引用 `references/cleanup-standards.md`（适配器契约见其 §2.4）。
- 迁移侧机制语义、三段式、禁区清单、回滚记账 [必须] 运行时引用 `references/migration-standards.md`。
- 新增操作系统 [必须] 只新增「适配器 + 对应 catalog」，[禁止] 改变机制语义。
- 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 反触发

- 远程测试机的机器供给 / 修复 / 观测 / 执行 → `and-machine-manage`，不在本 skill 范围。
- 项目环境、活 worktree、feature 分支、项目内会话收敛 → `and-env-tidy`，不在本 skill 范围；本 skill 只回收**已失去项目上下文的注册残行与空壳目录**，不创建、不合并、不删除活 worktree。
- feature 侧准出、feature→master 合并与归档 → `and-feature-qualify` / `and-feature-admit`。
- 分区调整、卷管理、磁盘扩容 → 不是文件级治理，不触发本 skill。
- 硬件故障、磁盘坏道、性能调优 → 不是主机治理问题，不触发本 skill。
- 普通 git 操作（提交 / rebase / worktree 创建）→ 不触发本 skill。

## 与共享模块的协作边界

- 共享安全地板与运行时基础定义见 `../_shared/references/`；本 skill 不自建跨 skill 交接契约。
- 判断（机制闭集命中、年龄门、风险档与提权门、迁移预检与对账、建议置信度）由本 skill 依 `references/cleanup-standards.md` 与 `references/migration-standards.md` 完成；[禁止] 把判断外包给建议箱或历史报告。
- 只写本机产物目录；[禁止] 写项目代码、git 载体或其他 skill 的产物目录。
