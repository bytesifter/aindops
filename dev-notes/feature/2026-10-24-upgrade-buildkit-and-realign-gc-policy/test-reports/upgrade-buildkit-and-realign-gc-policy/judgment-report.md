# 判据报告：upgrade-buildkit-and-realign-gc-policy

- 采集时刻：2026-10-24 11:30（CST）
- 目标机：101（ubuntu26-101 / 192.168.56.101，共享机）
- 采集方式：ssh 只读（本会话未对目标机做任何写动作与重启）
- 原始输出：`raw/buildctl-du-v-20261024.txt`（UTF-16LE，PowerShell 重定向产物）

## 一、时间线（重构自现场证据）

| 时刻 | 事件 | 证据 |
|------|------|------|
| 变更前（proposal 快照） | `buildctl du` Total **22.29GB**（上限 10GB），64 条记录，journal 无 GC 日志；buildkitd = **v0.20.0**，策略 `keepDuration=336h + maxUsedSpace=10GB` | proposal §Why |
| 10-23 14:01 | `buildkit-v0.33.1.linux.amd64.tar.gz` 落入 CACHE_DIR（93MB） | `ls /var/cache/andops-prep`（tarball mtime） |
| 10-23 14:04 | `/usr/local/bin/buildkitd` / `buildctl` 换为 **v0.33.1**（commit 8c91502）——**带外升级**，baseline.env 仍为 v0.20.0 | 二进制 mtime；`buildkitd --version` |
| 10-23 14:39 起至 10-24 00:18 | 新版上正常构建（数十次） | `buildctl debug histories` |
| 10-24 09:48:54 | 供给链重启（`buildkit-exec-metrics.timer` → buildkitd → `buildkit-exec-cpu-quota.service`，change-1 服务族），非本会话所为 | `systemctl show -p ActiveEnterTimestamp`；journal |
| 10-24 11:30（本次采集） | Total **10.50GB**，139 条记录**全部 Reclaimable: true** | `buildctl du -v`（raw 文件） |

**关键事实：机器现行状态与仓库正源脱节（声明面漂移）**——机器已运行 v0.33.1、TOML 已无 `keepDuration`、unit 已开 `--debugaddr=127.0.0.1:6060`；而正源 `configure-buildkit.sh` 仍写 `keepDuration`、无 debugAddress，`configure-monitor.sh` 无 buildkitd job，`check.sh` 无对应判定项，`baseline.env` 仍钉 v0.20.0。

## 二、判据结论（task 1.1）

**A 成立；B 不可判定（既未证实亦未证伪）。**

- **A（keepDuration 保护期架空用量上限）——机制实证**：解析 139 条记录（脚本见报告附注），**100% 年轻于 336h**（最老 5.7 天、中位 1.6 天），合计 10.50GB。即在旧策略下 GC **无物可收**（全部处于保护期），用量上限被「14 天构建工作集 ≈10.5GB 且活跃周更大」的地板结构性击穿。22.29GB 快照 + 「无 GC 日志」由 A 完整解释：GC 正常运行、无物可收、info 级无日志。
- **B（#7223 在用泄漏）——不可判定**：快照未留存逐条 Reclaimable 标记；10-24 09:48 的重启（外部供给动作）清除了进程内在用态，现场判据已被时序破坏。当前 139/139 可回收不构成对 B 的反驳（重启后效应）。
- 判据纯只读达成，未触发 1.3 后备重启（其前置「1.1 无法定论」不成立）。

## 三、目标版本（task 2.1，依 D2 + #6736 硬约束）

**v0.33.1**（上游 2026-09-30 发布，v0.33 线末版）。

| 判据/约束 | 推导 |
|-----------|------|
| D2：判据指向 A → 取受支持非最新 | 排除 v0.34.x（#7223/#7209 所在最新线，frontend 1.28.0 最大跃迁）——不必为未证实的 B 吃最新版风险 |
| 观测硬约束：含 #6736 | #6736 milestone = **v0.31.0**（2026-06-03 合入），v0.33.1 ≥ v0.31.0 ✓ |
| 安全动机（proposal ③） | v0.33.1（09-30）携带整批 GHSA 安全修复，形状对应 GO-2026-4858/4859/6255（恶意 frontend 逃逸、Git URL 越权、frontend 绕过 Seccomp/AppArmor）；逐条核对归 task 6.1 |
| **现场已达成** | 机器实际已运行 v0.33.1（10-23 14:04 带外安装）——本 change 的职责转为**把正源追平现实**并补齐验收 |

## 四、升级基线（task 2.2，供 3.2 / 5.2 对照）

| 项 | 值 | 采集时刻 |
|----|----|---------|
| `buildkitd --version` | v0.33.1（8c91502）——注：基线采集时带外升级已发生，**v0.20.0 时代基线以 proposal 快照为准** | 10-24 11:30 |
| `buildctl du` Total | 10.50GB（上限 10GB，超出 0.5GB，全可回收但当前 TOML 已无 keepDuration，GC 可收） | 10-24 11:30 |
| `/var/lib/buildkit` 规模 | 9.9G（盘 503G、已用 87G） | 10-24 11:30 |

## 五、兼容性预观察（供 task 5.2）

v0.33.1 于 10-23 14:04 替换二进制后，在 v0.20.0 时代 `/var/lib/buildkit` 上**成功启动且记录可读**（`buildctl du` 可解析全部 139 条、构建正常十余次）——缓存格式实测为「复用旧缓存」，未发生拒绝启动或自建新缓存。10-24 09:48 再次重启后同样正常。

## 六、构建级 instrument 实测（供 task 4.2）

`curl 127.0.0.1:6060/metrics`（v0.33.1 实测）：

- `buildkit_build_duration_seconds`（histogram，status 标签）——有真实数据（11 次构建、sum 179.4s）
- `buildkit_builds_steps_total`（counter，kind = completed/cached/total/warnings）
- `buildkit_builds_total` 族（counter，status/error_code）

命名规则与任务 4.2 预期一致（点转下划线、counter 加 `_total`、附单位后缀）。**native histogram 注意**：#6736 自述 duration 为 Base2 指数直方图，Prometheus 抓取需 protobuf 协商（D4 待实测点，归 task 4.4）。另：上游 `docs/metrics.md` 为未合并 follow-up PR（#6973），task 4.5 的名称权威以 #6736 PR 内定义为准。

## 附：记录年龄解析脚本要点

按 `ID:` 分块，提取 `Last used` / `Size` / `Reclaimable`；Size 单位换算（kB/MB/GB 十进制）；对照 `now - 336h`（2026-10-10 11:30 CST）判保护期。原始文件为 UTF-16LE（PowerShell `>` 重定向），解析前需按 BOM 解码。
