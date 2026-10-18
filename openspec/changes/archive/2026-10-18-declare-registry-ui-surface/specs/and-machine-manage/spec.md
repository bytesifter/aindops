# Spec Delta

## MODIFIED Requirements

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
