# and-machine-manage Specification

## Purpose
本项目采用 `and-machine-manage` skill（公共层机器域能力）：为**被多项目共享的测试机**提供机器域供给 / 修复 / 回收。其行为标准唯一权威为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 机器域 skill 采用声明

本项目采用 `and-machine-manage` skill，覆盖四类行为——**供给**（运行时 + registry + **人面向浏览器表面（本地 registry UI）** / k8s 集群 / 集群验证 / 监控 / buildkit / 部署密钥 age）、**修复**（制品归位补齐 / 集群重建 / 自启保证 / 就绪判定）、**回收**（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收 / **机器自建中间物回收** / **构建缓存回收**）、**分析**（只读：以机器写地点为锚判定可清理候选）。机器域 SHALL NOT 生产或清理应用制品：供给 SHALL NOT seed 应用构建基础镜像（基础镜像归应用侧预热）；`制品销毁` SHALL 仅清机器自证制品缓存（二进制缓存 / 悬空镜像），SHALL NOT 以命名空间启发式选择性删除应用镜像。执行上下文门禁与行为标准的唯一权威为 skill 内部 `references/`（随 skill 分发），本 spec SHALL NOT 复述行为正文。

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

孤儿回收 SHALL 以**无主**为口径：回收无对应分支 / 项目锚点的残留对象（无主 `ns` / PVC 宿主目录 / 孤儿镜像 / 孤儿目标机工作树）。对应分支仍存在的对象归**分支生命周期回收**，SHALL NOT 被作为孤儿回收。

#### Scenario: 无主残留被识别

- **WHEN** Machine 上存在无对应分支的目标机对象
- **THEN** skill SHALL 将其识别为孤儿并列入回收清单

#### Scenario: 有主对象不误收

- **WHEN** 某对象对应分支仍存在
- **THEN** skill SHALL NOT 将其作为孤儿回收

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

供给 SHALL 在目标机生成外部入口的**泛解析配置**：`*.<基域名>` -> 本机地址，使该机全部项目与分支的环境名（`host = <ns>.<基域名>`）在配置层可按名寻址，且新增分支 / 项目不改配置。基域名属**机器事实**，[必须] 由机器声明面提供、并纳入机器域默认值集中点；[禁止] 由项目声明面（`deploy/envs/`）提供。保障边界止于**配置就位**：解析服务运行态与解析结果降为 advisory；域名在具体客户机网络中是否解析、网络是否可达，属基础设施结果，不在验收范围。

#### Scenario: 泛解析覆盖该机全部环境名

- **WHEN** 目标机已供给
- **THEN** 解析配置 SHALL 含 `*.<基域名>` -> 本机地址，任取该机一个环境名 `<ns>.<基域名>` 均无需逐条记录
- **AND** 新增分支 / 项目不改变解析配置

#### Scenario: 基域名缺声明即报告

- **WHEN** 机器声明面缺「基域名」
- **THEN** 供给与就绪判定 [必须] 报告缺失
- **AND** [禁止] 回落到项目声明面值或内置默认值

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

### Requirement: 外部入口基域名的自指一致性

基域名若编码了目标机地址（以点分 IPv4 打头，如 `<HOST>.nip.io`），所编码地址 [必须] 与 `HOST` 一致。失配时，泛解析供给与就绪判定 SHALL 均非零退出，原因 [必须] 同时给出基域名与 `HOST` 两个值；[禁止] 降级为 advisory，[禁止] 静默采用其一。基域名未编码地址时本约束不生效。

#### Scenario: 地址型基域名与 HOST 一致

- **WHEN** 机器声明面 `BASE_DOMAIN=192.168.56.101.nip.io` 且 `HOST=192.168.56.101`
- **THEN** 声明守卫 SHALL 放行，供给与就绪判定按既有规则继续

#### Scenario: 地址型基域名与 HOST 失配

- **WHEN** 机器声明面 `BASE_DOMAIN=192.168.56.101.nip.io` 但 `HOST=192.168.56.102`
- **THEN** 供给与就绪判定 SHALL 均非零退出
- **AND** 原因 SHALL 同时含 `192.168.56.101.nip.io` 与 `192.168.56.102`
- **AND** 该失配 SHALL NOT 被降级为 advisory 输出

#### Scenario: 非地址形态基域名不适用

- **WHEN** 机器声明面基域名不以点分 IPv4 打头（如 `m101.lo`）
- **THEN** 本一致性约束 SHALL NOT 生效，供给与就绪判定按既有规则进行
