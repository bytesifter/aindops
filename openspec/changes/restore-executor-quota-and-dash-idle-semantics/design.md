# Design

> 动机与断点证据见 `proposal.md`；行为正文的唯一权威是 `skills/and-machine-manage/references/machine-standards.md`（§4.11 / §4.12 / §4.13），本文件只记录**技术取舍**。

## Context

见 `proposal.md`。塑造本设计的现状与约束：

- **表达层约束（已实测）**：目标机 Grafana **13.2.2** 无 `noDataMessage` 面板选项（构建 JS / locale 双证据）；可依赖的只剩 core PromQL 与 core 面板字段（title / description / legend / mappings）。
- **数据面约束（已实测）**：`or vector(-1)` sentinel 与 `absent(expr) * 0` 在机 `101` 的 Prometheus 实测通过；`buildkit_builds_*` 懒实例化 + 自启动零构建 → 构建级五面板现空；executor 三序列随 `/buildkit` 缺失而消失（`cpu_present=0`）。
- **机器面约束**：仓库 `configure-buildkit.sh` 现版已含 `mkdir` 预建修复；机 `101` 部署的是中间版（oneshot FAILED 1 天+）——**代码无缺口，部署有漂移**。
- **规范约束**：§4.13「[禁止] 留空 panel」不变；本变更不改采集拓扑与 norms。

## Goals / Non-Goals

**Goals**

- 空白态从「No data」变为**可读状态**：空闲、尚无构建、限额漂移三类各自有明确表达。
- 兜底机制**零 Grafana 版本依赖**（core PromQL + core 字段），不追选项键名。
- 机 `101` 恢复：oneshot active、`/buildkit/cpu.max` 生效、executor 序列常驻。
- executor 面板自带**限额漂移哨兵**（漂移复发时面板自己说话）。

**Non-Goals**

- 不引入告警通道（面板哨兵足够本轮使用）。
- 不重构看板结构（面板数量、布局、既有查询表达式**不变**，只增 target / 文案 / mapping）。
- 不改 textfile 采样脚本与抓取配置。

## Decisions

### D1 · 空白语义机制 = `absent()` 兜底线 + sentinel stat + 标题/描述

**选择**：三件套组合——① timeseries 面板加 `absent(<原表达式>) * 0` 兜底 target，legend 写状态；② 构建总数 stat 改 `sum(buildkit_builds_total) or vector(-1)` + value mapping（`-1 → 尚无构建`）；③ P3/P4 用标题 + description 承载 idle 语义。

**替代**：

- `noDataMessage` 面板选项——**实测否决**：13.2.2 已移除，写入即静默 no-op。
- `or vector(0)` 把 rate 面板填成 0 平线——**否决**：把「没数据」伪装成「无构建」，掩盖真断点（本次机 `101` 的限额漂移恰恰会被平线藏住）。

**理由**：三件套全部落在 core PromQL 与 core 面板字段上，跨版本稳定；且兜底线 legend 是**显式状态文本**，不与真实数据混淆。

### D2 · 兜底线只加在「缺序列 = 状态」的四面板，P3/P4 不加

**选择**：`absent()` 兜底只加 P1（构建完成数）、P2（构建步数）、observability 执行器 CPU / 限流两面板——这四处「序列不存在」本身即状态（未构建过 / cgroup 缺失）。

**替代**：P3（p95）/ P4（均值）也加——**否决**：`histogram_quantile` 输出 NaN 时结果向量非空，`absent()` 不触发（且「构建过但已 idle」的边界今日无构建历史、不可实测），兜底线会漏报，反而制造「有兜底 = 一定可信」的错觉。

**理由**：兜底必须覆盖**确定性**场景；不确定的边界宁可交给标题/描述，保持表达层诚实。

### D3 · executor 兜底线 legend 承载修复指引，兼作漂移哨兵

**选择**：legend 直接写「执行器 cgroup 不存在——查 buildkit-exec-cpu-quota.service / 重跑供给」。

**替代**：另建告警规则（Alertmanager / Grafana alerting）——**否决**：本轮目标机的监控栈无告警通道，为一条状态线引入常驻组件违反零新组件原则（§4.12 同款纪律）。

**理由**：修复后 `/buildkit` 常驻、序列永不缺席，兜底线**只在漂移复发时出现**——面板自己当哨兵，读板人第一眼看到的就是修复路径。

### D4 · `quota_cores` 不做 unit CPUQuota fallback

**选择**：cgroup 缺失时 `quota_cores` 维持「不存在」（textfile 走 `present=0` 分支），看板不补数。

**替代**：cgroup 缺失时 fallback 读 `buildkitd.service` 的 `CPUQuotaPerSecUSec`——**否决**：§4.11 实测 unit 口径约束不到构建负载（压测期间 unit `cpu.stat` 仅增 1.6s，`/buildkit` 增 317s），把 unit 配额标成「声明上限」是**错误的语义**，比缺失更糟。

**理由**：`present=0` 是诚实信号——它如实宣告限额未生效；D1 的兜底线负责把它翻译成人话。

### D5 · 机器恢复走既有供给路径，不新增代码

**选择**：经 and-machine-manage 供给/repair 路径**重跑** `configure-buildkit` 能力单元——脚本自身幂等（整文件重写 + `systemctl enable --now`），部署现版即修复。

**替代**：在机 `101` 上手工执行预建脚本——**否决**：§4.11 明文「[禁止] 人工或一次性脚本直写（会留下未声明的漂移）」。

**理由**：漂移的正解是把已修复的声明重新部署，而不是在机器上打第二份补丁。

## Risks / Trade-offs

- [`absent()` 兜底线在数据边界忽隐忽现] → 语义即状态线，接受；legend 文本使其不与数据混淆。
- [P3/P4 的「构建过但 idle」NaN 边界未实测（今日无构建历史）] → 验证段构建后等 5 分钟观察并记录实际形态；表达层已不依赖 `absent()`，风险只剩文案准确性。
- [重跑 `configure-buildkit` 会 `restart buildkitd`，打断在途构建] → 执行窗口避开构建时段（`101` 当前空闲；照抄 upgrade-buildkit 变更窗口纪律）。
- [sentinel mapping 的显示形态随 Grafana 大版本演化] → mappings 属 core `fieldConfig`，多版本稳定；验证段在 13.2.2 实测截图留证。
- [`or vector(-1)` 在 metric 存在时返回真实值、不存在时返回 -1] → 若未来上游改惰性注册为启动即注册（值 0），mapping 永不触发，sentinel 自动退化——无副作用。

## Migration Plan

1. 源仓：改 `configure-monitor.sh` 两看板 heredoc → 同步 `.opencode/` 部署副本（`check_skill_copy_sync` 守卫过绿）。
2. 机 `101`：重跑 `configure-buildkit`（部署现版脚本；确认 oneshot active、`/buildkit/cpu.max = "400000 100000"`）。
3. 机 `101`：重跑 `configure-monitor`（部署新看板；grafana-server 重启）。
4. 验证：`check.sh` §4.11 判据转绿 → 触发一次构建 → P1-P5 与 executor 面板点亮 → 构建停 5 分钟观察 P3/P4 idle 形态 → 空闲期确认 executor 序列常驻（rate=0 平线）。
5. 回滚：看板由供给幂等覆盖，revert 脚本改动 + 重跑 `configure-monitor` 即回滚；机器侧 oneshot 从 FAILED 恢复 active 是单向修复，无需回滚路径。

## Open Questions

- Prometheus 今晨 00:32 重启原因（TSDB 全新）——验证时顺带确认，不阻塞本设计。
- 机 `115` 是否同样存在部署漂移——另行只读检查，不在本变更范围。
- 机器脚本漂移是否需要巡检节奏（check 定期跑）——另行考虑。
