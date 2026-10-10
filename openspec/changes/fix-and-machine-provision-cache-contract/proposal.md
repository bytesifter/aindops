# Proposal

## Why

`and-machine` 的"制品备料/配置"存在**缓存契约不一致**：`baseline.env` 原口径是"prepare 是备料（可跳过，缓存可后补）、configure 才是硬要求"（`baseline.env:90-91`），`prepare-*` 据此在"机器已具备"时提前返回、不落缓存；但 `configure-{helm,buildkit,monitor}` 却**无条件从缓存安装**。结果：凡"二进制已装但制品缓存为空"的机器，`provision`/`repair` 都必在 configure 段失败——修复的"幂等"标准名存实亡，无法在已供给的共享机上收敛。

更进一步：`configure-monitor` 的 `[1/9]` 会**自删** `/usr/local/bin/{prometheus,promtool,node_exporter}`，因此**只改 configure 侧容错覆盖不到 monitor**（其"已具备"在安装时必然为假）。缓存只能由 **prepare** 保证。

实测证据：在共享测试机 101（全组件已装、制品缓存基本为空）上跑 `repair`，`configure-k8s` 通过后**必在 `configure-helm` 失败**；即便修好 helm，`configure-monitor`（自删后再要缓存）仍会失败。

## What Changes

- **主修（prepare 保底）**：`prepare-helm` / `prepare-buildkit` / `prepare-monitor` 去掉"机器已具备即免下载"的早退，改为"**缓存命中即跳过、否则下载**"，确保制品缓存就绪（缓存是 configure 的硬前提）。**例外**：`grafana` deb（~376MB，下载不可行）保留"已装免下载"，由 configure 守卫保底。
- **次级（configure 防御）**：`configure-{helm,buildkit,monitor}` 各 `from_cache` 前置守卫——缓存有 → 按锁定版本安装；缓存缺但目标已具备 → 跳过、保留现版本；两者皆无 → `die` 并指向 prepare 段。
- `baseline.env` 的判据/注释对齐：保留 `bl_cache_has`（供 prepare 判据），注释写明"prepare 确保缓存、configure 硬依赖缓存、configure 守卫为防御性"。
- **非目标**：不改 `configure-runtime` / `configure-k8s`（已容忍"已具备即跳装"）；不新增制品版本探测或自动回退下载；不改 `references/machine-standards.md`。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无 —— `and-machine` spec 为**采用声明与指针**（其 `Requirement: 行为标准变更不同步 spec` 明确"行为变更不产生 spec delta"），本 change 是让实现符合既有的"repair 幂等"标准，不产生 spec 级行为变化。已在 `.openspec.yaml` 设 `skip_specs: true`。

## Impact

- **改动（prepare · 主修）**：`skills/and-machine/scripts/provision/prepare-helm.sh`、`prepare-buildkit.sh`、`prepare-monitor.sh`。
- **改动（configure · 次级防御）**：`skills/and-machine/scripts/provision/configure-helm.sh`、`configure-buildkit.sh`、`configure-monitor.sh`。
- **改动（口径）**：`skills/and-machine/scripts/lib/baseline.env`（`bl_satisfied` 注释 + `bl_cache_has` 判据）。
- 运行期副本 `.opencode/skills/and-machine/...` 经 `and update` 同步。
- **无破坏性变更**；`skip_specs: true`。
- **影响面**：使 `provision` / `repair` 在"已装未缓存"机器上可跑通；直接解除 `add-machine-egress-declaration` 的 2.2 / 3.1 集成验证阻塞。
