# Tasks

> 权威落点：触发口径落 `norms/flow/`（流程层正文），skill 侧 `references/governance-standards.md` 是指针壳（[禁止] 复述正文）；声明面 `.dsh/aindops.yaml` 由项目维护。

## 1. 声明面

- [x] 1.1 `.dsh/aindops.yaml` 的 `skills.aind-env-tidy` 增 `reclaim_trigger:` 与 `interval_hours: 6`（保留既有 `idle_days: 2`），并加一行注释说明「触发周期 ≤ idle_days 判定粒度」；验证：文件为合法 YAML、`skills.aind-env-tidy` 下同时存在 `idle_days` 与 `reclaim_trigger.interval_hours`。

## 2. 流程标准：触发面与报告记法

- [x] 2.1 `norms/flow/governance-standards.md` §五 增触发面与增量模式：触发载体 = 宿主定时任务（`scheduled_trigger` 槽位）、被触发形态 = 会话面增量轮（盘点只取 `sessions` 面、只跑会话归档与 C 行推进）、周期与 `idle_days` 关系（[禁止] 过线即收）、幂等与失败（复验实时闲置 / 一轮一次 / `blocked-host` 记因 / 触发不可用不停）、[禁止] 扩删除权；验证：`check_norms.py .` errors=0。
- [x] 2.2 §八 增报告记法：`操作档` 允许 `apply（会话面增量）`、头部记 `inventory_scope=sessions`、非会话小节记「不适用（会话面增量：本轮未扫描 / 未观测）」；验证：与模板头部字段一致、`check_norms.py .` errors=0。

## 3. skill：入参、义务与停止

- [x] 3.1 `skills/aind-env-tidy/SKILL.md` 入参表增 `reclaim_trigger`（引擎绑定 = 宿主调度槽位；缺席行为 = 取声明默认），并说明读取顺序「本次输入 > 项目声明 > 兜底 6h」。
- [x] 3.2 义务段增两条：① 按声明周期注册 / 复查宿主定时任务（首轮记「已注册 / 未注册」与形态）；② 会话面增量轮形态（`inventory_scope=sessions`、只跑会话回收与 C 行推进、非会话小节「不适用」）。
- [x] 3.3 停止纪律补「触发不可用（会话被占 / 定时任务未注册）记因保留、不阻断下一轮」，并把版本 0.15.x 升一位；验证：`check_skill_contracts.py` rc=0。

## 4. 报告模板

- [x] 4.1 `skills/_shared/templates/governance-report.md` 头部「操作档（profile）」取值补 `apply（会话面增量）`，新增 `inventory_scope` 行（缺省 `full`），并给非会话小节的「不适用（会话面增量：本轮未扫描 / 未观测）」写法；验证：`check_report_schema.py --type governance --report <模板>` 与改动前同值（8 条基线、0 新增）。

## 5. 副本与全量守卫

- [x] 5.1 `python skills/_shared/local_copy_sync.py` 同步 `.dsh/skills/`；验证：`check_skill_copy_sync.py .` 0 处不一致。
- [x] 5.2 全量守卫：`check_norms` / `check_skill_contracts` / `check_report_schema --type governance`（8 条基线 = 0 新增）/ `check_skill_copy_sync` / `check_lifecycle_object_list`（仅存量 1 条基线）/ `check_core_snapshot`；输出贴入准出证据。
- [x] 5.3 首轮实测：注册定时任务（rrule 按 `interval_hours`），跑一轮会话面增量，报告记触发时点 / 实际间隔 / 回收结果 / `blocked-host` 原因；未注册则报告「未注册」并保留 follow-up。

## Workflow follow-up

- **首轮实测：未注册**——本树未注册宿主定时任务（注册属宿主状态面，不在仓库）；形态（rrule / `interval_hours` / 投递目标）已写入 `norms/flow/governance-standards.md` §五 与 SKILL 义务段，首轮实测留到实际会话注册后补记（报告记「未注册」）。
- 与同批 `tidy-child-session-channel`（F-138）串行：F-138 先裁子会话处置口径（父态投影 / 级联 / blocked-host），本 change 在其后补触发面，避免同一段会话义务被两次重写。
- 与 F-94 删除闭环衔接：本 change 只到「归档」；归档后的过保删除仍由 `aind-feature-discard` 经授权执行，触发任务 [禁止] 扩删除权。
- 定时任务注册属宿主状态（不在仓库），首轮实测后把注册形态与周期写进报告；会话轮换导致任务失效时按 design Open Question 改用固定会话。
- 合并后由 `aind-feature-admit` 归档并按承接反查关闭台账 D-19。
