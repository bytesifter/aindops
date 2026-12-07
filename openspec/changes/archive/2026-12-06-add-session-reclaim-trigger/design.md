# Design

## Context

动机见 `proposal.md - Why`。现状与约束：

- **无触发面**：会话回收是 `aind-env-tidy` `apply` 运行时的一条义务（闲置 ≥ `idle_days` → 归档）；没有定时 / 事件驱动。`governance-standards.md` §五 明确「过期会话 [必须] 回收」，但「何时算过期」只在运行时判定。
- **实证错位**：2026-11-18 09:32 全活跃（零归档），14:35 起陆续过线，至 23:15 积压 31 条未收（差值 3.4h）；「无常驻可回收对象」在会话面不可达。
- **宿主已有触发槽位**：`inventory-contract.md` 能力表 `scheduled_trigger = tool`（dsh）；`host-boundary.md` 已立 `scheduled-trigger` 设施行（rrule 定时投递 = 宿主原生，跑什么 / 是否跑裁决在 AINDops）。
- **盘点可收窄**：`worktree_inventory.py` 支持 `--only` / `--item`（13 类对象闭集），`read_inventory_slice.py` 可按对象读；会话面可单独取（29 条量级，成本低）。
- **声明面现值**：`.dsh/aindops.yaml` 的 `skills.aind-env-tidy.idle_days: 2`。

## Goals / Non-Goals

**Goals:**

- 过线会话在**一个触发周期内**被收，不依赖人挑时机；触发与处置解耦（触发只负责「何时跑」，处置口径仍是 tidy 既有义务）。
- 增量轮成本可控：只取 `sessions` 面，不触发全量盘点 / 代码对象审计 / 集群对账。
- 触发配置可声明、可覆盖、可复查（失败不阻断下一轮）。

**Non-Goals:**

- 不改 `idle_days` 语义（[禁止] 过线即收）。
- 不做插件 / 常驻服务 / 外部 cron。
- 不改代码对象审计与删除权（删除仍归 `aind-feature-discard`）。
- 不做触发历史数据库（每轮报告即事实）。

## Decisions

**D1 触发载体 = 宿主定时任务（`scheduled_trigger` 槽位 + rrule 投递），投递到 master 会话执行会话面增量轮。**

宿主已有该槽位与设施行，无需新能力；不引入跨平台 cron（要凭证、无宿主上下文）或插件改造（宿主侧、本仓不可交付）。

备选（否决）：`session-ops` 插件内建阈值归档——需宿主侧改动，未实现前不可交付；外部 cron——跨平台、无宿主态、无会话上下文。

**D2 被触发形态 = 会话面增量轮：盘点只取 `sessions` 面，只跑会话归档与 C 行推进。**

全量 tidy 成本高（worktree / 分支 / 集群面都要扫），不适合 6h 级频次；会话面数据量小，且会话回收本来只依赖 `sessions` 面与 C 行。审计 / 清理 / 对账仍由常规 tidy 轮承担。

备选（否决）：每次跑全量 tidy——成本高、噪声大，且与其他会话的磁盘 / git 扫描争用。

**D3 `idle_days` 保持天数阈值；以「触发周期 ≤ 阈值粒度」保证时效。**

「过线即收」会让临界会话在仍活跃时被归档（把「刚过 2d」与「长期闲置」同等处理），并改变项目声明的既有语义。改为触发周期（默认 6h）≤ `idle_days` 的判定粒度：过线后最迟一个周期内被收，时效可控且语义不变。

**D4 触发与阈值落声明面，项目可覆盖。**

`.dsh/aindops.yaml` 的 `skills.aind-env-tidy` 增 `reclaim_trigger.interval_hours`（兜底 6）；读取顺序「本次输入 > 项目声明 > 兜底」。理由：触发频次是项目可迭代默认值（`agents-defaults.yaml` 的「默认值分离」原则），规范只写口径不写死数字。

**D5 幂等、失败与边界。**

每轮触发前复验实时闲置（不信任上一轮快照）；同一会话一轮只归档一次（`archivedSessionIds` 复核）；宿主拒绝记 `blocked-host` 并保留；触发不可用（master 会话被占 / 定时任务未注册）记因、保留、不阻断下一轮；**触发 [禁止] 扩删除权**（过保删除仍由 `aind-feature-discard` 经授权执行）。

**D6 报告复用治理报告模板，非会话小节记「不适用」。**

会话面增量轮仍落 `dev-notes/governance/<YYYYmmdd-HHMMSS>/report.md` 与 `lifecycle.json`（F-151 口径）；`## 会话回收` 与 C 表为实质内容，其余小节记「不适用（会话面增量：本轮未扫描 / 未观测）」。头部 `操作档` 行记 `apply（会话面增量）`、`inventory_scope=sessions`。

备选（否决）：新建一套轻量报告模板——第二份报告结构权威，与 `report-contract` 单一权威冲突。

## Risks / Trade-offs

- [触发漂移] 宿主调度在会话空闲时投递，实际间隔可能 > 声明周期 → 报告记「上轮时点 / 本轮时点」，由 C 与报告事实可复核；不承诺硬实时。
- [会话占用] master 会话正被其他工作占用时，定时投递会排队或跳过 → 记因保留，不阻断；必要时由人补跑。
- [报告体积] 每 6h 一份 `governance/<ts>/report.md` 会累积 → 体积预算（`volume_report.py`）纳入软监控；非会话小节一行「不适用」控制篇幅；周期可调。
- [与 F-138 同段] 两者都改 §五 会话义务：F-138 裁处置口径，本 change 裁触发面；同树串行（F-138 先落，本 change 在其后补触发段）。
- [声明面旧值] 项目已声明 `idle_days: 2`，新增 `reclaim_trigger` 缺省即兜底 6h → 报告记取源（本次输入 / 项目声明 / 兜底）。
- [触发任务归属] 定时任务注册在宿主状态面（不在仓库），首轮 [必须] 记「已注册 / 未注册」；未注册时报告提示注册形态。

## Migration Plan

1. 声明面：`.dsh/aindops.yaml` 的 `skills.aind-env-tidy` 增 `reclaim_trigger.interval_hours: 6`（保留既有 `idle_days: 2`）。
2. 标准：`norms/flow/governance-standards.md` §五 增触发面与增量模式（触发载体 / 周期 / 幂等 / 失败 / 不扩删除权）；§八 增报告记法（`操作档` / `inventory_scope` / 非会话小节「不适用」）。
3. skill：`skills/aind-env-tidy/SKILL.md` 入参表增 `reclaim_trigger`（引擎绑定 = 宿主调度槽位），义务段增「按声明周期注册 / 复查宿主定时任务」与「会话面增量轮」形态，停止纪律补「触发不可用记因而非停」。
4. 模板：`governance-report.md` 头部「操作档」与 `inventory_scope` 行、非会话小节「不适用」写法说明。
5. 副本同步 + 全量守卫（0 新增红）。
6. 首轮实测：注册定时任务后跑一轮，报告记触发时点与回收结果；未注册则报告提示。

回滚：声明面删 `reclaim_trigger` 节 + `git revert` 文本改动 + 注销宿主定时任务；重跑守卫。

## Open Questions

- 定时任务归属（当前 master 会话 vs 专用常驻会话）：投递目标是宿主状态，建议绑定当前 master 会话（简单、可见），若会话轮换导致任务失效则改用固定会话——实施时按宿主能力实测。
- 宿主调度的最小间隔与投递可靠性：若宿主不支持 6h 级或投递不稳定，周期取宿主可支持的最近值并在报告记实际间隔。
