---
name: aind-localenv-clean
version: 0.7.4
description: "本机磁盘与应用状态清理（仅本仓 · agent 独跑）：按「当前 OS catalog ∪ 机器声明」的边界做 clean——年龄门 / 逐文件扫描 / 官方命令 / 提权门 / 应用状态回收（项目档案 / worktree 注册表 / 孤儿会话 / 数据库备份，经 app-reclaim 适配器执行并产出回滚脚本）；deny-list 是硬地板，删除前复验，未知目录与孤儿只进建议箱。一次运行只执行 clean。当用户要求清理本机磁盘垃圾、释放 C 盘空间、清理临时目录 / 包管理器缓存 / 系统更新缓存 / 回收站、清理 agent 应用历史状态时使用。反触发：迁移 / 搬运 / 改道（走 aind-localenv-migrate）、远程测试机治理（走 aind-machine-provision / aind-machine-repair）、项目环境 / worktree / 会话收敛（走 aind-env-tidy）、分区调整 / 卷管理 / 硬件故障。"
metadata:
  distribute: false
---

# aind-localenv-clean 本机清理（仅本仓 · agent 独跑）

本 skill 是**本机清理**的唯一入口：按「当前 OS catalog ∪ 机器声明」的边界删除可再生内容与应用持久状态，产出证据产物与建议箱。它**只做 clean**；迁移归 `aind-localenv-migrate`。

**仅本仓**：`metadata.distribute: false`——仅 aindops 安装 / 使用，不随 CLI 分发；动作直接作用于执行机本身，跨项目、跨用户。

**执行入口 vs 操作对象**：执行入口 = **本地执行主机**（agent 独跑，单次运行内全自动）；操作对象 = 本机由声明圈定的垃圾对象与 agent 应用的持久状态。
**标准权威源**：`references/cleanup-standards.md`（skill 内部唯一权威）。
**引擎**：`./skills/_shared/localenv/scripts/host-govern.ps1 -Action clean`；应用状态由 `./skills/_shared/localenv/scripts/app/<tool>.ps1` 适配器实现，sqlite 访问器按能力探测（`sqlite3` → `node:sqlite` → `bun:sqlite`）。
**catalog**：`./skills/_shared/localenv/locations/win.clean.tsv`（八列：域 / 对象 / 机制 / 参数 / 风险档 / 影响范围 / 提权 / 备注）。

## 执行入口

**本地执行主机**（当前机器），agent 独跑；不依赖 GUI 交互，幂等可重入。

**模式**（`profile` / `action` 选择）：

| mode | 类型 | 线 | 路径 | 终态 | 门 | 契约 |
|------|------|----|------|------|----|------|
| `clean` | 流程 | 环境.本地 | gate→execute→destroy | 已清理 | 风险档/提权 | safety |

- 执行入口判定权威表：`./skills/_shared/references/safety-redlines.md` §一（锚点域 `host`）；本 skill 只保留下列入口细节，[禁止] 复述表内判据。
- **host 域口径（B 档）**：入口事实 [必须] 可指认（本机执行 / 仅 aindops 仓库），不强制固定 master；执行指纹随报告落 `entry_fingerprint`（裁决见 change `align-skill-entry-anchors` design D4，按 B 档落地）。
- [必须] 报告落 `entry_fingerprint`（`branch` / `worktree` / `host` / `session`；缺映射能力记 `N/A（宿主不支持会话映射）`，判据 `./base-definition.md` §七）。

## 入参

加载面零参数：调用方点名经本表参数传递；缺参数时 [必须] 显式声明作用范围（全量 / 点名）。

| 参数 | 必填 | 默认 | 类型 | 引擎绑定 | 缺席行为 |
|------|------|------|------|----------|----------|
| `profile` | 可选 | `apply` | 枚举(见标准驱动) | 不适用（无引擎消费面） | 取声明默认 |
| `age_days` | 可选 | 14 | 天数 | 不适用（无引擎消费面） | 取声明默认 |
| `high_risk` | 可选 | 关（只建议） | 布尔 | 不适用（无引擎消费面） | 取声明默认 |
| `deny_list` | 可选 | 空 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `scan_roots` | 可选 | 空 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `extra_paths` | 可选 | 空 | 路径 | 不适用（无引擎消费面） | 取声明默认 |
| `unknown_min_bytes` | 可选 | 200MB | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `scan_depth` | 可选 | 2 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `max_suggestions` | 可选 | 5 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `subtree_cap` | 可选 | 50000 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `file_cap` | 可选 | 200000 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `subtree_seconds` | 可选 | 60 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `probe_roots` | 可选 | 四容器 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `probe_depth` | 可选 | 1 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `probe_budget_seconds` | 可选 | 20 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `app_database` | 可选 | 空 | 文本 | 不适用（无引擎消费面） | 取声明默认 |
| `app_active_window_days` | 可选 | 7 | 天数 | 不适用（无引擎消费面） | 取声明默认 |
| `data_root` | 可选 | `dev-notes/host` | 文本 | 不适用（无引擎消费面） | 取声明默认 |

- `profile`：操作档：`apply` / `report-only`
- `age_days`：年龄门天数（整树机制取子树最大最后写入时间；`file-sweep` 逐文件取单个文件时间）
- `high_risk`：是否执行 `high` 风险档条目
- `deny_list`：强制跳过路径（含子路径）
- `scan_roots`：未知发现的扫描根
- `extra_paths`：机器声明追加的删除边界
- `unknown_min_bytes`：未知目录大小阈值
- `scan_depth`：未知发现下探深度
- `max_suggestions`：单次开放建议条数上限
- `subtree_cap`：子树遍历条目上限（整树机制）
- `file_cap`：逐文件遍历的文件条目上限（仅 `file-sweep` 生效）
- `subtree_seconds`：单目标墙钟上限（秒）；计数与删除两阶段各自计时，名义最坏为其两倍
- `probe_roots`：存活探针扫描面（容器根，目录级只读观测）
- `probe_depth`：探针下探深度（目录级）
- `probe_budget_seconds`：孤儿体积结算的全局墙钟预算（秒）
- `app_database`：应用状态库路径（空则用适配器默认位置）
- `app_active_window_days`：应用对象判「活跃」的时间窗（天）
- `data_root`：产物根目录

解析链：**本次输入 > `<声明面根>/aindops.yaml` 的 `skills.aind-localenv.*`（clean / migrate 共用的声明块；缺键回退内置兜底）> 内置兜底**；声明结构越界 → 降级为「未声明」并提示。旧键（改名前的 `and-*` 键，以及本 change 前的 `aind-localenv-clean` / `aind-localenv-migrate` 键）不再解析，命中即报迁移告警。


## 安全红线（永久 · 不随档位放宽）

- **动作边界 = 当前 OS catalog ∪ 机器声明**；[禁止] 删除边界外任何对象（观测可读任意位置，动作不行）。
- **系统域禁裸删**：系统域只允许 `official-cmd` 或 `special`；`age-sweep` / `file-sweep` [禁止] 用于系统域。
- **`high` 风险档默认只建议**；[禁止] 运行期自动打开 `high_risk`。
- **无提权降级**：需提权条目在无管理员权限时 [必须] 降级为只报告。
- **deny-list 是硬地板**：命中即跳过，[禁止] 因目标在 catalog 内而绕过。
- **删前复验**：整树机制 [必须] 重新计算子树最大最后写入时间，`file-sweep` [必须] 逐文件重读；[禁止] 只信扫描快照。
- **只删文件不删目录**：`file-sweep` [禁止] 删除目标目录自身或任何子目录，[禁止] 进入 Junction / SymbolicLink 目录。
- **建议箱不参与执行**：`[禁止]` 读取 `suggestions.json`。
- **机制闭集**（clean）：`age-sweep` / `file-sweep` / `official-cmd` / `admin-gated` / `special` / `app-reclaim`；闭集外 [必须] 拒收并记账。
- **app 行不吃路径门**：跳过边界 / deny-list / 系统域裸删三道路径门；补偿 = catalog 强制 `elevated=no`、风险档门与逐候选复核。
- **应用动作回滚强制**：可逆应用动作 [必须] 产出回滚脚本（`dev-notes/host/<hostname>/rollback/`）；不可逆动作 [必须] 标注且 [禁止] 伪造回滚脚本；`project` 类行 [禁止] 硬删，只能置 `time_archived`。
- 本 skill 只治理**本机文件与应用持久状态**；[禁止] 操作 git 对象、项目环境活对象、远程机器或容器。
- 共享块见 `./skills/_shared/references/safety-redlines.md`。

## 需要做的事（义务）

- **[义务]** 一次运行走完「观测 → 执行 → 留痕」；观测与执行都不跨出声明边界。
- **[义务]** 四类产物落 `dev-notes/host/<hostname>/`：`result.json`、`<ts>.md`、`ledger.jsonl`（单次追加一行）、`suggestions.json`。
- **[义务]** 报告按 clean 分节：删除 / 部分删除 / 保留 / 跳过 / 失败；条目行 [必须] 带 `files_deleted` / `files_retained` / `files_failed` 三计数；存在条目重叠时注明排除的子路径；`app-reclaim` 另出「应用回收」节（候选、跳过 / 失败计数、sqlite 访问器、回滚脚本路径）。
- **[义务]** 建议覆盖六类信号（`unknown-large` / `regrowth` / `frequent-skip` / `zero-yield` / `threshold-drift` / `orphan-app`），每条带出现次数 / 累计字节 / 最后出现；`orphan-app` 与其余五类开放名额独立计数。
- **[义务]** 未知目录只建议、[禁止] 删除；低置信度进「观察中」，开放条数受上限约束。
- **[义务]** 孤儿候选只建议、[禁止] 删除；检测点目录（分发器 marker 在场）[必须] 附副作用告警。
- **[义务]** 探针失败落 `undetermined`；[禁止] 判 `orphan`；报告 [必须] 给「采集几路、失败几路」。
- **[义务]** 建议箱状态四态（`open` / `observing` / `promoted` / `dismissed`）；`promoted` / `dismissed` 只由人写，运行期只读继承。
- **[义务]** 单目标失败记账后继续，[禁止] 中止整轮。

## 停止（目标塌）

平台不在支持列表（v1 仅 Windows）→ 报「不支持」并停；catalog 缺失 → 停并报告；单目标失败 → 记失败、继续；声明结构越界 → 降级为未声明并继续；调用者显式中断。

## 标准驱动

- 清理侧机制语义、年龄门与删除判定、风险档 / 提权行为矩阵、扫描有界与防环、证据产物与建议回路、`app-reclaim` 适配器契约 [必须] 运行时引用 `references/cleanup-standards.md`。
- 新增操作系统 [必须] 只新增「适配器 + 对应 catalog」，[禁止] 改变机制语义。
- 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 反触发

- 迁移 / 搬运 / 改道 → `aind-localenv-migrate`。
- 远程测试机的机器供给 / 修复 / 观测 / 执行 → `aind-machine-provision` / `aind-machine-repair` / `aind-machine-observe` / `aind-machine-retire`。
- 项目环境、活 worktree、feature 分支、项目内会话收敛 → `aind-env-tidy`。
- feature 侧准出、合并与归档 → `aind-feature-qualify` / `aind-feature-admit`。
- 分区调整、卷管理、磁盘扩容、硬件故障、性能调优 → 不触发本 skill。

## 与共享模块的协作边界

- 共享安全地板与运行时基础定义见 `./skills/_shared/references/`；引擎与 catalog 在 `./skills/_shared/localenv/`。
- 判断（机制闭集命中、年龄门、风险档与提权门、建议置信度）由本 skill 依 `references/cleanup-standards.md` 完成；[禁止] 外包给建议箱或历史报告。
- 只写本机产物目录；[禁止] 写项目代码、git 对象或其他 skill 的产物目录。
