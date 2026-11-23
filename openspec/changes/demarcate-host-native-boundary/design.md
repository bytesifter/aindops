# Design：宿主边界表（demarcate-host-native-boundary）

## Context

边界表的四件结构性裁决已在探索轮定案（对话内裁决记录 #1-#3，2026-11-23）：动作级划线、行范围全量、随包契约落点、表头法默认值。本 design 记录其技术形态与备选取舍；动机与影响面见 proposal.md。

约束：`skills/_shared/` 是随包复制分发面（config context 出厂系统段），权威源 = 根 `skills/`，副本 `.dsh/skills/` 经 copy-sync 同步（`check_skill_copy_sync` 守卫）；本仓不设 specs（§六.9）；`lifecycle-object-contract.md` 的 A/B 表有 checker 断言（`check_lifecycle_object_list.py`：object_type ∈ A 闭集）。

## Goals / Non-Goals

**Goals:**

- 一处可判定的「对象 × 动作 × 归属」总表，供 A/B 表、盘点引擎对拍口径（F-95）、子会话模型（F-151）、触发器（D-19）指针引用。
- 表头法默认三件套（判定权 / 执行权 / 事实权威 + 失败态），全量行的维护义务收缩为「逐行确认零例外」。
- 宿主能力实况表独立成节：宿主升级时只动这一节 + 例外格，表体随行集守卫自动对齐。

**Non-Goals:**

- 不裁策略参数（`idle_days` 口径、子会话三型细分、触发器选型）——归 D-19 / F-151 自身 design，[禁止] 进表。
- 不改 B 表动作语义、不动盘点引擎实现——本 change 只立词汇与归属，实现面归下游三 change。
- 不新增 norms 条目——「宿主事实权威」纪律若未来硬化，按 `AGENTS.md` §六.8 准入三问另行立项。
- 不建宿主能力自动探测——实况表人工维护 + 治理轮复核（探测属宿主适配器能力，compatibility.md §3.2 host 端口的后续演进）。

## Decisions

### D1 动作级划线（非对象级）

每个对象每类动作拆两层：机械层「怎么做」让渡宿主通道；裁决层「何时做、凭何证据、是否允许」AndOps 坚守；事实面单列（宿主 = 权威，引擎派生 = 缓存）。

- 备选「对象级」（某些对象整体归宿主 / 整体归 AndOps）：被现有形态否决——B 表 `archive-session` 已是「AndOps 裁决 + 宿主执行」混合态（executor 列明记「经宿主工具；人（回退）」），硬切对象会把动作表改到失真。
- 与 B 表 `executor` 列（skill/entry/git/host/human）同构，边界表是它的机制化总表。

### D2 表头法默认值 + 例外格（非全格手填）

全量表 25 行 × 6 列 ≈ 150 格，逐格手填必腐化。表头声明默认值一次生效：

| 默认项 | 值 | 消费方 |
|---|---|---|
| 判定权 | AndOps（全表默认，裁决层坚守） | 全部门与授权面 |
| 执行权 | 按格子归属：宿主通道 / 协作 → 宿主；AndOps 裁决 → skill/entry/git | B 表 executor 列 |
| 事实权威 | 宿主（凡宿主有此事实面）；引擎派生失配以宿主为准 + 逐对象记因 | F-95 对拍口径、盘点引擎 |
| 失败态 | 通道类 `blocked-host`；裁决类 `blocked`（带原因） | §5 能力协商、B 表 skip 语义 |

例外格才人写。触达区 6 行逐格推敲；非触达区 19 行逐行确认零例外（行集守卫保证不漏对象）。

### D3 落点 = 随包契约（非 norms、非 docs/architecture）

`skills/_shared/references/host-boundary.md`。

- 备选「norms/」：否——norms 收跨项目通用规则，边界表强绑定 DSH 能力实况，换宿主整表重对；事实随宿主漂移，契约文件有端口版本线（compatibility.md §7 host/v1）管演进，norms 没有。
- 备选「docs/architecture/ 独立文件」：否（探索轮初案，被消费集否决）——机械消费方（B/A 表指针、盘点引擎对拍、tidy/discard 裁决）全在目标项目现场消费分发副本，`docs/` 不随包分发，现场引用不到。
- `compatibility.md` §4「模型 / 工具」行展开 = 指针 + 触达区摘要（人读入口留在架构叙事处）；A 表 `authority` 列、B 表 `executor` 列加 §锚指针，不复制正文（单一权威，`AGENTS.md` §六.7）。

### D4 行集守卫（全量的可维护性兑现）

「边界表**对象行集**（种类 = 对象 / 预留）≡ A 表 `object_type` 闭集 ∪ 预留白名单（`child-session`）」由独立守卫 `check_host_boundary_rows.py` 机器把守；**设施行**（种类 = 设施：scheduled-trigger / subagent-orchestration，非 A 表对象）旁路解析不参与闭集比对，且 [禁止] 与 A 表对象重名。F-151 给 A 表加 `child-session` 行时，摘除白名单豁免、边界表漏加行即 checker 红。这把「全量」的维护成本从人记忆转给机器。守卫同时校验格值口径双态：触达区闭集（宿主通道 / AndOps面 / 双轨 / N/A 必带理由）、非触达区禁宿主通道漏入 + 「零例外确认」义务断言。

### D5 格值口径：blocked-host 不进静态归属格

`blocked-host` 是**运行时失败态**（表头法失败态默认值行，由 C 表 / 报告承载），不进机械执行归属格——归属语义上「宿主无通道」= `N/A（理由）`，通道补齐后按能力协商升「宿主通道」。这样归属格四值闭集纯净（谁执行），可用性演化走槽位与协商语义（怎么升），两轴不混。

## Risks / Trade-offs

- [边界表与 B/A 表口径漂移] → 指针引用不复制 + 行集守卫 + 治理轮复核项（表体变更须引本表 §锚）。
- [宿主能力实况过期（DSH 升级新增通道）] → 实况表带「核对于治理轮」注记；能力协商语义（§5）保证通道缺失只降级 `blocked-host` 不误判。
- [守卫断言引入时机] → 若 design 实现阶段裁剪守卫，须在收尾报告记记因并回台账（行集同步退回人工纪律）；默认立。
- [触达区摘要与全量表不一致] → 摘要只列行名不加判词，判词一律指针到全量表；摘要漂移面收敛为行名清单。

## Migration Plan

1. 落 `host-boundary.md`（表头法 + 触达区 6 行 + 非触达区 19 行 + 实况表 + child-session 预留行注记）——权威源根 `skills/`。
2. compatibility.md §4 改指针 + 摘要；lifecycle-object-contract A/B 表加 §锚指针列注记。
3. 行集守卫断言落地并全绿；copy-sync 同步副本，`check_skill_copy_sync` 绿。
4. 回滚策略：纯文档/契约面变更，git revert 单提交即可，无数据迁移。

## Open Questions

- 守卫断言落点（新增独立 tests 文件 vs 并入 `check_lifecycle_object_list.py`）——实现时按侵入面定，不影响表体设计。
