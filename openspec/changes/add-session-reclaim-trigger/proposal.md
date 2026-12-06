# Proposal

## Why

会话回收的判定是 `aind-env-tidy` **运行时的单次快照**：只有 tidy 真的跑起来、且此刻闲置 ≥ `idle_days` 的会话才会被归档；没有独立触发面。结果是结构性的时点错位——2026-11-18 实测：09:32 跑 tidy 时 29 条会话全部「活跃」（0.00–1.86d < 2d）→ 零归档；最早一条当日 ~14:35 过线，此后到 23:15 无人再跑 tidy，积压 31 条过线未归档（差 3.4 小时）。「无常驻可回收对象」终态在会话面不可达，每轮都要人工挑时机补跑。

## What Changes

- **触发载体 = 宿主定时任务**：用宿主既有 `scheduled_trigger` 槽位（`schedule_create` 的 rrule 定时投递）按声明周期触发 tidy 的会话面增量轮；不引入插件改造、不引入常驻服务。
- **被触发形态 = 会话面增量轮**：盘点只取 `sessions` 面（不跑代码对象审计 / 清理 / 集群对账），只做会话归档与 C 行推进；报告与 C 表照常落盘，非会话小节记「不适用（会话面增量：本轮未扫描）」。
- **`idle_days` 口径不变**：仍是天数阈值（[禁止] 过线即收），改为「触发周期 ≤ 阈值粒度」——默认 6h，保证过线后一个周期内被收；周期与阈值经 `.dsh/aindops.yaml` 声明，项目可覆盖。
- **声明面**：`skills.aind-env-tidy` 增 `reclaim_trigger.interval_hours`（默认 6）与既有 `idle_days` 同节；skill 读取顺序「本次输入 > 项目声明 > 兜底」。
- **幂等与失败**：每轮触发复验实时闲置；同一会话一轮只归档一次；宿主拒绝记 `blocked-host`；触发不可用（会话被占 / 定时任务未注册）记因并保留，不阻断下一轮。触发 [禁止] 扩删除权（过保删除仍归 `aind-feature-discard`）。
- **不变面**：不改盘点引擎、不改代码对象审计、不改 `idle_days` 语义、不做后台常驻。

## Capabilities

### New Capabilities

- 无。本仓 `openspec/` 是变更工作台、不设能力规格（`AGENTS.md` §六.9）；本 change 已在 `.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 声明面：`.dsh/aindops.yaml` 的 `skills.aind-env-tidy`（新增 `reclaim_trigger` 节）。
- 标准：`norms/flow/governance-standards.md` §五（触发面与增量模式）、§八（报告 profile / `inventory_scope` 记法）。
- skill：`skills/aind-env-tidy/SKILL.md`（入参 `reclaim_trigger` / 会话面增量语义、义务段、停止纪律）。
- 模板：`skills/_shared/templates/governance-report.md`（头部 `操作档` / `inventory_scope` 行与「不适用（会话面增量）」写法）。
- 副本：`.dsh/skills/` 镜像随改。
- 不改 `cli/`、`deploy/`、盘点引擎；无数据迁移。

## 触碰路径

```text
.dsh/aindops.yaml
norms/flow/governance-standards.md
skills/aind-env-tidy/SKILL.md
skills/aind-env-tidy/references/governance-standards.md
skills/_shared/templates/governance-report.md
.dsh/skills/
```
