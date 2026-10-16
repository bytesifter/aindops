# Proposal

## Why

机器域**组件清单**（calico / ingress-nginx / local-path）的镜像改写把**源域连同组织段一起**替换成 `<REGISTRY>/`——`s|docker.io/calico/|<REGISTRY>/|` 之类会**吃掉路径段**：

```
  calico/cni                      -> <REGISTRY>/cni                    （应 <REGISTRY>/calico/cni）
  ingress-nginx/controller        -> <REGISTRY>/controller             （应 <REGISTRY>/ingress-nginx/controller）
  rancher/local-path-provisioner  -> <REGISTRY>/local-path-provisioner （应 <REGISTRY>/rancher/local-path-provisioner）
```

而 seed（`prepare-k8s` 按 `lib/baseline.env`）推入的是**规范路径**名（`<REGISTRY>/calico/cni` …）。二者不一致 → 清单引用的镜像在本地库**不存在** → pod 拉取失败。

这在 `recast-and-machine-into-ai-native-capability` 的端到端验证（重跑供给时）暴露：`calico-node init:ImagePullBackOff`、`kube-state-metrics` 卡 `ContainerCreating`，一度**打残 `101` 集群**（当时仅以机器侧"补裸名别名"临时恢复，未改码）。

这违反**既有声明**：`and-machine` spec「运行期镜像本地化供给」要求**本地名 = `<REGISTRY>/<规范路径>`（把源域换成 `<REGISTRY>`、其余路径不变）**；`AGENTS-deploy.md` §十 要求两侧从同一机器镜像源派生。**本次是把实现拉回既有声明（合规修复），不改变 spec 行为契约。**

## What Changes

- **`configure-k8s` 组件清单镜像改写改为「域级替换」**：仅替换**源域**（`docker.io/` / `quay.io/` / `registry.k8s.io/` → `<REGISTRY>/`），**保留规范路径**（不得吃掉 `calico/`、`ingress-nginx/`、`rancher/` 等段）；校准 calico / ingress-nginx / local-path 三处。
- **统一 `IMAGE_REPOSITORY` 语义 = `<REGISTRY>`**（不再带 `library/` 之类仓库前缀）；核对 `prepare-*`（seed 本地名）与 `configure-*`（引用名）**同源一致**。
- **新增确定性守卫/测试**：断言组件清单改写后的镜像名 ∈ 已 seed 的本地名集合（由 `baseline.env` 派生），**不一致即失败**（防回归）。
- **验证 `101` 收敛**：重跑供给后**不依赖任何临时别名**，集群 pod 全 Running、无 `ImagePullBackOff`。
- 复核同族无残留（`configure-monitor` KSM 名、`configure-runtime` sandbox tag 已在上一 change 修复）。

## Capabilities

### New Capabilities

无（合规修复，不引入新的对外能力）。

### Modified Capabilities

无 —— 既有 spec 已声明本地名 `<REGISTRY>/<规范路径>`；本次仅把实现拉回既有声明，**行为契约不变**。故 `.openspec.yaml` 设 `skip_specs: true`。

## Impact

- **skill 源**：`skills/and-machine/scripts/provision/configure-k8s.sh`（镜像改写）；必要时 `provision/prepare-k8s.sh`（seed 本地名）与 `lib/baseline.env`（同源）；新增 `tests/`（镜像名一致性守卫）。
- **部署副本**：`.opencode/skills/and-machine/**`（由 `and update` 同步）。
- **目标机验收**：重跑供给后集群 `Ready`、pod 全 Running、无 `ImagePullBackOff`（`101`）。
- **非目标**：不改项目侧 `deploy/`；不改规范正文（`AGENTS-deploy.md` 已是权威源）；不改 spec（`skip_specs`）；不引入应用制品处理；不处理 101 上的历史别名（收敛后自然不再需要）。
