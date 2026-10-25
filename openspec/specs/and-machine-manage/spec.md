# and-machine-manage Specification

## Purpose
本项目采用 `and-machine-manage` skill（公共层机器域能力）：为**被多项目共享的测试机**提供机器域供给 / 修复 / 回收。其行为标准唯一权威为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

对齐版本: 0.7.0

## Requirements

### Requirement: 机器域 skill 采用声明

本项目采用 `and-machine-manage` skill，覆盖四类行为——**供给**（运行时 + registry + **人面向浏览器表面（本地 registry UI）** / k8s 集群 / 集群验证 / 监控 / buildkit / **共享测试 runner 镜像** / 部署密钥 age）、**修复**（制品归位补齐 / 集群重建 / 自启保证 / 就绪判定）、**回收**（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收 / **机器自建中间物回收** / **构建缓存回收**）、**分析**（只读：以机器写地点为锚判定可清理候选）。机器域 SHALL NOT 生产或清理应用制品：供给 SHALL NOT seed 应用构建基础镜像（基础镜像归应用侧预热）；`制品销毁` SHALL 仅清机器自证制品缓存（二进制缓存 / 悬空镜像），SHALL NOT 以命名空间启发式选择性删除应用镜像。执行上下文门禁与行为标准的唯一权威为 skill 内部 `references/`（随 skill 分发），本 spec SHALL NOT 复述行为正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用机器域能力
- **THEN** 本 spec 存在且声明采用 `and-machine-manage` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更（不改变采用声明的范围枚举）
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

#### Scenario: 机器不生产应用基础镜像

- **WHEN** 机器域供给（`provision`）执行
- **THEN** skill SHALL NOT 拉取 / seed 任何应用构建基础镜像，SHALL NOT 写应用镜像源域到本地 registry 的 mirror 映射

#### Scenario: 机器不选择性删应用镜像

- **WHEN** 机器域回收（`reclaim`）执行
- **THEN** 制品销毁 SHALL 仅清机器自证对象（二进制缓存 / 无 tag 的悬空镜像），SHALL NOT 按命名空间判据删除应用镜像

#### Scenario: 采用声明含分析层与新增回收档

- **WHEN** 查看本项目是否采用机器域分析能力与扩充后的回收范围
- **THEN** 本 spec SHALL 声明"分析"（只读、以写地点为锚）行为，且回收枚举 SHALL 含**机器自建中间物回收**与**构建缓存回收**两项

#### Scenario: 采用声明含人面向浏览器表面

- **WHEN** 查看机器域供给面向**人**的对外面枚举
- **THEN** 枚举 SHALL 含**人面向浏览器表面**（本地 registry UI），且该面 SHALL 与「监控」同档——受机器声明开关、能力单元与就绪判定共同治理，SHALL NOT 以未声明表面存在

#### Scenario: 采用声明含共享测试 runner 镜像

- **WHEN** 查看机器域供给的能力枚举
- **THEN** 枚举 SHALL 含**共享测试 runner 镜像**（python / node 栈，测试基础设施平台件），SHALL NOT 与"应用构建基础镜像归应用侧预热"的边界混淆

### Requirement: 仅本仓使用

`and-machine-manage` SHALL 仅在 AndOps 仓库安装 / 使用。`and init` / `and update` SHALL NOT 将其分发到其他项目；其他项目即使此前已被安装该 skill，SHALL NOT 可用。

#### Scenario: 非本仓不可用

- **WHEN** 在非 AndOps 的项目中执行 `and init` / `and update`
- **THEN** 目标项目 `.opencode/` 下 SHALL NOT 出现 `and-machine-manage`（command 与 skill 副本）

#### Scenario: 源仓库内可用

- **WHEN** 在 AndOps 仓库内使用
- **THEN** `and-machine-manage` SHALL 可用

### Requirement: 显式回收（用户输入驱动）

机器域回收动作（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收）SHALL 为**用户输入驱动的显式动作**，SHALL NOT 由 skill 自动触发。

#### Scenario: 不自动化

- **WHEN** 无用户显式触发回收
- **THEN** skill SHALL NOT 执行任何机器域回收动作

#### Scenario: 显式触发才回收

- **WHEN** 用户显式要求回收某对象
- **THEN** skill SHALL 按行为标准执行对应回收并报告结果

### Requirement: 孤儿回收口径为「无主」
孤儿回收 SHALL 以**无主**为口径：回收无对应分支 / 项目锚点的残留对象（PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。对应分支仍存在的对象归**分支生命周期回收**，SHALL NOT 被作为孤儿回收。命名空间（ns）SHALL NOT 进入机器域孤儿回收口径：机器域 SHALL NOT 提供逐个删除 ns 的机制动作，对现存 ns 的选择性删除请求 SHALL 一律拒绝并给出「ns 非机器域（归应用 runtime 域）」原因；集群 reset 与机器退役的非选择性清空不受此限。

#### Scenario: 无主残留被识别

- **WHEN** Machine 上存在无对应分支的目标机对象（PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）
- **THEN** skill SHALL 将其识别为孤儿并列入回收清单

#### Scenario: 有主对象不误收

- **WHEN** 某对象对应分支仍存在
- **THEN** skill SHALL NOT 将其作为孤儿回收

#### Scenario: ns 不在机器域孤儿回收口径内

- **WHEN** 对任意现存 ns 发起机器域选择性删除
- **THEN** 机制闭集中不存在可表达该请求的机制动作，守卫拒绝并说明 ns 归应用 runtime 域、机器域对环境层只读

#### Scenario: 非选择性清空不受限

- **WHEN** 执行集群 reset（`kubeadm reset`）或机器退役
- **THEN** 整机清空按机器生命周期档执行，不逐对象判主，项目派生对象随机器消亡

### Requirement: 机器域只读分析层

`and-machine-manage` SHALL 提供只读分析能力：以机器**写地点全集**为锚（静态根与服务自证根），对对象判定「域（机器 / 应用 / git）→ 类型 → 建议原语」，产出候选清单（机器域候选 + 应用域只读清单）。分析 SHALL NOT 发起任何写动作；应用域 / 目标机 git / 机器基线 SHALL 只进只读清单，交付走线下报告 + 人。

#### Scenario: 分析只读

- **WHEN** 执行机器域分析
- **THEN** skill SHALL NOT 对目标机发起任何写动作

#### Scenario: 以写地点为锚穷举

- **WHEN** 分析目标机的可清理对象
- **THEN** skill SHALL 以写地点全集为锚，SHALL 覆盖机器自建暂存 / 历史 prep / 构建缓存等非运行态对象，SHALL NOT 只依赖固定的对象类型枚举

#### Scenario: 应用域只读

- **WHEN** 分析命中应用对象（应用镜像 tag / 应用 ns / 应用宿主数据 / 应用源码）
- **THEN** skill SHALL 将其列入只读清单并经线下报告交人，SHALL NOT 清理

#### Scenario: 未归类停下

- **WHEN** 某对象无法判定域
- **THEN** skill SHALL 停下报告，SHALL NOT 臆断

### Requirement: 机器自建中间物与构建缓存回收

`and-machine-manage` SHALL 提供回收档覆盖机器**自建**对象：**机器自建中间物**（provision 暂存 / 历史 prep 等一次性对象，白名单路径）与**构建缓存**。构建缓存回收 SHALL 经组件语义操作完成，[禁止] 绕过组件直删底层数据目录。两档 SHALL 为显式、用户输入驱动，破坏性动作 SHALL 显式确认；SHALL NOT 触及机器运行态基线（套件供给的 ns / 沙箱镜像）。

#### Scenario: 回收机器自建中间物

- **WHEN** 用户显式请求回收机器自建中间物
- **THEN** skill SHALL 只清白名单内的机器自建暂存 / prep 路径，SHALL NOT 触碰白名单外路径

#### Scenario: 构建缓存经组件原语回收

- **WHEN** 用户显式请求回收构建缓存
- **THEN** skill SHALL 经构建组件的垃圾回收接口执行，SHALL NOT 直接删除其底层数据目录

#### Scenario: 不碰运行态基线

- **WHEN** 上述任一回收档执行
- **THEN** skill SHALL NOT 回收套件供给的命名空间 / 沙箱镜像等运行态基线对象

#### Scenario: 显式且确认

- **WHEN** 无用户显式触发
- **THEN** skill SHALL NOT 执行上述回收动作

### Requirement: buildkit GC 策略自管理

`and-machine-manage` 的供给（`provision`）SHALL 为构建组件写入 GC 策略（用量上限与保留龄期），使构建缓存自管理收敛；策略值以机器声明面为准，**缺省值 SHALL 取自 `norms/agents-defaults.yaml` 的 `machine` 段**（本 requirement 不再内联具体数值）。策略的应用 [必须] 幂等。

#### Scenario: 供给写入 GC 策略

- **WHEN** 机器域供给（`provision`）执行
- **THEN** skill SHALL 写入构建组件的 GC 策略（上限 / 龄期），使其无需人工即可收敛缓存占用

#### Scenario: 就绪判定不改配置

- **WHEN** 机器域就绪判定（`check`）执行
- **THEN** skill SHALL 只判定与提示，SHALL NOT 修改 GC 策略配置

#### Scenario: 缺省值来自规范默认值

- **WHEN** 机器声明面未声明 GC 策略（上限 / 龄期），且执行机器域供给
- **THEN** skill SHALL 以 `norms/agents-defaults.yaml` 的 `machine` 段为准写入策略，SHALL NOT 依赖本 spec 或其他位置内联的数值

#### Scenario: 机器声明面覆盖默认值

- **WHEN** 机器声明面声明了 GC 策略（上限 / 龄期）
- **THEN** skill SHALL 以该声明为准写入，覆盖规范默认值

### Requirement: 运行期镜像本地化供给

`and-machine-manage` 供给的目标机 SHALL 以**本地 registry** 为**运行期镜像**的唯一来源：机器 / 集群组件镜像 [必须] 预置于本地 registry。机器镜像的**本地名** SHALL 为 `<REGISTRY>/<规范路径>`——把镜像规范引用的源域换成 `<REGISTRY>`、其余路径不变（[禁止] 再以 `REGISTRY_REPO` 作前缀）。机器域 SHALL NOT 依赖 `REGISTRY_REPO`（该机器键退役）。

#### Scenario: 机器镜像本地命名

- **WHEN** 目标机 seed k8s 组件 / 校验镜像
- **THEN** 其本地名为 `<REGISTRY>/<规范路径>`（如 `<REGISTRY>/pause` / `<REGISTRY>/calico/cni`），不再带 `REGISTRY_REPO` 前缀

#### Scenario: 运行期零公网

- **WHEN** 初始化完成后于受限网络创建 pod
- **THEN** 控制面 / CNI / ingress 镜像均可从本地 registry 拉取成功，SHALL NOT 访问公网镜像源

### Requirement: CRI 沙箱镜像本地化

`and-machine-manage` 供给的目标机 SHALL 使 **CRI 沙箱镜像**（containerd `sandbox_image`）指向**本地 registry**，与其余运行期镜像同源；[禁止] 令其默认指向公网镜像源（如 `registry.k8s.io/pause`）。

#### Scenario: 沙箱镜像指向本地

- **WHEN** 目标机供给完成、任一 pod 启动
- **THEN** CRI 直接从本地 registry 拉取沙箱镜像，SHALL NOT 访问公网镜像源

#### Scenario: 本地已有副本即命中

- **WHEN** 目标机已 seed 沙箱镜像但配置未指向本地
- **THEN** 供给 [必须] 使配置指向本地，避免运行期去公网现拉

### Requirement: 构建期镜像本地化供给（buildkit）

`and-machine-manage` 供给的目标机 SHALL 使**构建期** `image pull`（`nerdctl build` 由 buildkitd 解析 `FROM`）同源于**本地 registry**：`buildkitd` 配置 [必须] 声明自建 registry（`<REGISTRY>`）为 **plain HTTP**（`[registry."<REGISTRY>"] http = true`），否则构建期按 HTTPS 解析失败。buildkit SHALL NOT 依赖 containerd 的 `certs.d`（无 `configPath`），[必须] 在 `buildkitd.toml` 自行重申。

#### Scenario: 构建期从本地 registry 拉 base

- **WHEN** 目标机构建 `FROM <REGISTRY>/…` 的镜像
- **THEN** buildkitd 以 HTTP 从本地 registry 解析并拉取，SHALL NOT 按 HTTPS 失败 / SHALL NOT 去公网

#### Scenario: buildkit 与 containerd 各自配置

- **WHEN** 检查 `buildkitd.toml`
- **THEN** 含 `<REGISTRY>` 的 registry 段（`http = true`），与 containerd 的 `certs.d` 各自维护、同源于机器镜像源

### Requirement: 外部入口基域名的泛解析供给

供给 SHALL 在目标机生成外部入口的泛解析配置：`*.<基域名>` -> 本机地址，使该机全部项目与分支的环境名（`host = <ns>.<基域名>`）在配置层可按名寻址，且新增分支 / 项目不改配置。基域名 SHALL 为**由 `HOST` 派生的地址型值**（`<HOST>.nip.io`）；[禁止] 作为独立键在机器声明面声明，[禁止] 由项目声明面（`deploy/envs/`）提供。保障边界止于**配置就位**：解析服务运行态与解析结果降为 advisory。

#### Scenario: 泛解析覆盖该机全部环境名

- **WHEN** 目标机已供给
- **THEN** 解析配置 SHALL 含 `*.<基域名>` -> 本机地址，任取该机一个环境名 `<ns>.<基域名>` 均无需逐条记录
- **AND** 新增分支 / 项目不改变解析配置

#### Scenario: 基域名缺声明即报告

- **WHEN** 机器声明面缺 `HOST`（基域名由 `HOST` 派生，无 `HOST` 即无法派生）
- **THEN** 供给与就绪判定 [必须] 报告缺失
- **AND** [禁止] 回落到项目声明面值或内置默认值

#### Scenario: 禁止另行声明基域名

- **WHEN** 机器声明面出现独立键 `BASE_DOMAIN`
- **THEN** 供给与就绪判定 SHALL 报告该键已退役（基域名由 `HOST` 派生）
- **AND** [禁止] 采用该声明值覆盖派生结果

#### Scenario: 供给幂等

- **WHEN** 对同一目标机重复执行供给
- **THEN** 解析配置不重复、不覆盖既有无关记录
- **AND** 就绪判定仍通过（以配置内容一致为准）

#### Scenario: 供给只写机器域

- **WHEN** 供给执行
- **THEN** 只写机器域对象
- **AND** [禁止] 写项目声明面（`deploy/envs/`）或应用运行态对象

#### Scenario: 解析结果属基础设施

- **WHEN** 解析配置已就位，但客户机所在网络无法解析或不可达
- **THEN** 机器供给与就绪判定 SHALL 仍以「配置就位」通过
- **AND** 解析探测结果 SHALL 仅作 advisory 输出，SHALL NOT 改变就绪结论

#### Scenario: 验收以配置内容为准

- **WHEN** 校验泛解析供给
- **THEN** 判据 SHALL 是配置内容一致（`*.<基域名>` -> 本机地址）
- **AND** 服务运行态与 `getent` / `dig` 解析结果 SHALL 仅作 advisory，SHALL NOT 改变就绪结论

### Requirement: 机器寻址清单与派生一致性

供给 SHALL 在目标机固定路径发布**机器寻址清单**（含 `host` 与由 `HOST` 派生的 `base_domain`），作为机器对自身已供给配置的只读观测；[禁止] 人工另填清单内容。供给与就绪判定 SHALL 校验清单存在且 `base_domain = <HOST>.nip.io`；清单缺位或与派生值不一致 SHALL 非零退出，原因 [必须] 同时给出清单值与派生值。

#### Scenario: 清单随供给发布

- **WHEN** 泛解析供给完成
- **THEN** 目标机固定路径 SHALL 存在寻址清单，`host` 等于机器面 `HOST`、`base_domain` 等于 `<HOST>.nip.io`

#### Scenario: 清单缺位 fail-closed

- **WHEN** 目标机未发布寻址清单（未重新供给）
- **THEN** 供给后的就绪判定 SHALL 非零退出并给出可操作原因
- **AND** [禁止] 降级为 advisory 或静默通过

#### Scenario: 清单与派生值不一致

- **WHEN** 清单 `base_domain` 与 `<HOST>.nip.io` 不一致
- **THEN** 就绪判定 SHALL 非零退出
- **AND** 原因 SHALL 同时含清单值与派生值

#### Scenario: 清单不得成为第二份真相

- **WHEN** 校验清单内容
- **THEN** 清单 `base_domain` SHALL 与同次供给写入的解析映射逐字一致
- **AND** 不一致 SHALL 视为供给失败，SHALL NOT 以清单为准

### Requirement: 共享测试 runner 镜像供给

`and-machine-manage` 供给 SHALL 将**共享测试 runner 镜像**（python 栈与 node 栈，含测试框架与 bash / ssh 客户端）预热进本地 registry，供各项目测试 Job 作为执行载体；本地名 SHALL 为 `<REGISTRY>/<规范路径>`。runner 镜像属**测试基础设施平台件**，SHALL NOT 构成应用制品：应用 SHALL NOT 以 runner 镜像为构建基础镜像，SHALL NOT 进入任何项目镜像清单。就绪判定 SHALL 含 runner 镜像在本地 registry 的可达性。

#### Scenario: runner 镜像预热进本地 registry

- **WHEN** 机器域供给（`provision`）执行
- **THEN** python 栈与 node 栈 runner 镜像 SHALL 可从本地 registry 拉取，SHALL NOT 访问公网镜像源

#### Scenario: 非应用制品定性

- **WHEN** 校验 runner 镜像的域归属
- **THEN** runner 镜像 SHALL NOT 出现在任何项目的构建 `FROM` 或镜像清单中，SHALL NOT 适用 ns 启发式的应用镜像删除口径

#### Scenario: 就绪判定含 runner 镜像

- **WHEN** 机器域就绪判定（`check`）执行
- **THEN** 判定 SHALL 报告 runner 镜像可达性；缺失时 SHALL 非零退出并给出可操作原因
