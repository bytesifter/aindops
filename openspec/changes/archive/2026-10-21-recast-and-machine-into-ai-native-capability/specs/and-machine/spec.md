# Spec Delta

## MODIFIED Requirements

### Requirement: 机器域 skill 采用声明

本项目采用 `and-machine` skill，其能力形态为**能力单元 + 观测 + 执行 + 不变量地板**，判断交 AI（依 skill 内部基础定义与安全地板）。机器域能力覆盖——**能力单元**（供给 / 修复 / 回收均表达为带前置条件的能力单元）、**观测**（只读）、**执行**（机制闭集 + 护栏）、**判断**。机器域 SHALL NOT 生产或清理应用制品；执行 SHALL 仅清机器自证对象。执行上下文门禁与行为标准的唯一权威为 skill 内部 `references/`（随 skill 分发），本 spec SHALL NOT 复述行为正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用机器域能力
- **THEN** 本 spec 存在且声明采用 `and-machine` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更（不改变采用声明的范围枚举）
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

#### Scenario: 机器不生产应用基础镜像

- **WHEN** 机器域供给（能力单元 `ensure-*`）执行
- **THEN** skill SHALL NOT 拉取 / seed 任何应用构建基础镜像，SHALL NOT 写应用镜像源域到本地 registry 的 mirror 映射

#### Scenario: 机器不选择性删应用镜像

- **WHEN** 机器域回收执行
- **THEN** 执行（`act`）SHALL 仅清机器自证对象，SHALL NOT 按命名空间判据删除应用镜像

#### Scenario: 采用声明含分析层与新增回收档

- **WHEN** 查看本项目是否采用机器域观测/回收能力及其形态
- **THEN** 本 spec SHALL 声明"观测（只读）"与"能力单元（带前置条件、由 AI 规划）"行为，且回收 SHALL 声明为**机制闭集 + 护栏**

### Requirement: 机器域只读分析层

`and-machine` SHALL 提供只读观测能力：以机器**写地点全集**为锚（静态根 + **服务自证根**，含 `systemd`），采**关系图**（服务↔数据 / 镜像↔pod / 路径↔持有者 / 来源线索）而非固定类型清单；对每个对象判定「域（机器 / 应用 / git）→ 归属 → 可逆性」并产出候选（机器域候选 + 非机器域只读清单）。观测 SHALL NOT 发起任何写动作；非机器域对象 SHALL 只进只读清单并经线下报告交人；**未归类**对象 SHALL 停下报告，[禁止] 臆断。

#### Scenario: 分析只读

- **WHEN** 执行机器域观测
- **THEN** skill SHALL NOT 对目标机发起任何写动作

#### Scenario: 以写地点为锚穷举

- **WHEN** 观测目标机的可清理对象
- **THEN** skill SHALL 覆盖静态根与**服务自证根**（含 `systemd` 对应的系统日志），SHALL NOT 只依赖固定的对象类型枚举

#### Scenario: 应用域只读

- **WHEN** 观测命中应用对象（应用镜像 tag / 应用 ns / 应用源码 / pod 日志）或 git 对象（目标机 base clone / worktree）
- **THEN** skill SHALL 将其列入只读清单并经线下报告交人，SHALL NOT 清理

#### Scenario: 未归类停下

- **WHEN** 某对象无法判定域
- **THEN** skill SHALL 停下报告，SHALL NOT 臆断

### Requirement: 机器自建中间物与构建缓存回收

`and-machine` 的机器域回收 SHALL 以**机制闭集 + 护栏**表达：机制为 `fs` / `service` / `package` / `runtime` / `cluster` / `git`；每个动作 SHALL 经护栏校验（单一归属 / 可逆性 / 组件数据路由 / 确认 / 入口 / 留痕）。组件独占数据的回收 SHALL 经组件语义操作完成，[禁止] 直接删除底层数据目录。回收 SHALL 为显式、用户输入驱动，破坏性动作 SHALL 显式确认；SHALL NOT 触及机器运行态基线（套件供给的 ns / 沙箱镜像）。

#### Scenario: 回收机器自建中间物

- **WHEN** 用户显式请求回收机器域对象
- **THEN** skill SHALL 以机制闭集执行动作，且每个动作 SHALL 通过护栏校验；命中他人所属对象 SHALL 拒绝

#### Scenario: 构建缓存经组件原语回收

- **WHEN** 回收目标是组件独占数据（如构建缓存 / 系统日志）
- **THEN** skill SHALL 经组件语义操作执行，SHALL NOT 直接删除其底层数据目录

#### Scenario: 不碰运行态基线

- **WHEN** 任一回收动作执行
- **THEN** skill SHALL NOT 回收套件供给的命名空间 / 沙箱镜像等运行态基线对象

#### Scenario: 显式且确认

- **WHEN** 无用户显式触发
- **THEN** skill SHALL NOT 执行机器域回收动作

## ADDED Requirements

### Requirement: 机器域不变量地板

`and-machine` SHALL 将机器域不变量写死并配确定性校验：**单一归属**（只写机器域对象，[禁止] 触碰应用 / git / 他人对象）、**不可逆动作交人**（失败即停，[禁止] `--force`）、**组件独占数据禁直删**、**执行入口仅 andops**、**决定留痕**（每个判断与动作写入报告）。组件独占数据的**保护集合** SHALL 由机器自证推导（如 `systemctl show … StateDirectory/DataDirectory`）叠加声明面，[禁止] 仅靠人工枚举维护。

#### Scenario: 单一归属

- **WHEN** 某动作的目标属应用域或 git 域
- **THEN** 护栏 SHALL 拒绝该动作，skill SHALL 只报告并交接

#### Scenario: 不可逆动作不自动执行

- **WHEN** 某动作被判定为不可逆
- **THEN** skill SHALL 停下并交人，SHALL NOT 自动执行，SHALL NOT 以 `--force` 绕过

#### Scenario: 保护集合由机器自证推导

- **WHEN** 判定某路径是否为组件独占数据
- **THEN** skill SHALL 以机器自证（服务元数据的目录声明）叠加声明面推导，SHALL NOT 仅依赖人工维护的固定清单

#### Scenario: 决定留痕

- **WHEN** 任一判断或动作发生（含失败）
- **THEN** skill SHALL 将其写入报告（对象 / 归属 / 可逆性 / 机制 / 依据 / 结果）

### Requirement: 能力单元与偏序规划

`and-machine` SHALL 把供给 / 修复 / 回收表达为**能力单元**（`ensure-*` / `reclaim-*`），每个带**前置条件**与**幂等**语义（已满足即 no-op）；执行顺序 SHALL 由 AI 依前置条件作拓扑排序（**偏序**），[禁止] 固化为全序 workflow。[必须] 供给与修复合并为同一能力集。

#### Scenario: 幂等

- **WHEN** 同一能力单元重复执行且已达目标状态
- **THEN** 该单元 SHALL no-op 并报告已满足

#### Scenario: 偏序而非全序

- **WHEN** 规划一组能力单元的执行
- **THEN** 顺序 SHALL 由前置条件（依赖边）决定，无依赖约束的单元顺序 SHALL NOT 被固化

#### Scenario: 供给与修复合并

- **WHEN** 执行机器供给或修复
- **THEN** 二者 SHALL 以同一能力集表达，修复 SHALL 为按前置条件重新规划供给

### Requirement: 系统日志容量策略自管理

`and-machine` 的供给 SHALL 为**无界增长对象**（构建缓存 / 系统日志）写入容量策略使其自管理收敛；系统日志 SHALL 写入 `journald` 容量上限。策略应用 [必须] 幂等。系统日志回收 SHALL 经组件语义操作（如 `journalctl --vacuum-*`），[禁止] 直删底层目录；`/var/log/pods` 与 `/var/log/containers` 属应用域，SHALL NOT 由机器域回收。

#### Scenario: 供给写入系统日志容量上限

- **WHEN** 机器域供给执行
- **THEN** skill SHALL 写入 `journald` 容量上限，使系统日志无需人工即可收敛

#### Scenario: 系统日志经组件原语回收

- **WHEN** 用户显式请求回收系统日志
- **THEN** skill SHALL 经 `journalctl --vacuum-*` 等组件原语执行，SHALL NOT 直删 `/var/log/journal`

#### Scenario: 应用域日志不回收

- **WHEN** 观测命中 `/var/log/pods` 或 `/var/log/containers`
- **THEN** skill SHALL 将其列为应用域只读，SHALL NOT 回收
