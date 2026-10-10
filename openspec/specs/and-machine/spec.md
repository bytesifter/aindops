# and-machine Specification

## Purpose
本项目采用 `and-machine` skill（公共层机器域能力）：为**被多项目共享的测试机**提供机器域供给 / 修复 / 回收。其行为标准唯一权威为 skill 内部文件（`references/`，随 skill 分发）。本 spec 仅保留采用声明与指针，不复述行为规则正文。

## Requirements

### Requirement: 机器域 skill 采用声明

本项目采用 `and-machine` skill，覆盖三类行为——**供给**（运行时 + registry / k8s 集群 / 集群验证 / 监控 / buildkit / 部署密钥 age）、**修复**（制品归位补齐 / 集群重建 / 自启保证 / 就绪判定）、**回收**（集群档重置 / 机器软拆 / 制品销毁 / 脏机器收敛 / 孤儿回收）。机器域 SHALL NOT 生产或清理应用制品：供给 SHALL NOT seed 应用构建基础镜像（基础镜像归应用侧预热）；`制品销毁` SHALL 仅清机器自证制品缓存（二进制缓存 / 悬空镜像），SHALL NOT 以命名空间启发式选择性删除应用镜像。执行上下文门禁与行为标准的唯一权威为 skill 内部 `references/`（随 skill 分发），本 spec SHALL NOT 复述行为正文。

#### Scenario: spec 作为采用声明

- **WHEN** 查看本项目是否采用机器域能力
- **THEN** 本 spec 存在且声明采用 `and-machine` skill，行为标准正文指向 skill 内部 `references/`

#### Scenario: 行为标准变更不同步 spec

- **WHEN** skill 行为标准（`references/`）变更（不改变采用声明的范围枚举）
- **THEN** 本 spec 本体 SHALL 保持指针声明不变，行为规则变更只维护在 skill 内部文件，不产生 spec delta

#### Scenario: 机器不生产应用基础镜像

- **WHEN** 机器域供给（`provision`）执行
- **THEN** skill SHALL NOT 拉取 / seed 任何应用构建基础镜像，SHALL NOT 写应用镜像源域到本地 registry 的 mirror 映射

#### Scenario: 机器不选择性删应用镜像

- **WHEN** 机器域回收（`reclaim`）执行
- **THEN** 制品销毁 SHALL 仅清机器自证对象（二进制缓存 / 无 tag 的悬空镜像），SHALL NOT 按命名空间判据删除应用镜像

### Requirement: 仅本仓使用

`and-machine` SHALL 仅在 AndOps 仓库安装 / 使用。`and init` / `and update` SHALL NOT 将其分发到其他项目；其他项目即使此前已被安装该 skill，SHALL NOT 可用。

#### Scenario: 非本仓不可用

- **WHEN** 在非 AndOps 的项目中执行 `and init` / `and update`
- **THEN** 目标项目 `.opencode/` 下 SHALL NOT 出现 `and-machine`（command 与 skill 副本）

#### Scenario: 源仓库内可用

- **WHEN** 在 AndOps 仓库内使用
- **THEN** `and-machine` SHALL 可用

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
