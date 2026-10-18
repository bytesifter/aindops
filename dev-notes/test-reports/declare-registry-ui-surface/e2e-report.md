# 端到端测试报告 declare-registry-ui-surface

- 时间：2026-10-17
- 应用：andops
- 分支：feature/declare-registry-ui-surface
- 档位（profile）：delivery
- 标准版本：1.5

## 摘要

- 用例数：4 轮供给（首跑 / 幂等二跑 / 开关 off / 恢复 on）
- 通过：4
- 失败：0
- 覆盖率：未测量
- 结论：pass

## 执行环境

- 目标机：`101`（`192.168.56.101`，Ubuntu 26.04 / k8s v1.37.0 / 本地 registry `192.168.56.101:5000`）
- 入口：`skills/and-machine/scripts/machine.sh provision --machine 101 --yes`
- 编排：Windows（POSIX shell = Git for Windows bash）

## 明细

| 轮次 | 目的 | 判定口径 | PASS / FAIL / SKIP | 结果 |
|------|------|----------|--------------------|------|
| 1 | 首次供给 | 全能力完成 + 就绪判定全绿 | 36 / 0 / 0 | pass |
| 2 | **幂等**（重复执行） | PASS 清单与首跑**逐项一致**，无漂移、无失败 | 36 / 0 / 0 | pass |
| 3 | **开关 off** | 该面整体 no-op、不建容器、不播报 | 35 / 0 / **1** | pass |
| 4 | 恢复声明态（on） | 面重建并就绪，判定回绿 | 36 / 0 / 0 | pass |

### 轮次 1 / 2：供给与幂等

- 关键能力行：`PASS 能力:ensure-registry-ui:configure-registry-ui（完成）`。
- 判定项：`PASS registry-ui（同源代理就绪（:5001/v2/_catalog 可取目录））`。
- 收敛：`PASS 就绪判定（所有判定项通过）`。
- 幂等说明：该单元为 **init 型幂等**（每次重建容器并做功能自检），故日志可见「已移除旧 UI 容器，重建」与「UI 就绪」；**幂等的判定口径是最终状态与判定结果一致**（两轮 PASS 清单逐项相同、exit 0），与 design D4 的「已满足即 no-op / 重建收敛」一致。
- 同源取目录（轮次 1 后复核）：`curl 127.0.0.1:5001/v2/_catalog` → `200`，返回仓库列表；`curl 127.0.0.1:5001/` → `200`。

### 轮次 3：`REGISTRY_UI=off`

为免改动 canonical 声明面，使用**临时机器面**（`101.env` 的副本，仅将 `REGISTRY_UI=on` 改为 `off`，机器名 `_tmp-101-off`），执行前先 `nerdctl rm -f registry-ui` 以证明 off 不会创建。

| 断言 | 实测 |
|------|------|
| 镜像本地化跳过 | `[prepare-runtime] REGISTRY_UI=off，跳过 UI 镜像本地化` |
| 该面 no-op | `[configure-registry-ui] REGISTRY_UI=off，该面整体 no-op` |
| 不建容器 | 供给后 `nerdctl ps` 仅有 `registry`，**无 `registry-ui`** |
| 不播报地址 | 整份日志 grep `UI 就绪|:5001` → **无命中** |
| 判定记 SKIP + 原因 | `SKIP registry-ui（REGISTRY_UI=off（该面未启用））` |
| 其余能力不受影响 | 35 PASS / 0 FAIL，`就绪判定` 仍通过 |

临时机器面在验证后**已删除**（`git status` 无残留）。

### 轮次 4：恢复 on

`PASS registry-ui`、`PASS 能力:ensure-registry-ui`、`PASS 就绪判定`；机器最终状态与声明面（`REGISTRY_UI=on`）一致。

## 观察（非本变更引入）

- 每轮 `kubeadm init` 打印 `RuntimeConfig from runtime service failed ... unknown method RuntimeConfig`（WARNING，提示 containerd 版本较旧、回落到 kubelet 配置的 cgroupDriver，1.38 起将移除该回落）。**集群仍完成初始化并 `Ready`**，判定项全绿；与本变更（registry UI 面）无关，属既有机器的 containerd 版本事项。

## 边界

- **对端可达性**（客户端防火墙 / 端口绑定策略）不在覆盖内：本次只根除**正确性类**缺陷（跨源契约），对端可达性类在监控面同样未建模，属另一主题。
- 浏览器实机点击未纳入自动化：同源化后判定折回目标机回环，回环 `:5001/v2/_catalog` 与消费方等价（系统内报告已取证 nginx `location /v2` 实际代理）。
