# Proposal

## Why

101 是共享测试机，每次 `kubeadm reset` 都会沉积**孤儿 PVC 宿主目录**：etcd 被抹除 → PV/PVC 对象消失 → local-path provisioner 永远收不到删除事件 → 宿主目录就地永生。当前 `/opt/local-path-provisioner/` 下已沉积 **19 个孤儿目录**（约 425M，含三代重置的地质层：10-17 / 10-18 / 10-25），内容为 mynewapi（new-api SQLite 库）与 myagent（postgres/redis/workspace）的残留应用数据；另有 1 个在役卷（`pvc-8e8e43ab…`，Bound 且持续写入）必须零接触。空间无害（磁盘余量 379G），但这是 10-25 15:14 重置事故的未清理现场，且持续污染机器观测面。

## What Changes

- **纯机器操作**（目标机 101，机主手工执行，不改动任何仓库代码 / 规范 / skill 行为）：
  1. 执行前重跑**三方对账**（宿主目录 ↔ `kubectl get pv` 的 `spec.hostPath.path` ↔ `/proc/mounts`）并核对 10-25 取证的名单 MD5；
  2. 将 19 个孤儿目录**改名出域**至 `/var/tmp/pvc-trash-20261025/`（同盘瞬时、完全可逆）；
  3. 终删前**哨兵复扫**（trash 仍恰 19 项且 MD5 吻合、在役卷健康）并经机主确认无追溯需求——2026-10-25 机主决策**放弃观察期**（原建议 ≥7 天）：mv 后即时验证已全绿，观察期系统增量 ≈0，价值鉴定已随「不备份」决策了结；
  4. 终删 trash 目录。
- **不备份**（机主决策 2026-10-25）：损失面由「改名出域的可逆层」兜底——数据在终删前从未被销毁，只是换了目录；放弃的是跨机副本。
- 名单按 2026-10-25 取证**全名钉死**（MD5 `c80f20aeb73965fd244e01669d111e41`），[禁止] 通配符执行。

## Capabilities

### New Capabilities

（无——一次性运维操作，零行为契约变更，`.openspec.yaml` 已声明 `skip_specs: true`。）

### Modified Capabilities

（无。）

## Impact

- 目标机 101：`/opt/local-path-provisioner/` 下 19 个目录 → `/var/tmp/pvc-trash-20261025/` → 删除；在役卷与其余内容零接触。
- 仓库侧：仅新增留痕文档 `dev-notes/test-reports/clean-101-orphan-pvc-host-dirs/`；不触碰 `skills/`、`deploy/`、`norms/`。
- 关联背景：孤儿目录的**制造源头**（环境级破坏无闸门）已由 change `add-owner-gate-for-environment-destructive-ops` 封堵；孤儿宿主目录的**只读对账能力**（纳入 tidy 报告）不在本 change 范围，作为后续种子另行立项。
