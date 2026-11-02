# Spec Delta

## Purpose

为本地执行主机提供 agent 可独跑的磁盘空间与布局治理能力：以声明式 catalog 为唯一边界，安全执行清理与迁移两类动作，并以证据化运行与建议回路持续演进。

## ADDED Requirements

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
