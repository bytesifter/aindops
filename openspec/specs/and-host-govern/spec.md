# and-host-govern Specification

## Purpose
TBD - created by archiving change tune-host-govern-thresholds. Update Purpose after archive.

## Requirements

### Requirement: 年龄门的全局默认与条目覆盖纪律

有效年龄天数 SHALL 由条目参数列的正整数覆盖全局 `age_days`；参数列为 `-` 时取全局值。全局值是**机器级默认**，SHALL NOT 被当作某一类对象的固有保留期；保留价值高于全局值的条目（崩溃转储、错误报告等诊断材料）SHALL 在参数列显式声明不小于其保留价值的天数，SHALL NOT 依赖全局默认。

#### Scenario: 全局值变更传导到默认条目

- **WHEN** 条目参数列为 `-`，且全局 `age_days` 由 14 改为 7
- **THEN** 该条目本轮有效年龄天数 SHALL 为 7 天

#### Scenario: 显式声明不被全局值压缩

- **WHEN** 条目参数列声明为 30、60 或 90，而全局 `age_days` 为 7
- **THEN** 该条目本轮有效年龄天数 SHALL 保持条目声明值，SHALL NOT 取全局值

#### Scenario: 诊断材料不依赖全局默认

- **WHEN** catalog 含崩溃转储与 Windows 错误报告条目
- **THEN** 这两条参数列 SHALL 为正整数天数，SHALL NOT 为 `-`

#### Scenario: 目录文案与实际机制一致

- **WHEN** 某条目声明 `file-sweep`
- **THEN** 其备注 SHALL 描述逐文件判定语义，SHALL NOT 描述整树最大写入时间语义

### Requirement: 清理预算的双阶段语义

`subtree_seconds` SHALL 同时且**分别**约束逐文件清理的计数遍历与删除遍历：两阶段各自从零计时，单目标名义最坏耗时为该值的两倍。声明值 SHALL 足以覆盖一次完整积压清理所需的删除耗时，SHALL NOT 使积压清理由「一轮完成」退化为「多轮反复」。

#### Scenario: 两阶段各自计时

- **WHEN** 单个 `file-sweep` 目标进入清理流程
- **THEN** 计数遍历与删除遍历 SHALL 各自从零开始计时，各自不超过 `subtree_seconds`

#### Scenario: 积压一轮清完

- **WHEN** 目标内已过年龄门的文件总量按实测删除吞吐换算的耗时不超过 `subtree_seconds`
- **THEN** 该目标本轮 SHALL 完成全部可删文件的删除，状态记 `deleted`，SHALL NOT 停在 `partial`

#### Scenario: 触达预算不记为整体完成

- **WHEN** 删除遍历触达 `subtree_seconds` 而队列仍有待处理目录
- **THEN** 结果 SHALL 说明触达墙钟上限，SHALL NOT 把未处理的剩余文件记成已删除或已完成

### Requirement: 主机治理的执行入口与触发边界

本能力 SHALL 仅作用于**本地执行主机**，以**用户输入驱动**方式运行；SHALL NOT 自动触发（无定时 / 开机自检）。v1 仅实现 Windows 平台；其他平台 SHALL 报告「不支持（原因）」且 SHALL NOT 执行任何清理或迁移动作。

#### Scenario: 用户显式触发
- **WHEN** 用户显式调用本能力
- **THEN** 系统 SHALL 在本地执行主机执行观测与对应动作，并产出证据产物

#### Scenario: 禁止自动触发
- **WHEN** 没有任何用户显式调用
- **THEN** 系统 SHALL NOT 执行扫描、清理或迁移

#### Scenario: 不支持的平台
- **WHEN** 在非 Windows 平台调用
- **THEN** 系统 SHALL 报告「不支持」并 SHALL NOT 执行任何删除或迁移

### Requirement: 动作轴与单次单一动作

本能力 SHALL 支持 `clean` 与 `migrate` 两个动作。单次运行 SHALL 只执行一个动作；`action` 默认 SHALL 为 `clean`，`migrate` SHALL 仅在调用方显式指定时执行。

#### Scenario: 默认执行清理
- **WHEN** 调用方未指定动作
- **THEN** 系统 SHALL 以 `clean` 执行，SHALL NOT 执行任何迁移

#### Scenario: 迁移需显式指定
- **WHEN** 调用方显式指定 `migrate`
- **THEN** 系统 SHALL 执行迁移流程，SHALL NOT 执行清理删除

### Requirement: 清理机制闭集

清理动作 SHALL 限定在四个 OS 无关机制的闭集内：`age-sweep`、`official-cmd`、`admin-gated`、`special`。catalog 条目 SHALL 声明机制；机制不在闭集内时 SHALL 拒绝该条目并记录原因，SHALL NOT 猜测执行。

#### Scenario: 机制分派
- **WHEN** catalog 条目声明 `official-cmd`
- **THEN** 系统 SHALL 调用该条目指定的官方命令执行清理

#### Scenario: 未知机制拒绝
- **WHEN** catalog 条目声明闭集外的清理机制
- **THEN** 系统 SHALL 跳过该条目并记录「机制不支持」，SHALL NOT 执行删除

### Requirement: 迁移机制闭集

迁移动作 SHALL 限定在三个 OS 无关机制的闭集内：`config-redirect`、`move-link`、`official-relocate`。同一对象存在多种可用机制时，系统 SHALL 优先选择不产生重定向链接的机制。

#### Scenario: 配置改道生效
- **WHEN** 条目声明 `config-redirect`
- **THEN** 系统 SHALL 修改对应工具的配置使其指向新位置，并在原位置 SHALL NOT 创建链接

#### Scenario: 未知迁移机制拒绝
- **WHEN** 条目声明闭集外的迁移机制
- **THEN** 系统 SHALL 跳过该条目并记录「机制不支持」，SHALL NOT 执行搬移

### Requirement: 声明边界

清理与迁移的目标边界 SHALL 等于「当前 OS 的 catalog ∪ 机器声明」；观测与发现 MAY 读任意位置，但删除与搬移动作 SHALL NOT 越出该边界。

#### Scenario: 边界内执行
- **WHEN** 目标位于声明边界内且通过该动作对应的机制门
- **THEN** 系统 SHALL 执行该动作并记录结果

#### Scenario: 边界外只报告
- **WHEN** 发现未被声明的高占用目录
- **THEN** 系统 SHALL 仅报告，SHALL NOT 删除或迁移

### Requirement: catalog 条目属性与缺项

每个 catalog 条目 SHALL 携带 `domain`、`scope`、风险档（`safe` / `medium` / `high`）与是否需提权；`domain`、`scope`、提权三项 SHALL 相互正交标注。条目目标不存在时 SHALL 视为 no-op 并记录。

#### Scenario: 三轴正交标注
- **WHEN** 读取任一条目
- **THEN** 系统 SHALL 同时给出对象类别、影响范围（账户级 / 机器级）与提权需求，三者各自独立取值

#### Scenario: 缺项 no-op
- **WHEN** 条目的目标在本机不存在
- **THEN** 系统 SHALL 记录「不存在」并继续其他条目，SHALL NOT 报错中止

### Requirement: 年龄门与子树时间判据

`age-sweep` 的年龄判据 SHALL 取目标子树内所有文件的最大最后写入时间，SHALL NOT 使用目录自身的最后写入时间；执行时 SHALL 对每个目标再次校验，SHALL NOT 仅依赖扫描期快照。`age-sweep` SHALL 仅用于用户域。

#### Scenario: 子文件活跃则保留
- **WHEN** 目录自身时间陈旧但子树内存在近期写入
- **THEN** 系统 SHALL 保留该目录

#### Scenario: 删除前复验
- **WHEN** 扫描后、删除前目标被重新写入
- **THEN** 系统 SHALL 在删除时刻复验并保留该目标

### Requirement: 系统域禁裸删、提权降级与高风险默认

系统域条目 SHALL 只允许 `official-cmd` 或 `special` 机制，SHALL NOT 以 `age-sweep` 裸删系统目录。无提权时，需提权条目 SHALL 降级为只报告并记录原因。风险档为 `high` 的条目默认 SHALL 只建议，需显式开启后才执行。

#### Scenario: 无提权降级
- **WHEN** 需提权条目在无管理员权限下运行
- **THEN** 系统 SHALL 只报告该条目，SHALL NOT 执行

#### Scenario: 高风险默认不执行
- **WHEN** 条目风险档为 `high` 且声明未显式开启
- **THEN** 系统 SHALL 只报告建议，SHALL NOT 执行

#### Scenario: 系统域裸删被拒
- **WHEN** 系统域条目声明 `age-sweep`
- **THEN** 系统 SHALL 拒绝该条目并记录

### Requirement: deny-list 地板与单目标失败容错

deny-list 命中的目标 SHALL 无论是否在 catalog 内都被跳过。因占用 / 锁 / 权限导致的单目标失败 SHALL 记账后继续处理其余目标，SHALL NOT 中止整轮。

#### Scenario: deny-list 强制跳过
- **WHEN** 目标命中 deny-list
- **THEN** 系统 SHALL 跳过并记录，不执行删除或迁移

#### Scenario: 单目标失败继续
- **WHEN** 某个目标因被占用而失败
- **THEN** 系统 SHALL 记录失败并继续处理其余目标

### Requirement: 迁移三段式

迁移 SHALL 按「预检 → 执行 → 对账」三段执行。预检 SHALL 确认目标卷可用空间不低于源字节数的 1.1 倍、目标路径不在源子树内、源无进程占用；任一条件不满足 SHALL 只报告并不执行。

#### Scenario: 空间不足只报告
- **WHEN** 目标卷可用空间低于源字节数的 1.1 倍
- **THEN** 系统 SHALL 只报告该条目，SHALL NOT 执行搬移

#### Scenario: 源被占用只报告
- **WHEN** 源路径存在进程占用
- **THEN** 系统 SHALL 只报告并记录占用原因，SHALL NOT 执行搬移

#### Scenario: 对账通过
- **WHEN** 搬移完成
- **THEN** 系统 SHALL 校验目标字节数与源一致、原路径可达，并在报告中记录重定向类型

### Requirement: 迁移回滚与系统目录禁区

对账失败时，系统 SHALL 回滚该目标（移除重定向并搬回原位置）并记录回滚结果。系统目录 SHALL NOT 迁移。

#### Scenario: 对账失败回滚
- **WHEN** 迁移后原路径不可达或字节数不一致
- **THEN** 系统 SHALL 回滚该目标并记录「已回滚」

#### Scenario: 系统目录被拒
- **WHEN** 条目目标位于系统目录（如 `Windows`、`WinSxS`、`System32`、`Windows\Installer`、驱动存储）
- **THEN** 系统 SHALL 拒绝该条目并记录，SHALL NOT 执行任何搬移

### Requirement: 证据化运行

每次运行 SHALL 产出机器可读结果（JSON）与人读报告（Markdown）。报告 SHALL 按动作给出对应分节：`clean` 为删除 / 保留 / 跳过 / 失败，`migrate` 为已迁移 / 保留 / 跳过 / 回滚 / 失败；每节 SHALL 带原因与量值。报告 SHALL 以显式路径提交入库。

#### Scenario: 报告落盘并提交
- **WHEN** 一轮运行结束（含只读档）
- **THEN** 系统 SHALL 写入 JSON 结果与 Markdown 报告并提交入库

#### Scenario: 失败留痕
- **WHEN** 某目标执行失败
- **THEN** 报告 SHALL 记录该失败及原因

### Requirement: 自进化建议回路

每次运行 SHALL 追加机读账本并生成建议箱；账本每行 SHALL 标注动作类型。建议 SHALL 覆盖未知大头、回涨、频繁跳过、零收益、阈值漂移五类信号，每条 SHALL 携带证据（出现次数 / 累计字节 / 最后出现）；「回涨」SHALL 同时覆盖迁移后原路径重新增长。声明册 SHALL 只由人改写；执行动作 SHALL NOT 读取建议箱作为依据。

#### Scenario: 未知大头只建议
- **WHEN** 发现不在声明边界内的大目录
- **THEN** 系统 SHALL 写入建议并 SHALL NOT 删除或迁移

#### Scenario: 迁移后回涨被识别
- **WHEN** 某目标迁移后原路径重新增长
- **THEN** 建议箱 SHALL 产出「回涨」信号并携带证据

#### Scenario: 建议不参与执行
- **WHEN** 执行清理或迁移
- **THEN** 系统 SHALL 仅依据声明边界与机制门，SHALL NOT 依据建议箱

### Requirement: 参数解析链与档位

参数 SHALL 按「本次输入 > 机器声明（`.opencode/andops.yaml`）> 内置兜底」解析。`profile` SHALL 支持 `apply`（默认）与 `report-only`；`report-only` SHALL 只观测与报告，SHALL NOT 执行删除或搬移。

#### Scenario: 默认 apply
- **WHEN** 未指定 profile
- **THEN** 系统 SHALL 以 apply 执行

#### Scenario: report-only 不执行
- **WHEN** profile 为 report-only
- **THEN** 系统 SHALL 只观测与报告，SHALL NOT 执行任何删除或搬移

#### Scenario: 声明覆盖兜底
- **WHEN** 机器声明提供年龄门天数
- **THEN** 系统 SHALL 使用声明值而非兜底值

### Requirement: agent 独跑准则

能力 SHALL 仅依赖 PowerShell 收件箱组件运行，SHALL NOT 依赖 GUI 交互；SHALL 输出机器可读结果；SHALL 幂等可重入；SKILL.md 的 description SHALL 自描述触发与反触发边界。

#### Scenario: 无 GUI 依赖
- **WHEN** 在无图形交互的环境运行
- **THEN** 系统 SHALL 完成观测与执行（需提权条目按权限状态降级）

#### Scenario: 幂等重入
- **WHEN** 连续两次以同一动作运行
- **THEN** 第二次 SHALL 安全完成且不产生错误状态

### Requirement: 平台适配契约

机制语义 SHALL 与 OS 无关；catalog SHALL 按 OS 分表；新增 OS SHALL 仅通过「适配器 + 对应 catalog」接入，SHALL NOT 改变机制语义。

#### Scenario: Windows 选表
- **WHEN** 在 Windows 运行
- **THEN** 系统 SHALL 使用 win 的 catalog 与 win 适配器

#### Scenario: 新 OS 接入不改机制
- **WHEN** 新增 darwin / linux 支持
- **THEN** 系统 SHALL 只新增适配器与 catalog，机制语义保持不变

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
