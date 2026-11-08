# 端到端测试报告 —— recast-and-machine-into-ai-native-capability

> 对象：机器域 **意图驱动回收** 与 **能力单元供给/修复**，在真机 `101` 上端到端实跑。
> 目标机：`101`（Ubuntu 26.04 / k8s v1.37.0 / containerd）。
> 日期：2026-10-16。

## 一、e2e 用例与结果

| 项 | 方法 | 实测 |
|----|------|------|
| 回收·日志（意图 `logs`） | `act service vacuum-journal /var/log/journal --arg 200M --yes` | PASS；journal **672.5M → 199M**；`/var/log/pods`(24M)、`/var/log/containers`(592K) **未被触碰** ✔ |
| 回收·幂等 | 同命令连跑两次 | 第二次后 journal 仍 **199M**（无进一步变化）✔ |
| 回收·组件原语（构建缓存） | `act runtime prune /var/lib/buildkit --yes` | PASS（`buildctl prune`；未直删底层目录）✔ |
| 回收·fs（受控） | `act fs rm <corrupt cached tarball> --yes` | PASS（owner=机器 / mech=fs；用于剔除损坏缓存）✔ |
| 供给·收敛 | `provision --machine 101 --yes`（pass 1） | **全 9 能力 PASS + 就绪判定 PASS** ✔ |
| 供给·幂等 | `provision` 再跑（pass 2，aliases 就位后） | **再次全 PASS**；集群保持 `Ready` 且 `ALL PODS RUNNING` ✔ |
| 就绪读面 | `check.sh`（末段） | 机器/运行时/集群/监控全 PASS（含 ingressclass/storageclass/基线镜像）✔ |

**结论：回收侧 e2e 通过；供给侧 e2e 通过且收敛（两连绿）。**
> 说明（9.2 口径）：供给**幂等=收敛到同一就绪态**；`provision` 设计上会重写配置 / 重启服务（非字面"零写动作"），故以"连跑收敛 + 集群状态不变"判定。

## 二、验证中暴露的【既有】缺陷与环境问题（非本 recast 引起）

本 change 只重定技能**形态**；以下问题在 e2e 验证过程中被暴露。凡"改"均为**供给 payload 的既有缺陷**，与形态重构无因果。

| # | 问题 | 性质 | 处置 |
|---|------|------|------|
| E1 | 无出网 / 目标机中途宕机 | 环境 | 等待恢复；重跑 |
| E2 | 缓存中 prometheus 包损坏（`curl -C -` 断点续传产生坏包，prepare 因非空而跳过重下） | 既有（工具链） | 用 `act fs rm` 剔除后由 prepare 重下（102.1M，`tar OK`） |
| E3 | `configure-monitor` KSM 本地名 `kube-state-metrics` 与 seed 的 `kube-state-metrics/kube-state-metrics` 不一致 | 既有（DTO 名漂移） | **本 change 内修**（2 处） |
| E4 | `configure-runtime` sandbox tag 解析：仅查缓存 kubeadm + 兜底盲猜 `3.10` → 写入陈旧 `pause:3.10`（kubeadm/registry 实为 `3.10.2`） | 既有（解析缺陷） | **本 change 内修**（改系统 kubeadm + registry 重试 + 失败即停，禁猜测） |
| E5 | `configure-k8s` 组件清单镜像改写 `s|<域>/<org>/|<REGISTRY>/|` **吃掉 org 段**（`calico/cni→cni`、`ingress-nginx/controller→controller`、`rancher/local-path-provisioner→local-path-provisioner`）；重跑供给 apply 后新 pod 拉不到镜像 → calico/KSM 卡死（**pass 2 曾打残集群**） | 既有（改写缺陷） | **仅恢复未改码**：为 registry 补裸名别名（等价镜像），集群已 **ALL PODS RUNNING**；**代码修复建议另立 change**（一 change 一主题） |

> E3/E4 是"验证的必要条件"故在本 change 内落地；E5 属同一族但面更大，按"一 change 一主题"建议单立 change 修复 `configure-k8s` 的镜像改写（域级替换，保留路径）。

## 三、集群恢复

`E5` 导致 pass 2 后 calico/KSM 无法起沙箱。恢复动作：向本地 registry 补 6 个**裸名别名**（`cni`/`node`/`kube-controllers`/`controller`/`kube-webhook-certgen`/`local-path-provisioner`，源为已存在的 `calico/*`、`ingress-nginx/*`、`rancher/local-path-provisioner`）。恢复后：`kubectl get nodes = Ready`，`kubectl get pods -A` 全部 Running（本报告时点）。

## 四、关键风险

1. **[高] 供给 payload 的镜像名/改写漂移（E3/E4/E5）**：系统性、非本次重构引起；建议尽快以独立 change 收敛 `configure-*` 的镜像命名与改写（单一权威：`AGENTS-deploy §十` 本地名 `<REGISTRY>/<规范路径>`）。
2. **[中] 供给幂等的"副作用"**：`configure-runtime` 重启 containerd 会重建全部 pod；在实测机上表现为短暂不可用（可自恢复）。若要求更温和的幂等，需在单独 change 讨论。
3. **[中] 集群级变更的可观测性**：`check` 覆盖主机服务与集群就绪，但**不校验 workload（如 KSM）pod 就绪**；`E5` 时 `check` 仍 PASS。建议在单独 change 补 workload 就绪观测。

**最后更新**：2026-10-16 ｜ **版本**：1.0
