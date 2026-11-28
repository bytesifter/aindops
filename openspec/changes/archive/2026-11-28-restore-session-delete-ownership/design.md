# Design

## Context

现状（2026-11-27 实测，master `29c1719c`）：

- `lifecycle-object-contract.md` §二 A 表 `session` 行 `close_disposition` = 「archive；delete（discard，仅经授权）」；§三 B 表 `delete-session` 行 `phase=discard / tidy`、`executor=and-feature-discard / and-env-tidy`、`requires=archive-session + 代码工作已入 git` —— 同契约两处口径。
- `norms/flow/discard-standards.md` §四 已落「会话候选 ≠ 授权」与批清单 + 一次授权 + `dry_run` 逐条（:36）；§九 通道分流表把会话列为「本 skill / and-env-tidy」双 owner（:105）。
- `norms/flow/governance-standards.md` §五：tidy 的会话义务含「dsh 归档 + 经授权删除」。
- `skills/and-feature-discard/SKILL.md:12`：自称「受控废弃的唯一入口」。
- `skills/_shared/references/safety-redlines.md:67`：「admit / tidy / discard 任一阶段经授权均走此唯一通道」。
- 删除前置无闲置信号：`requires` 只有「已归档 + 代码工作已入 git」。
- `idle_days` 解析链已存在且单一：本次输入 > `<声明面根>/andops.yaml` 的 `skills.and-env-tidy.idle_days` > 兜底 `2`（`and-env-tidy/SKILL.md:49`），由 `--idle-days` 传入 `_shared`（classify / gate 必传）。

约束：

- `delete_session` 不可恢复（清宿主记录与会话日志，内容无 git 副本），安全地板要求「失败即停、逐对象授权、不可逆动作显式确认」。
- 本仓 `openspec/` 不设 specs，本 change 走 `skip_specs: true`。
- 并行事实：`safety-redlines.md` 同文件被在途批 `closeout-gate-shortcut`（F-132）声明；本 change 只动 §三 一行，异小节。

## Goals / Non-Goals

**Goals:**

- 实删授权回到单一 owner，使「唯一入口」招牌与契约事实一致。
- 把「归档可恢复 → 删除不可恢复」的两段式时间语义写进删除前置（闲置复核门）。
- 保留 F-94 已交付的全部机制形态（批清单 + 一次授权 / `dry_run` 逐条复验 / `blocked-host` 重试与「已复查 N 轮」/「代码工作已入 git」前置）。

**Non-Goals:**

- 不改会话回收的**触发面**（定时触发 / 增量判定的缺口归 D-19，另立 change）。
- 不改 `delete_session` 的宿主前置（已归档、默认 dry-run、路径校验）——插件把守部分不动。
- 不改 `idle_days` 的解析链与兜底值（2 天）。
- 不改四态账、`blocked-host` 记法、`dry_run` 序列。
- 不改历史冻结报告（F-94 的迭代报告与 myagent 报告只作证据引用）。

## Decisions

### D1 实删 authorized owner 收回到 discard，tidy 只做归档与出清单

**选择**：B 表 `delete-session` 的 `phase=discard`、`executor=and-feature-discard`（单值）；tidy 侧义务改为「归档 + 出候选批清单 + 显式交接」。

**备选**：

- (a) 保留 tidy 实删 + 加闲置门 —— 否决：入口招牌与 A/B 表仍三处分裂，且「谁负责不可逆动作」在治理轮尾流中不可判定（F-172 的近失正是尾流顺手授权）。
- (b) 双 owner 分工（tidy 删「纯会话」、discard 删「带载体」）—— 否决：会话与载体的耦合在不同轮次不同，分工判据需要逐轮临场裁量，与「可机械判定」反向。
- (c) 只补闲置门、不动归属 —— 否决：解决不了「唯一入口」与 A/B 表失配，问题仍会以口径争辩复发。

**理由**：受控废弃的语义是「逐对象授权 + 破坏预警框架」，不可逆动作应由带该框架的 skill 单 owner 持有；tidy 的价值在**盘点和出清单**（读面），不在执行不可逆写。

### D2 闲置复核门放在两处，判据同源、口径不重复

**选择**：

- **tidy 出清单时**：按 `idle ≥ idle_days` 过滤候选，未过线者不入清单；清单带 `idle_days` 与逐条 `idle` 值。
- **discard 删除时**：逐条**复验实时 idle**，仍须 ≥ 阈值；清单过夜导致会话重新活跃者拒收，记 `blocked-human`（保留，交人判），不计入异常。

**备选**：

- (a) 只在 tidy 侧判 —— 否决：清单可能在轮间滞留（治理轮与废弃轮可跨日），「当时过线」不等于「删除时过线」。
- (b) 只在 discard 侧判 —— 否决：清单会灌入大量不过线项，浪费一轮人工挑选。

**理由**：门在**写动作的时刻**必须成立（与门禁 fail-closed 同构）；出清单侧过滤是成本优化，不改变判据。

### D3 归属口径的单一权威落点

**选择**：`lifecycle-object-contract.md` §二 A 表 `session` 行 `close_disposition` 为**唯一**归属声明位；B 表 `executor` 必须与之一致；`and-feature-discard/SKILL.md` 的「唯一入口」句改为「实删唯一入口」并指回契约；`safety-redlines.md` §三 的通道列举同步收窄。

**备选**：

- (a) 以 B 表为权威、A 表跟随 —— 否决：A 表是对象语义表（`close_disposition` 属于对象终态），B 表是动作执行面，语义应自上而下。
- (b) 两处都写全量并加「以 X 为准」注记 —— 否决：正是这种双写造成了本次失配。

### D4 保留 F-94 机制，只改授权归属与前置

**选择**：批清单 + 一次授权、`dry_run:true` 预览 → 显式执行、逐条复验、`blocked-host` 重试与「已复查 N 轮」、`requires` 的「代码工作已入 git」全部沿用，仅在 `requires` 追加闲置门、在 owner 上收窄。

**理由**：这些机制已由 F-94 交付并已在多轮治理中验证；本次重裁的是**谁可以按下删除**与**什么时候可以按**，不是「怎么按下」。

### D5 与在途批的同文件冲突按「异小节」处理

**选择**：`safety-redlines.md` 只改 §三 的 owner 列举一行（`admit / tidy / discard` → `admit / discard`）；`norms/flow/governance-standards.md` 只改 §五 会话段；`norms/flow/discard-standards.md` 只改 §四 / §九 会话相关行。

**理由**：在途批 `closeout-gate-shortcut` 落 `safety-redlines.md` 的其他小节（收口卫生 / 销毁分档）；本批 `deploy-entry-family` 落 `governance-standards` §五-ish 的 prune 调用点。异小节改动在 qualify 同步主干时可机械解冲突（判据：行区间不相交）。

## Risks / Trade-offs

- [收窄 tidy 会让会话积压回流到下一轮 discard] → tidy 仍产**候选批清单**并按阈值过滤，交接物在治理报告稳定小节，discard 一轮即承接；触发面缺口不因本 change 恶化（D-19 另立）。
- [闲置门让「确需清理但未活跃」的会话卡住] → 记 `blocked-human` 保留 + 逐条理由，[禁止] 静默丢弃；人可在废弃轮显式降档（保留逐对象授权通道）。
- [A 表 / B 表 / SKILL 三处再次漂移] → tasks 设「口径对拍」验收项：B 表 executor 单值 = A 表声明，SKILL 句指回契约，`check_lifecycle_object_list.py` 增「B 表 executor 与 A 表 close_disposition 一致」断言（若该断言成本可控）。
- [`safety-redlines.md` 与 A 批同文件合并冲突] → 异小节 + 合并时人工复核该一行；冲突即停按语义裁决。
- [改回归属后 F-94 的 Non-Goal 与现状再次矛盾] → 本次在 B 表变更履历记「归属回退」，并在 `upgrade-session-delete-channel` 归档 design 上做指针注记（只加注记不改历史正文）。

## Migration Plan

- 数据迁移：无。存量「已归档且过线」会话按新口径由 discard 删除，与旧口径结果一致。
- 部署：规范与 skill 文本随分支合并即生效；`.dsh/skills` 副本由 `local_copy_sync.py` 同步。
- 回滚：`git revert` 本 change 合并提交即可（无状态迁移、无数据改写）。
- 验收：准出链按 `delivery` 档跑（含三个 checker + 集成）。

## Open Questions

（无——归属、门位、阈值来源与冲突处置均已在 D1–D5 定档；触发面缺口显式归 D-19。）
