# Design

## Context

- `configure-k8s` 以 `kubectl apply` 部署 3 个组件清单（calico / ingress-nginx / local-path），部署前用 `sed` 把清单中的镜像源域改写为本地 registry。
- 对照权威：`and-machine` spec「运行期镜像本地化供给」= 本地名 `<REGISTRY>/<规范路径>`（换源域、**其余路径不变**）；`AGENTS-deploy.md` §十 = 两侧从同一机器镜像源派生。
- seed 侧：`prepare-k8s` 按 `lib/baseline.env`（`DEPLOY_IMAGES` 的本地目标，如 `calico/cni`、`ingress-nginx/controller`、`rancher/local-path-provisioner`）推入 `<REGISTRY>/<规范路径>`。
- 现状缺陷：`configure-k8s` 的 `sed` 把 `<域>/<org>/` 整体替换成 `<REGISTRY>/`，**吃掉 org 段** → 引用名（`<REGISTRY>/cni` …）≠ seed 名 → pod 拉取失败（`101` 端到端暴露，calico-node/KSM 卡死）。

## Goals / Non-Goals

**Goals:**

- 组件清单镜像改名**符合既有声明**：本地名 = `<REGISTRY>/<规范路径>`（域级替换，保留路径）。
- `IMAGE_REPOSITORY` 语义统一（= `<REGISTRY>`），seed 与引用**同源**。
- 新增**确定性守卫**，防同类改名回归。
- `101` 在**不依赖任何临时别名**的情况下收敛（pod 全 Running / 无 ImagePullBackOff）。

**Non-Goals:**

- 不改项目侧 `deploy/` 与规范正文（权威不变）。
- 不改 spec（合规修复，`skip_specs`）。
- 不处理机器历史别名（收敛后自然不再需要；清理作为收尾）。

## Decisions

### D1 · 改名策略：**域级替换**（保留规范路径）

仅把**源域**替换为 `<REGISTRY>/`：`s|docker.io/|<REGISTRY>/|`、`s|quay.io/|<REGISTRY>/|`、`s|registry.k8s.io/|<REGISTRY>/|`（**不再带 org 段**）。
**替代**：(a) 补裸名别名（治标、掩盖漂移，且新机复现）；(b) 逐镜像硬编码重命名（脆、易再漂）。
**理由**：对齐 spec / `AGENTS-deploy §十` 的单一权威；一处规则覆盖所有组件清单。

### D2 · `IMAGE_REPOSITORY` 语义 = `<REGISTRY>`

统一为 `<REGISTRY>`（不带 `library/` 等仓库前缀）。核对 `prepare-*` seed 与 `configure-*` 引用均由同一 `baseline.env` 派生 → 同源一致。

### D3 · 守卫：清单引用名 ⊆ seed 本地名（确定性、离线）

新增 `tests/image-name-align.test.sh`：
- 由 `baseline.env`（+ kubeadm 清单语义）派生 **seed 本地名集合**；
- 由 `configure-k8s` 的改名规则 + 清单镜像引用（`from_cache` 的三个 yaml）派生 **引用名集合**；
- 断言 **引用 ⊆ seed**；**不一致即失败**。
不依赖目标机（离线）；覆盖 caligo/ingress/local-path 三类。

### D4 · 同族边界

`configure-monitor`（KSM 名）与 `configure-runtime`（sandbox tag）已于 change `recast-and-machine-into-ai-native-capability` 修复；本次只处理**清单纯改名**（域级替换）与 seed/引用同源，并复核无同类残留。

## Risks / Trade-offs

- [历史别名掩盖真因] → 验收**强制"无别名"**场景；并在收尾清理 101 上的临时别名。
- [多脚本改名规则分散] → 由 D3 守卫统一断言（单一入口 + 回归闸门）。
- [README/文档口径] → 若 `references/` 提到改名规则，需一并校准（本次复核 `machine-standards.md` 镜像本地化小节）。

## Migration Plan

1. 改 `configure-k8s` 三处 `sed` 为域级替换。
2. 核对 `prepare-k8s` seed 本地名与 `configure-k8s` 引用名同源一致（对照 `baseline.env`）。
3. 新增 `tests/image-name-align.test.sh` 并跑绿。
4. `101`：清理临时别名 → 重跑供给 → 断言 pod 全 Running / 无 ImagePullBackOff。
5. 副本同步（`and update`）；回滚 = git revert（无状态迁移）。

## Open Questions

- 历史 `library/`/裸名等**别名残留在目标机**是否需一并清理（可作为收尾；不影响本 change 目标）。

**最后更新**：2026-10-16 ｜ **版本**：1.0
