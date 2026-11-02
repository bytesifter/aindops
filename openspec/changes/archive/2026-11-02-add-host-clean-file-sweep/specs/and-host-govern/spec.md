# Spec Delta

## ADDED Requirements

### Requirement: 文件粒度清理机制（file-sweep）

清理机制闭集 SHALL 由四机制扩为五机制，新增 `file-sweep`：以条目声明的目录为范围**逐文件**判定，过年龄门的文件 SHALL 删除，未过门的文件 SHALL 原地保留。`file-sweep` SHALL NOT 删除目标目录自身或任何子目录，SHALL NOT 改变 `age-sweep` 的整树语义。

#### Scenario: 逐文件过门删除

- **WHEN** 条目声明 `file-sweep` 且目录内存在已过年龄门的文件
- **THEN** 系统 SHALL 删除这些文件，并只把这些文件的字节计入回收量

#### Scenario: 未过门文件保留

- **WHEN** 目录内存在未过年龄门的新近写入文件
- **THEN** 系统 SHALL 保留这些文件，SHALL NOT 因同目录内存在陈旧文件而一并删除

#### Scenario: 目录结构不被回收

- **WHEN** 某子目录内文件已全部删除
- **THEN** 系统 SHALL 保留该子目录本身，SHALL NOT 删除空目录

#### Scenario: 整树可弃条目不回归

- **WHEN** 条目声明 `age-sweep`
- **THEN** 系统 SHALL 继续按整棵子树判定，行为与本次变更前一致

### Requirement: 文件粒度年龄判据与删前复验

`file-sweep` 的年龄判据 SHALL 取**单个文件**的最后写入时间，SHALL NOT 取子树最大值；有效年龄天数 SHALL 沿用「条目参数 > 全局 `age_days`」解析链；执行时刻 SHALL 对每个文件复验，SHALL NOT 仅依赖扫描期快照。`file-sweep` SHALL 仅用于用户域，系统域条目声明该机制时 SHALL 拒绝并记录。

#### Scenario: 整树活跃但可回收

- **WHEN** 目录子树存在近期写入，但其中大部分文件已过年龄门
- **THEN** 系统 SHALL 删除过门文件，并保留近期写入文件

#### Scenario: 删前复验拦下新写入

- **WHEN** 扫描后被写入的文件进入待删集合
- **THEN** 系统 SHALL 在执行时刻复验并保留该文件

#### Scenario: 条目年龄参数优先

- **WHEN** 条目参数列给出正整数年龄天数
- **THEN** 系统 SHALL 使用该值而非全局 `age_days`

#### Scenario: 系统域拒绝文件粒度裸删

- **WHEN** 系统域条目声明 `file-sweep`
- **THEN** 系统 SHALL 拒绝该条目并记录，SHALL NOT 删除任何文件

### Requirement: 部分删除状态与文件计数

条目结果状态 SHALL 增加 `partial`：同一目标下既有删除成功又有保留（未过门或删除失败）时 SHALL 记 `partial`；仅当可删目标全部删除成功时 SHALL 记 `deleted`；无可删目标时 SHALL 记 `retained`。每个条目 SHALL 记录 `files_deleted`、`files_retained`、`files_failed` 三个计数；`reclaimed_bytes` SHALL 只累计实际删除成功的文件字节。

#### Scenario: 部分成功

- **WHEN** 一条 `file-sweep` 目标删除了部分文件并保留了其余文件
- **THEN** 系统 SHALL 记 `partial`，并给出三个文件计数

#### Scenario: 全部成功

- **WHEN** 一条 `file-sweep` 目标声明的可删文件全部删除成功
- **THEN** 系统 SHALL 记 `deleted`

#### Scenario: 无可删目标

- **WHEN** 目标目录内所有文件均未过年龄门
- **THEN** 系统 SHALL 记 `retained` 并给出保留原因

#### Scenario: 回收字节只计实删

- **WHEN** 条目同时存在删除成功与删除失败的文件
- **THEN** `reclaimed_bytes` SHALL 只累计删除成功的字节，SHALL NOT 计入失败或保留的字节

### Requirement: 条目路径重叠去重

当两个声明目标存在路径包含关系时，父条目的判定与记账范围 SHALL 剔除子条目子树，SHALL NOT 对同一批字节重复计量或重复删除；重叠关系 SHALL 在报告中标明。

#### Scenario: 父子条目同时声明

- **WHEN** 某目标目录位于另一已声明目标目录之下
- **THEN** 父条目 SHALL 在判定与回收统计中排除该子目录

#### Scenario: 不重复记账

- **WHEN** 同一轮中父条目与子条目均产生回收量
- **THEN** 汇总回收量 SHALL 按去重后的字节计算，SHALL NOT 出现同批字节被计两次

#### Scenario: 报告标明重叠

- **WHEN** 条目存在被排除的子条目
- **THEN** 报告 SHALL 注明该条目排除了哪个子路径

### Requirement: 只删文件不删目录与文件级失败继续

`file-sweep` SHALL 只删除文件；单文件因占用 / 锁 / 权限删除失败 SHALL 计入 `files_failed` 并继续处理其余文件，SHALL NOT 因单文件失败中止该条目或整轮。仅当该条目没有任何文件删除成功且存在失败时，状态才 SHALL 记 `failed`。

#### Scenario: 占用文件不中止

- **WHEN** 某个待删文件被进程占用导致删除失败
- **THEN** 系统 SHALL 记录该失败并继续处理同目录内其余文件

#### Scenario: 全部失败才记失败

- **WHEN** 目标内所有待删文件均删除失败
- **THEN** 系统 SHALL 将该条目标记为 `failed` 并记录原因

#### Scenario: 单条目失败不影响其他条目

- **WHEN** 某条目发生文件级失败
- **THEN** 系统 SHALL 继续处理其余条目，SHALL NOT 中止整轮

### Requirement: 有界遍历与文件数上限

逐文件遍历 SHALL 受独立的文件条目数上限 `file_cap` 与墙钟上限双重约束，SHALL NOT 驻留全部文件清单；任一道上限触及 SHALL 记「未判定」并整体保留该目标，SHALL NOT 以不完整统计作为删除依据。

#### Scenario: 触及文件数上限

- **WHEN** 目标内文件条目数达到 `file_cap`
- **THEN** 系统 SHALL 记「未判定」并保留全部文件，SHALL NOT 删除已遍历到的部分

#### Scenario: 未判定不进候选

- **WHEN** 某目标被判「未判定」
- **THEN** 系统 SHALL 将其放入跳过清单并说明上限类型，SHALL NOT 计入画像或候选

#### Scenario: 未声明上限走兜底

- **WHEN** 机器声明未提供 `file_cap`
- **THEN** 系统 SHALL 使用内置兜底值并保持同一「超限即未判定」纪律

### Requirement: 文件粒度清理的报告与账本

`clean` 报告 SHALL 新增「部分删除」分节；条目行 SHALL 带 `files_deleted`、`files_retained`、`files_failed`；账本 `totals` SHALL 增加 `partial` 计数与文件计数合计，账本 `schema` SHALL 保持 `and-host-govern/ledger/1`，读取侧 SHALL 容忍历史行缺键。

#### Scenario: 报告分节可读

- **WHEN** 一轮运行存在 `partial` 条目
- **THEN** 报告 SHALL 在「部分删除」分节列出该条目及其文件计数与原因

#### Scenario: 账本新增字段

- **WHEN** 写入账本行
- **THEN** `totals` SHALL 含 `partial` 与文件计数合计，且 `schema` 仍为 `and-host-govern/ledger/1`

#### Scenario: 历史行兼容

- **WHEN** 读取不含新增字段的历史账本行
- **THEN** 建议箱与报告 SHALL 正常完成，SHALL NOT 因缺键报错
