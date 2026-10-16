# 端到端测试报告 —— align-machine-component-image-names

> 对象：在 `101` 上重跑供给，验证"无别名收敛 + 集群健康 + 引用名正确"。

## 用例与结果

| 项 | 方法 | 实测 |
|----|------|------|
| 别名已清理后重跑供给 | `provision --machine 101 --yes` | **rc=0**；全 9 能力 PASS + 就绪判定 PASS ✔ |
| 集群健康 | `kubectl get nodes` / `get pods -A` | 节点 `Ready`；**ALL PODS RUNNING**（`grep -v Running` 为空）✔ |
| 工作负载就绪 | `kubectl -n monitoring get deploy kube-state-metrics` | `1/1`；`monitoring` ns 存在 ✔ |
| 引用名正确 | calico / ingress 工作负载 jsonpath | `192.168.56.101:5000/calico/cni`、`…/ingress-nginx/controller`（**保留规范路径**）✔ |

**合计：用例 4，通过 4，失败：0。**

## 验证中发现并处理的缺陷（跨 change）

| # | 问题 | 性质 | 处置 |
|---|------|------|------|
| A | `configure-k8s` 组件清单改名 `s\|<域>/<org>/\|<R>/\|` **吃掉 org 段** → 引用名（`<R>/cni`…）≠ seed 名 → pod 拉取失败 | **本 change 目标** | 改为域级替换（保留路径）+ 守卫 |
| B | `capabilities.tsv` 的 `ensure-monitor` 的 `pre = ensure-network`，致**在 `configure-k8s` 之前**运行；而 `configure-k8s` 是 **init 型（reset+重建）** → 集群被重置后 `monitoring`/KSM 被抹掉 | **上一 change（recast）引入的 DAG 缺陷** | 本 change 顺带修：`ensure-monitor` 的 `pre` 改为 `ensure-k8s`（`--plan` 与实跑复核：`configure-k8s` 先于 `configure-monitor`，KSM `1/1`） |

> 说明：A 是本 change 的核心；B 是为完成本 change 的下游验收（KSM Running）所必需，且属上一 change 的**同文件**（`capabilities.tsv`）缺陷，一并修正并在两份报告如实记载。

## 关键风险

1. **[高] `configure-k8s` 为 init 型（reset+重建）**：每次供给都会**重置集群**（抹掉所有 ns/workload）。这是既有设计（`configure-k8s.sh:53`），非本 change 引入；但它使"供给幂等"实为"重置重建"，对已部署应用有破坏性——建议在独立 change 讨论"供给型 vs 重建型"语义与影响面。
2. **[中] 组件镜像改名规则分散在多脚本**：本 change 已就 calico/ingress/local-path 固化 + 守卫；若未来新增组件清单，需纳入守卫。

**最后更新**：2026-10-16 ｜ **版本**：1.0
