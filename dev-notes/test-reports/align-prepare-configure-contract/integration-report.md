# 系统内层测试报告 —— align-prepare-configure-contract

> 对象：**受控故障注入**下的「准备失败即停、机器不倒退」。
> 手段：`--repo` 指向**夹具机器配置**（不改仓内声明面、不真删目标机缓存），夹具把 `CACHE_DIR` 指向**不可创建**路径（`/proc/andops-nocache-fi`）→ 确定性地制造"制品不可得"。
> 目标机：`101`；编排机：Windows（Git for Windows bash）；日期：2026-10-17。

## 用例与结果

| 项 | 断言 | 结果 |
|----|------|------|
| 准备段失败即停 | `provision` 退出码非 0 | ✅ `provision_exit=1` |
| 失败点落在**准备段** | 能力结果含 `FAIL 能力:ensure-artifacts:prepare-runtime` | ✅ 命中（且 `ensure-network` PASS） |
| 后续能力**未执行** | `ensure-runtime` / `ensure-registry-ui` / `ensure-k8s` / `ensure-logging` / `ensure-helm` / `ensure-buildkit` / `ensure-monitor` 在日志中出现次数 | ✅ **全部 0 次** |
| **集群未被重置** | 节点 `Age` 运行前后 | ✅ `55m` → `55m`（未回落到分钟级 → 未发生 `kubeadm reset`） |
| **监控面未被触碰** | 运行前后 `systemctl is-active prometheus node_exporter grafana-server` | ✅ `inactive inactive inactive` → 完全一致 |

**合计：断言 5，通过 5，失败：0。**

## 对照价值（本层的核心意义）

本层构造的正是**上次事故的同类条件**（准备段制品不可得），而结果与事故**相反**：

| | 修复前（事故） | 修复后（本次） |
|---|---|---|
| 准备段制品不可得 | `|| log` 吞掉 → 能力 **PASS** | `die` → 能力 **FAIL** |
| 执行是否继续 | 继续 → `ensure-k8s` **重置集群** → `configure-monitor` **拆掉监控** | **即停** → 后续能力 0 次执行 |
| 机器净变化 | **倒退**（有监控 → 无监控） | **无变化** |

## 关键风险

1. **[低] 故障注入的形态**：以"`CACHE_DIR` 不可创建"确定性等价于"制品不可得"，覆盖失败点在 `prepare-runtime`（最靠前的准备段）。对 `prepare-monitor` 的同类失败，其"即停"由同一 `am_step` 退出码 / `break` 机制保证，并由单元层守卫（`die` 形态）静态覆盖。
2. **[低] 真实下载失败未复现**：本轮未以"网络劣质导致 `am_dl` 中止"复现事故路径（不可确定性控制），改由上述确定性等价注入 + 单元层断言覆盖。

**最后更新**：2026-10-17 ｜ **版本**：1.0
