# 真机一致性证据（101 / 115）

本目录保留 `align-machine-dashboard-catalog` 准出时在**两台目标机**取到的只读取证原文，用于支撑测试计划 R-7（双机一致性）与 R-5（迁移无孤儿）两项人工复核。

| 文件 | 内容 | 来源 |
|------|------|------|
| `101-dashboards.txt` | 101 的看板文件清单 / 缓存清单 / 每件 `uid`+`title`+`tags`+`description`（jq 提取）/ provider 段 / 三端口 / Grafana 统一存储 `resource` 表 `dashboard.grafana.app` 资源 | `ssh root@192.168.56.101 bash host-evidence.sh` |
| `115-dashboards.txt` | 同上，115 | `ssh root@192.168.31.115 bash host-evidence.sh` |
| `101-provision.log` | 101 重跑 `machine.sh provision --machine 101 --only ensure-monitor --yes` 全量日志（rc=1，仅存量债务） | 目标机 `~/.andops/tmp/andops/provision-101.log` |
| `115-provision.log` | 115 重跑同一命令全量日志（rc=1，仅存量债务） | 目标机 `~/.andops/tmp/andops/provision-115.log` |

## 判定摘要

- **看板集合**：两台均恰 5 件，文件名 `<uid>.json`（`andops-node` / `andops-kube-state` / `andops-kube-compute` / `andops-observability` / `andops-buildkit`）。
- **缓存集合**：两台均仅 `1860-r46.json` / `13332-r12.json` / `16367-r1.json`（无 `-latest` 残留）。
- **folder**：两台 provider 均 `folder: 'AndOps'`；统一存储中 5 条看板同属一个 folder guid（101 `ag3lgbzfhfqbkb` / 115 `fg3lgmcpmg0e8f`，每机仅一个 `folder.grafana.app` 资源）。
- **孤儿**：两台 `legacy_uid_orphans=[]`（旧制式 uid 记录 0 条）。
- **双机差异**：仅 tags 的 `machine:<HOST>` 与 description 的机器 IP 前缀按设计不同；uid / 标题 / 其余 tags / revision 全同。
- **迁移窗口**：两机本轮重跑日志均打印「看板集合已一致（5 件命名制式）——跳过迁移窗口」（幂等分支生效，未发生第二次不可视窗口）；真正的 uid 迁移在首次部署该分支供给时完成（本轮之前）。
- **监控就绪**：两台 `监控:prometheus` / `监控:node_exporter` / `监控:grafana-server` 与 `监控端口:9090/9100/3000` 全 PASS。
- **存量债务（非本变更）**：101 = `算力限额:buildkitd` / `GC策略:收敛`（10.72GB > 10GB）/ `自证:执行器指标`；115 = `GC策略:收敛`（10.62GB > 10GB）。故两台 `就绪判定` 均 FAIL、`provision` rc=1，按 `verify-standards.md` §七「记账 + 继续」处理。

**最后更新**：2026-11-08
**版本**：1.0
