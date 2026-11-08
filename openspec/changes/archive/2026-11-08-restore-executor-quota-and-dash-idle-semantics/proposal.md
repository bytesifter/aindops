# Proposal

## Why

两块供给生成的 Grafana 看板（`andops-buildkit` / `andops-observability`）在空闲与故障态下大面积空白，读板人无法区分「正常空闲」「自启动尚无构建」与「供给漂移故障」。2026-11-08 对机 `101` 的只读诊断实证了三个独立断点：

1. **执行器限额单元开机即失败（功能缺陷，非观测问题）**：机器部署的 `buildkit-exec-cpu-quota.sh` 是仓库**中间版**（只等待、不预建；journal 实录「未等到 /sys/fs/cgroup/buildkit」，等满 20s exit 1）。`/buildkit` 不存在 → §4.11 的执行器上限**未生效**（下一次构建将裸跑）。`check.sh` §4.11 判据本可抓出（FAIL「executor cgroup 无上限」）但供给后未运行。仓库现版脚本已含 `mkdir` 预建修复——**纯部署漂移，无需新代码**。
2. **executor 观测序列随之消失**：textfile 采样在 cgroup 缺失时只写 `andops_buildkit_executor_cpu_present 0`，其余序列不存在 → observability 执行器两面板（三条序列）空白。管线本身健康（timer active、present 序列在位）。
3. **构建级面板全空（上游行为 + 零构建）**：buildkitd 原生 instrument 为懒实例化（首次完成构建才创建子序列），自启动（11-06 22:32 CST）零构建 → `buildkit_builds_*` / `buildkit_build_duration_*` 从未出现 → P1-P5 空（P6 `up=1` 健康）。

另有两条实测结论约束修法：**Grafana 13.2.2 已移除 `noDataMessage` 面板选项**（构建 JS / locale 双证据，写入 JSON 是静默 no-op）；`or vector(-1)` sentinel 与 `absent(expr) * 0` 兜底线已在本机 Prometheus 实测通过。

## What Changes

- **看板空白语义显式化**（`configure-monitor.sh` 内两看板 heredoc）：
  - `andops-buildkit`：P1/P2 加 `absent(...)` 兜底 target（legend「自启动尚无构建」）；P3/P4 以标题 + description 承载「idle NaN 属零速率正确语义」（归档变更 upgrade-buildkit 已记录该语义）；P5 构建总数 stat 改 sentinel `sum(buildkit_builds_total) or vector(-1)` + value mapping（`-1 → 尚无构建`）。
  - `andops-observability`：执行器 CPU / 限流两面板加 `absent(...)` 兜底 target（legend 直接给出修复指引：查 `buildkit-exec-cpu-quota.service` / 重跑供给）——该线兼作**限额漂移的面板级哨兵**。
- **机器侧恢复（运营动作，入验证段）**：经 and-machine-manage 供给/repair 路径重跑 `configure-buildkit` 部署仓库现版脚本 → oneshot 恢复 active → `/buildkit` 常驻、`cpu.max = 400000 100000`、executor 序列常驻（空闲呈 rate=0 平线）。
- **保留决策**：textfile 采样脚本**不改**（`present=0` 语义真实——它如实宣告限额未生效；`quota_cores` [禁止] fallback 到 unit CPUQuota——§4.11 实测 unit 口径约束不到构建负载，1.6s vs 317s）。

**非目标（Non-goals）**：

- 不改 buildkitd 侧与上游懒实例化行为（指标缺失的上半段属上游，只能靠面板语义与触发构建补足）。
- 不改 Prometheus 抓取配置（job `buildkitd` 15s 抓取健康，`up=1`）。
- 不引入机器脚本版本漂移的检测新机制（`check.sh` 判据已在位；是否加巡检节奏另行考虑）。
- 不动机 `115`（其状态未验证，另行检查；本变更只以 `101` 为验证机）。
- 不改 `norms/`（§4.11 / §4.12 / §4.13 现行文本已完整覆盖本变更行为，无规则增删）。

## Capabilities

### New Capabilities

无。

### Modified Capabilities

无。本次是**供给脚本内看板 JSON 的表达层修订 + 机器部署漂移的运营恢复**：不改采集拓扑（§4.12 textfile / §4.13 debugaddr 口径不变）、不新增行为类别、不改机器声明面。按 AGENTS.md §六.9（openspec 不设 specs）与 `openspec/config.yaml` context（禁止重建能力 spec 目录），`.openspec.yaml` 声明 `skip_specs: true`。

## Impact

**改动面（源仓库 `skills/`，须同步部署副本 `.opencode/`，`check_skill_copy_sync` 守护）**

| 文件 | 改动 |
|------|------|
| `skills/and-machine-manage/scripts/provision/configure-monitor.sh` | 两看板 heredoc：`absent()` 兜底 target ×4、P5 sentinel + mapping、P3/P4 标题与描述、executor 两面板描述；「[禁止] 留空 panel」既有约束不变 |
| `.opencode/skills/and-machine-manage/scripts/provision/configure-monitor.sh` | 部署副本同步 |
| `dev-notes/test-reports/restore-executor-quota-and-dash-idle-semantics/` | 恢复与点亮证据（机 `101`） |

**不改**：`configure-buildkit.sh`（修复已在仓库）、textfile 采样脚本、`checks/check.sh`、`norms/`、`cli/`、其他 skill。

**目标机 `101`（验证面）**：`buildkit-exec-cpu-quota.service` → active；`/sys/fs/cgroup/buildkit/cpu.max = "400000 100000"`；`check.sh` §4.11 判据转绿；重跑 `configure-monitor` 刷新看板（`restart grafana-server`）；触发一次构建点亮 P1-P5。

**风险**：

- `configure-buildkit` 重跑会 `systemctl restart buildkitd`——**打断在途构建**；`101` 当前空闲，执行窗口须避开构建时段（照抄 upgrade-buildkit 变更的窗口纪律）。
- `absent()` 兜底线在「有数据 ↔ 无数据」边界会忽隐忽现——语义即状态线，可接受；P3/P4 因 quantile 输出 NaN 时 `absent()` 不触发（今日无构建历史无法实测该边界），**只**用标题/描述承载语义，[禁止] 依赖 `absent()`。
- Prometheus 今晨 00:32 重启原因未明（TSDB 全新）——非本变更范围，验证时顺带确认是否与供给动作相关。
