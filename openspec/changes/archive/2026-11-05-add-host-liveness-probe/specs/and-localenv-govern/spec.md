# Spec Delta

## ADDED Requirements

### Requirement: 存活探针是观测通道，不产生清理候选

存活探针 SHALL 只在扫描阶段产出观测结论，SHALL NOT 产生清理候选、SHALL NOT 进入清理执行器。探针的引入 SHALL NOT 改变动作边界——动作边界仍为「当前 OS catalog ∪ 机器声明」，[禁止] 因探针判定为 `orphan` 而删除或搬移边界外对象。

#### Scenario: 孤儿候选不进入执行链

- **WHEN** 探针判定某目录为 `orphan`
- **THEN** 该目录 SHALL 只出现在报告的「孤儿候选」节与建议箱中，SHALL NOT 出现在清理候选列表里

#### Scenario: 动作边界不因探针而扩大

- **WHEN** 探针发现了一个不在 catalog 也不在机器声明中的 `orphan` 目录
- **THEN** 系统 SHALL NOT 对该目录执行任何删除或搬移，即使人已确认该目录无主

---

### Requirement: 三态判定与信号取或

探针 SHALL 对每个被扫描目录判定 `alive` / `orphan` / `undetermined` 三态之一。判活信号 SHALL 为八路：进程表、PATH 可执行、npm 全局包、注册表 Uninstall、用户级安装目录、UserAssist、MuiCache、AppSwitched。任一路命中 SHALL 判 `alive`；八路全部无命中时 SHALL 进入置信度分档，SHALL NOT 直接判 `orphan`。

#### Scenario: 单路命中即判活

- **WHEN** 某目录对应的应用只有进程在运行，而其余七路信号均无命中
- **THEN** 该目录 SHALL 判为 `alive`

#### Scenario: 仅注册表命中亦判活

- **WHEN** 某目录对应的应用未运行、不在 PATH、也无 npm 包，但注册表 Uninstall 存在其登记
- **THEN** 该目录 SHALL 判为 `alive`

#### Scenario: 八路全空不等于孤儿

- **WHEN** 八路信号全部无命中，但目录内不存在任何已知分发器 marker
- **THEN** 该目录 SHALL 记 `undetermined`，SHALL NOT 记 `orphan`

---

### Requirement: 探针失败降级为 undetermined

任一信号探针自身失败（权限不足、注册表 32/64 位重定向、非标准安装路径、命令不可用）SHALL 使该目录结论降级为 `undetermined`，SHALL NOT 判 `orphan`。失败 SHALL 与「无命中」区分记录，报告 SHALL 给出失败的路由与原因。

#### Scenario: 信号不可用导致降级

- **WHEN** 进程表采集因权限不足失败，而其余七路均无命中
- **THEN** 该目录 SHALL 记 `undetermined`，SHALL NOT 记 `orphan`

#### Scenario: 失败与无命中分别记账

- **WHEN** 某目录的八路信号中三路失败、五路无命中
- **THEN** 报告 SHALL 同时给出失败路数与其路由，SHALL NOT 把失败计入「无命中」

#### Scenario: 探针失败不中止整轮

- **WHEN** 某一路信号整体不可用
- **THEN** 系统 SHALL 记录该路失败并继续处理其余目录与信号，SHALL NOT 中止整轮

---

### Requirement: A 档精确签名判定孤儿

A 档 `orphan` SHALL 同时满足两个条件：目录内存在**已知分发器 marker**，且八路信号全部无命中且无一失败。marker SHALL 为可枚举的白名单条目，SHALL NOT 用「内容看起来像配置」之类的推断替代。B 档（无 marker 且八路全无命中）在本版本 SHALL 停留在 `undetermined`。

#### Scenario: 分发器空壳判为孤儿

- **WHEN** 目录内存在 teamai 写入的 hooks 标记或 arkcli 写入的托管清单，且八路信号全部无命中
- **THEN** 该目录 SHALL 判为 `orphan`，并在报告中给出命中 marker 的出处

#### Scenario: 有 marker 但有安装证据

- **WHEN** 目录内存在分发器 marker，但注册表或 PATH 命中同一应用
- **THEN** 该目录 SHALL 判为 `alive`，SHALL NOT 判为 `orphan`

#### Scenario: 无 marker 的死目录不升级

- **WHEN** 目录内无任何已知 marker，八路信号全部无命中
- **THEN** 该目录 SHALL 记 `undetermined`，SHALL NOT 出现在「孤儿候选」节

---

### Requirement: 扫描面与深度

探针扫描面 SHALL 为四个用户容器：`%USERPROFILE%`、`%LOCALAPPDATA%`、`%APPDATA%`、`%PROGRAMDATA%`。depth 1 SHALL 常开；depth 2 SHALL 由参数控制且默认关闭。扫描 SHALL 为目录级遍历，SHALL NOT 在主路径上做文件级递归。

#### Scenario: 默认只扫一层

- **WHEN** 未显式声明深度
- **THEN** 探针 SHALL 只判定四容器的直接子目录，SHALL NOT 下探至第二层

#### Scenario: 深层开启后覆盖 vendor/app 形态

- **WHEN** 深度参数设为 2
- **THEN** 探针 SHALL 同时判定第二层目录，并以目录级遍历完成，SHALL NOT 逐文件递归

#### Scenario: 目录级遍历不读文件内容

- **WHEN** 探针对某目录做存活判定
- **THEN** 它 SHALL 只读取目录项与全局信号，SHALL NOT 遍历该目录下的文件

---

### Requirement: 体积懒加载与全局预算

探针 SHALL NOT 在判定阶段结算目录体积。体积 SHALL 只对判为 `orphan` 的目录结算，并受一个**全局**预算参数约束，SHALL NOT 复用「每目标」语义的 `subtree_seconds`。预算耗尽时 SHALL 记「未结算」并继续，SHALL NOT 中止整轮。

#### Scenario: 非孤儿不结算体积

- **WHEN** 某目录判为 `alive` 或 `undetermined`
- **THEN** 系统 SHALL NOT 为其结算体积

#### Scenario: 预算耗尽如实记账

- **WHEN** 孤儿体积结算触达全局预算上限而仍有孤儿未结算
- **THEN** 未结算项 SHALL 记「未在预算内结算」，且本轮 SHALL 正常结束

---

### Requirement: 报告与建议箱承载

报告 SHALL 新增「孤儿候选」独立小节，列出路径、三态、八路信号逐路结果、命中 marker 出处与体积（或未结算）。建议箱 SHALL 新增一类孤儿信号，且该类 SHALL 只供人复核，SHALL NOT 参与执行。孤儿条目 SHALL NOT 占用既有未知发现的条数上限。

#### Scenario: 报告可复核

- **WHEN** 某轮存在 `orphan` 目录
- **THEN** 报告 SHALL 逐条给出八路信号的结果与 marker 出处，使人无需重跑即可判断

#### Scenario: 建议箱不驱动执行

- **WHEN** 建议箱中存在孤儿条目
- **THEN** 任意一轮 clean / migrate / scan SHALL NOT 读取该条目作为动作输入

#### Scenario: 孤儿不挤占未知发现配额

- **WHEN** 某轮同时存在未知发现与孤儿候选
- **THEN** 二者的条数上限 SHALL 分别计算，SHALL NOT 相互挤占

---

### Requirement: 探针与未知发现的判据边界

探针 SHALL NOT 复用未知发现的判据。未知发现的判据是「不在已声明目标下且体积达阈值」，超限即丢弃；探针的判据是「八路信号与 marker 的存活判定」，超限 SHALL 保留并标 `undetermined`。两者 SHALL 各自独立成节，SHALL NOT 互相覆盖或合并计数。

#### Scenario: 同一目录可同时出现于两节

- **WHEN** 某目录既不在已声明目标下、体积又达未知阈值，且被判为 `orphan`
- **THEN** 它 SHALL 在两节各自出现并各自标注，SHALL NOT 被去重掉其中一处

#### Scenario: 超限语义相反

- **WHEN** 探针因遍历上限未能得出结论
- **THEN** 该项 SHALL 保留为 `undetermined` 并出现在报告里；同样情形下未知发现 SHALL 按既有规则丢弃
