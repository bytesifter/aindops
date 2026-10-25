# deploy-domain Specification

## Purpose
andops 自身的构建部署域：定义零工作负载项目如何经标准入口 `deploy/deploy.sh` 在目标机完成"先测试、后构建"的完整链路——空清单构建、仅建 ns 的部署、以共享 runner 镜像 Job（挂载 worktree、零镜像构建）承载分层测试、ns 幂等生存期与证据产出。

## Requirements

### Requirement: 零工作负载入口动词契约

andops 入口 SHALL 提供标准动词（`build` / `up` / `check --json` / `test --layer` / `smoke` / `recycle`），且生产镜像清单 SHALL 为空：`build` SHALL 幂等成功且不产出任何镜像；`up` SHALL 仅幂等确保 ns 存在，SHALL NOT 部署工作负载；`check --json` SHALL 按就绪读面契约产出（凭据缺失时 `overall=fail` + reason）；`smoke` SHALL 只回答 ns 与入口自身存活；`recycle` SHALL 幂等回收 ns 与 tag。

#### Scenario: build 空清单不产镜像

- **WHEN** 执行入口 `build`
- **THEN** 命令幂等成功退出，本地 registry 不新增任何镜像，SHALL NOT 触发镜像构建

#### Scenario: up 仅建 ns 且幂等

- **WHEN** 执行入口 `up`（首次与重复执行）
- **THEN** 目标 ns 存在且其中无任何工作负载，重复执行结果一致

#### Scenario: recycle 幂等重入

- **WHEN** 对同一分支重复执行 `recycle`
- **THEN** 首次回收 ns 与派生 tag，重入无副作用且退出码为 0

#### Scenario: 端到端为部署域全动词演练

- **WHEN** 执行 `test --layer e2e`
- **THEN** 入口按动词链（build → up → check → smoke → recycle 幂等重入）完成演练并产出整项目一份端到端证据

### Requirement: 单元测试先于构建且自举 ns

`test --layer unit` SHALL 可在 `build` / `up` 之前独立执行：SHALL 自行幂等确保目标 ns 存在（不要求 `up` 先行），SHALL NOT 依赖任何生产镜像或部署产物；单元阶段失败 SHALL 不进入 `build`。

#### Scenario: unit 独立于 build / up 执行

- **WHEN** 在未执行过 `build` / `up` 的分支上执行 `test --layer unit`
- **THEN** ns 被幂等创建，单元测试完成执行并产出证据

#### Scenario: unit 失败即停

- **WHEN** 单元测试存在真实失败
- **THEN** 退出码非 0，流水线 SHALL NOT 进入 `build`

### Requirement: 测试经共享 runner 镜像 Job 执行

分层测试（`unit` / `systest`）SHALL 在目标环境 ns 内以 Job 执行：被测代码 SHALL 以挂载方式取自本分支的目标机 worktree（入口自身工作目录），SHALL NOT 构建任何镜像（测试路径零镜像构建）；执行载体 SHALL 为机器域预热的共享 runner 镜像（自本地 registry 拉取）；Job SHALL 只产出 junit 与原始计数，`status` 由收集方判定。`systest` 层的 shell 套件 SHALL 经同一载体执行（含机器声明面 env 注入）。

#### Scenario: 挂载执行零镜像构建

- **WHEN** 执行 `test --layer unit` 或 `test --layer systest`
- **THEN** 全程无任何镜像构建动作，Job 以挂载的 worktree 为被测代码执行测试

#### Scenario: runner 镜像缺失显式失败

- **WHEN** 共享 runner 镜像在本地 registry 不可达
- **THEN** 该层执行显式失败并报告缺失的镜像引用，SHALL NOT 以等待超时或静默跳过替代

#### Scenario: 容器只报事实

- **WHEN** 测试 Job 结束
- **THEN** 其产物仅为 junit 与原始计数，`summary.json` 的 `status` 由收集方派生

### Requirement: 单元证据依赖目标机就绪

单元层证据 SHALL 依赖目标机就绪：目标机不可达或 runner 镜像缺失时，该层 SHALL 经 `test` 产出 `status=not_executed` 的证据并写明原因，SHALL NOT 回退到执行机本地执行（执行机薄基线，见 `./norms/AGENTS-deploy.md`），SHALL NOT 以文件缺省表达未执行。

#### Scenario: 目标机不可达记 not_executed

- **WHEN** 目标机不可达时驱动收口流程
- **THEN** 单元层证据为 `not_executed` 且原因非空，其他不受影响的部分继续

#### Scenario: 禁止本地兜底

- **WHEN** 目标机就绪失败
- **THEN** 流程 SHALL NOT 在执行机上安装或调用任何项目工具链来补跑单元测试
