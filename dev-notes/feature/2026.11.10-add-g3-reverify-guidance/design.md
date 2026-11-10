# 迭代技术方案：add-g3-reverify-guidance

- 分支：feature/add-g3-reverify-guidance
- 批次：2026.11.10

## 背景与约束

- G3 合并门禁引擎 `worktree_merge_check.py` 现输出 `reasons` / `per_layer` / `branch_binding` 等块；阻断时 skill 侧只能从 `reasons` 自行推断重验动作，事实基座（期望指纹、义务层、机器指针、主干落后数）散落各处，重验轮启动成本高。
- 不可动边界：G3 判据权威在 `norms/AGENTS-test.md` §3.1/§3.2（norms 零改动）；判定行为（`allowed` / `reasons`）零变化——本迭代纯增量输出字段；装配副本经 `local_copy_sync.py` 镜像，[禁止] 手改。
- 实施时序：工件已迁入自有 worktree（任务 1.1）；`fill-concept-doc-norm-gaps` 收口合并后新分支 merge master 补齐基点，方开工代码任务（任务 1.3 门槛）。

## 决策摘要

| 序号 | 决策 | 理由 | 备选与否决原因 |
|------|------|------|----------------|
| D1 | reverify 块落引擎单一权威，双 skill 仅指针声明消费 | 契约单源防漂移 | 双 skill 各自复述字段清单——否决：双源漂移，改字段须三处同步 |
| D2 | 仅 `allowed=false` 填充，放行为 `null` | 指引只在阻断时有意义 | 放行也带——否决：纯噪声，放行场景无重验可言 |
| D3 | `needed_layers` 复用判定循环现算的义务单位（`expected`），不重算 | 与判定路径天然同构（R-4） | 独立重算——否决：重算路径与判定路径可能漂移 |
| D4 | `machine_pointer` 缺失 / 畸形 → `null` + notes，fail-open 仅指引面 | 指引面不得反向影响判定面 | 缺失即阻断——否决：装配面缺失是环境状态不是门禁违规 |
| D5 | `master_ahead_commits` 用本地 master ref 快照 | 判定时刻快照语义、无网络依赖 | `origin/master`——否决：收口以本地 master 为准，远端独立前进会造成误导 |
| D6 | 不复制 `reasons`，修复诊断唯一权威仍是 `reasons` | 主题单一权威 | reverify 内嵌 reason 摘要——否决：同 D1 双源漂移 |
| D7 | 契约权威 = 引擎 docstring；norms 零改动 | 行为契约归随包代码（`AGENTS.md` §六.8 Q1：产物由单一能力产出，随包维护） | 收进 norms——否决：越出规范准入归属 |

## 关键取舍

- 快照 vs 实时：reverify 各字段为判定时刻快照，可能随后续提交 / 装配面变化滞后——代价是消费方不能把字段当持续刷新的实时值；收益是输出确定可测。重验时以重跑引擎为准。
- 非测试拦点场景：分支绑定违规单独存在时 reverify 照常填充（义务面照常透出）但**不是修复指引**——修复动作看 `reasons`（2026-11-10 实测复现该场景，见 change `design.md` 风险注记）。接受「指引面在非测试拦点下信息量有限」的代价，换取义务面实现简单且与判定同构。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
