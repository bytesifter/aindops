# Spec Delta

## ADDED Requirements

### Requirement: 运行期镜像本地化供给

`and-machine` 供给的目标机 SHALL 以**本地 registry** 为**运行期镜像**的唯一来源：机器 / 集群组件镜像 [必须] 预置于本地 registry。机器镜像的**本地名** SHALL 为 `<REGISTRY>/<规范路径>`——把镜像规范引用的源域换成 `<REGISTRY>`、其余路径不变（[禁止] 再以 `REGISTRY_REPO` 作前缀）。机器域 SHALL NOT 依赖 `REGISTRY_REPO`（该机器键退役）。

#### Scenario: 机器镜像本地命名

- **WHEN** 目标机 seed k8s 组件 / 校验镜像
- **THEN** 其本地名为 `<REGISTRY>/<规范路径>`（如 `<REGISTRY>/pause` / `<REGISTRY>/calico/cni`），不再带 `REGISTRY_REPO` 前缀

#### Scenario: 运行期零公网

- **WHEN** 初始化完成后于受限网络创建 pod
- **THEN** 控制面 / CNI / ingress 镜像均可从本地 registry 拉取成功，SHALL NOT 访问公网镜像源

### Requirement: CRI 沙箱镜像本地化

`and-machine` 供给的目标机 SHALL 使 **CRI 沙箱镜像**（containerd `sandbox_image`）指向**本地 registry**，与其余运行期镜像同源；[禁止] 令其默认指向公网镜像源（如 `registry.k8s.io/pause`）。

#### Scenario: 沙箱镜像指向本地

- **WHEN** 目标机供给完成、任一 pod 启动
- **THEN** CRI 直接从本地 registry 拉取沙箱镜像，SHALL NOT 访问公网镜像源

#### Scenario: 本地已有副本即命中

- **WHEN** 目标机已 seed 沙箱镜像但配置未指向本地
- **THEN** 供给 [必须] 使配置指向本地，避免运行期去公网现拉

### Requirement: 构建期镜像本地化供给（buildkit）

`and-machine` 供给的目标机 SHALL 使**构建期** `image pull`（`nerdctl build` 由 buildkitd 解析 `FROM`）同源于**本地 registry**：`buildkitd` 配置 [必须] 声明自建 registry（`<REGISTRY>`）为 **plain HTTP**（`[registry."<REGISTRY>"] http = true`），否则构建期按 HTTPS 解析失败。buildkit SHALL NOT 依赖 containerd 的 `certs.d`（无 `configPath`），[必须] 在 `buildkitd.toml` 自行重申。

#### Scenario: 构建期从本地 registry 拉 base

- **WHEN** 目标机构建 `FROM <REGISTRY>/…` 的镜像
- **THEN** buildkitd 以 HTTP 从本地 registry 解析并拉取，SHALL NOT 按 HTTPS 失败 / SHALL NOT 去公网

#### Scenario: buildkit 与 containerd 各自配置

- **WHEN** 检查 `buildkitd.toml`
- **THEN** 含 `<REGISTRY>` 的 registry 段（`http = true`），与 containerd 的 `certs.d` 各自维护、同源于机器镜像源
