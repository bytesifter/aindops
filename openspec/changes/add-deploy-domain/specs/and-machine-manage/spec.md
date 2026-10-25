# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
