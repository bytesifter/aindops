# 端到端层测试报告 —— add-machine-env-skill（101 首验）

> 对象：变更验收——对测试机 `101` 执行**机器供给 / 修复**（5.1）与**孤儿回收**（5.2），产出修复前后基线对照与清理清单。
> 环境：101 · Ubuntu 26.04 · amd64 · `192.168.56.101`；2026-10-08。

## 一、修复前基线（只读 `check.sh`，共 17 项）

| # | 结果 | 项 | 明细 |
|---|------|----|------|
| 1 | PASS | OS版本 | `VERSION_ID="26.04" ID=ubuntu` |
| 2 | PASS | 架构 | x86_64 |
| 3 | PASS | 基础依赖 | curl/tar/ss/systemctl 齐全 |
| 4 | **FAIL** | DNS | `mirrors.aliyun.com` 不可解析（DNS 指向已失效的 LAN DNS） |
| 5 | PASS | 时钟偏移 | 0.000063889s |
| 6 | PASS | containerd | 运行中 |
| 7 | PASS | nerdctl | 就绪 |
| 8 | **FAIL** | registry | `127.0.0.1:5000/v2/` 不可达（软拆态：容器已删，数据在） |
| 9 | **FAIL** | k8s节点 | 无集群（软拆态：`kubeadm reset` 过） |
| 10 | PASS | helm | v4.3.0 |
| 11 | PASS | buildkit | 运行中 |
| 12-14 | **FAIL** | 监控:prometheus / node_exporter / grafana-server | 均未运行 |
| 15-17 | **FAIL** | 监控端口 9090 / 9100 / 3000 | 均不可达 |

**小计：17 项，9 PASS / 8 FAIL。**

## 二、修复后基线（同一 `check.sh`）

**17 项，17 PASS / 0 FAIL**；另经 `kubectl` 独立核验：

- `kubectl get nodes` → `ubuntu26-101  Ready  control-plane  v1.37.0`
- `kubectl get sc` → `local-path (default)  rancher.io/local-path`
- 集群功能验证（供给段内）：whoami Ingress **HTTP 200** / PVC **Bound**（样例已自动清理）

## 三、清理清单（5.2 孤儿回收 · 逐项区分"已回收"与"因属基线/制品而保留"）

### 已回收

| 类 | 数量 | 明细（示例） |
|----|------|-------------|
| PVC 宿主目录（无对应 PV） | **13** | `pvc-09e9decf…_default_data-myagent-postgres-0`、`…_default_myagent-redis-data`、`…_k8s_myagent-platform-workspace`、`…_pv-demo_data` 等（覆盖 `default` / `k8s` 两个历史命名空间） |
| 悬空镜像（无 tag，`sha256:…`） | **~48** | 无仓库引用的悬空层 |

> 另：首轮曾回收 `docker.io/pgvector/pgvector:pg18` —— 复盘判为**判定过宽**（它是项目应用镜像，"无 pod 引用"不能证明无主），**规则已修**（孤儿镜像只收悬空镜像），不再复现；该镜像为公开镜像，项目下次部署可再拉，**非破坏性**。

### 因属基线 / 制品而保留

| 类 | 保留原因 | 明细（示例） |
|----|---------|-------------|
| 集群/验证镜像 | 机器基线（`lib/baseline.env`） | `kube-apiserver/controller-manager/scheduler/proxy`、`coredns`、`etcd`、`calico/*`、`ingress-nginx/*`、`local-path-provisioner`、`kube-state-metrics`、`whoami`、`busybox` |
| 构建基础镜像 | 机器基线 | `library/python:3.11-slim`、`golang:1.26-alpine`、`alpine`、`oven/bun`、`nginx:alpine` |
| CRI 沙箱镜像 | 运行时基线（不在 pod spec） | `registry.k8s.io/pause:3.8`（回收被拒并记 FAIL，属预期） |
| 机器自建 ns | 供给基线 | `default`、`kube-system`、`kube-public`、`kube-node-lease`、`ingress-nginx`、`local-path-storage`、`monitoring` |
| 项目应用镜像 | 项目制品（有 tag） | `docker.io/library/redis:7-alpine` |

**无主 ns：0；悬空镜像：0；孤儿 PVC 宿主目录：0。**

## 四、5.1 的"重启后自动恢复"（独立核验）

`reboot` 后（uptime 0 min 抓取，供参考）：

- `systemctl is-active` → containerd / kubelet / prometheus / node_exporter / grafana-server / buildkitd **全 active**；重启前 `is-enabled` 七项全 `enabled`
- `registry=200`、`registry` / `registry-ui` 容器 `Up`
- `kubectl auth can-i list nodes` → `yes`；`kubectl get nodes` → 节点 **Ready**

> 注：重启瞬间的 `registry=000` / `Forbidden` 为**未 settle 的瞬态**，settle 后全恢复。

## 五、结论与风险

- **结论**：101 从"软拆态 + 历史残留"恢复为**机器就绪**（registry / k8s 单节点 / 默认 StorageClass / 监控 / buildkit），并具备**重启自恢复**；历史无主残留清零。
- **[已修] 判据过宽根因**：孤儿回收的图像轴原按"非基线 + 无 pod 引用"，会误收**未运行的应用镜像**；已收窄为"悬空镜像"。
- **[待办] containerd 沙箱镜像未改指本地库**（kubeadm warning）；本机已有故可运行。
- **[本轮未触发]** `reset-cluster` / `decommission` / `purge` / `cleanup-legacy` 四档未在本轮触发（见集成层报告）。

**合计：端到端首验 4 项（供给 / 修复 / 重启自恢复 / 孤儿回收），通过 4，失败：0。**

## 六、准出门禁留痕（and-qualify）

- **执行入口门禁**：`worktree_ops_gate.py` → `allowed: true`（branch `feature/add-machine-env-skill`，非 master）。
- **change 完整性前置门禁**：`worktree_merge_check.py --completeness-only` → `add-machine-env-skill` 19/19、`rename-seed-to-branch` 12/12，**均 complete** → 无需人判，直接放行。
- **同步主干**：`git merge master --no-edit` → `Already up to date`（master 为本分支祖先，无冲突）。
- **项目部署层**：andops **无 `deploy/` 标准入口**（§七 ①）→ 本项目**不适用**（无运行时产物）；环境层证据改由 `and-machine` 对 101 的首验承担（见上）。
- **推送**：`feature/add-machine-env-skill` 已推送（含本报告）。

**最后更新**：2026-10-08 ｜ **版本**：1.0
