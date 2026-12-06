# Design

## Context

动机见 `proposal.md - Why`。现状与约束：

- **模型已就位**：F-151 已落 `child-session` 对象、`cascade` 动作、`parent_object_id` 字段、「一行一对象」不变量与治理轮 `lifecycle.json` 持久化；本 change 只裁通道侧口径。
- **实证通道缺失**：13 条子会话经 `archive_session` 全数返回 `session/not-found`（2026-11-22 / 2026-11-23 两轮复核：live sessions 与 session persistence 均无此会话）；宿主 UI 不单列子代理，归档态只能沿父继承。能力表 `child_session_archive = N/A（dsh 不支持 子会话归档）`。
- **数据面已供父态**：`dsh_sessions.py` 输出 `sessions[].parent_id`，`archived` 随父继承、父不可解析记 `unknown`（`inventory-contract.md` DSH 输出要点）。
- **现文与新模型冲突**：`governance-standards.md` §五 与 tidy SKILL 的会话回收义务写「闲置会话经 `archive_session` 批量归档」——对子会话逐条调用必失败，只能记「通道不可用」，与 `cascade` 语义不一致。
- **F-151 留的开放问题**：`child-session` 行 [必须] 带同文件父行；父已从宿主账消失时严格规则下无法落盘。

## Goals / Non-Goals

**Goals:**

- 子会话处置有唯一口径：父归档投影 / 父活跃随父 / 父不可解析记 `blocked-host`；**不**单独调用归档工具。
- 孤儿子行有合法落盘点，且不放宽父锚的可判定性。
- 报告与 C 一致：子会话逐对象记账，但不进「可删候选」（删除只能随父）。

**Non-Goals:**

- 不做宿主 / 插件改造（非 top-level 归档通道补齐属宿主侧，未实现前 N/A 不变）。
- 不改 `dsh_sessions.py`（父锚与 `archived` 继承已供）。
- 不改 `idle_days` 口径与触发频次（归 D-19 `add-session-reclaim-trigger`）。
- 不做子会话「类型细分」策略参数（本轮只按父态与可解析性分类处置）。
- 不回改历史治理报告中的子会话行（规则前向生效）。

## Decisions

**D1 通道 = 随父级联；子会话 [禁止] 单独调用 `archive_session`。**

实证该调用对非 top-level 恒 `not-found`（13/13）；`archived` 随父继承已由数据面提供；B 表 `archive-session` / `delete-session` 的 `consumes` 已含 `child-session`（F-151），父动作覆盖子对象即级联。

备选（否决）：等插件补齐非 top-level 归档——需宿主侧改动、本仓不可交付；即使可用，逐条归档 13+ 条也劣于随父。

**D2 处置顺序：父态投影先于闲置判定。**

- 父 `archived` → 子判「已归档（继承）」，不产生动作、不再算待回收；
- 父活跃 → 子随父保留（不因自身闲置超阈值而单独归档）；
- 父不可解析（父目录不在宿主账）→ 子行 `blocked=blocked-host`，记父 id 与不可解析原因。

理由：归档态是宿主的继承事实；把子会话单独判闲置会在已归档父下产生假「待回收」，在活跃父下产生无法执行的归档请求。

备选（否决）：仍按子会话自身闲置判定——13/13 无法执行，且与父态矛盾。

**D3 孤儿子行例外：父行缺席仅当 `blocked=blocked-host` 时合法。**

契约 §4.1 / §4.5 写例外与记因要求：`parent_object_id` 仍 [必须] 填宿主侧父 id；`blocked` 必填 `blocked-host`；`evidence` 记「父不在宿主账」的判据（盘点 `parent_id` + 父目录缺失）。

checker 分层：非 `blocked-host` 时父行缺席仍拒收（保持父锚可判定）。

备选（否决）：① 无条件允许父行缺席——父锚失去可判定性，级联条件不可复核；② 补一行 `state=deleted` 的空壳父行——伪造对象事实，违反「一行一对象」。

**D4 子会话不进「已归档会话（可删候选）」节。**

可删候选 = 可执行 `delete_session` 的会话；子会话删除只能随父（`delete-session` + `cascade`）。子会话处置只出现在 C 表与「会话回收」结果节（保留 / 已归档（继承）/ blocked-host）。

**D5 能力槽位维持 `N/A`，只补处置口径注记。**

`child_session_archive` 仍 `N/A（dsh 不支持 子会话归档）`；注记「处置 = 随父级联 / 豁免记因（`tidy-child-session-channel`）」；槽位升级待宿主能力出现后另立 change。

**D6 不定义「类型细分」策略。**

本轮只按「父可解析 × 父归档态」分类处置三态；子代理来源 / 类型等细分等有数据需求再议。

## Risks / Trade-offs

- [父可解析但父自身 blocked] → 子随父记 `blocked-host`（同一原因），不重复判；报告按父行汇总。
- [与 D-19 触发面交织] 触发频次改的是「多久跑一次」，本 change 改「跑到了怎么处置」；两者同树串行，先本 change 后 D-19。
- [与 F-70 的 §4.5 改动同段] F-70 把 §4.5 泛化为「本轮纳入的对象行」，本 change 在其后落父行例外注记；冲突面一行。
- [历史实例] 历史 `lifecycle.json` 无 `parent_object_id`，不受新规则影响；全仓 checker 预期 0 新增红。
- [报告口径回潮] 模板「已归档会话」节若仍列子会话，会诱导 discard 去删不可删的对象；模板注记 + tidy 义务段两处都写。
- [父归档 ≠ 子可删] 父归档后子继承 archived，但子仍不可单独 `delete_session`；丢弃候选只看父行。

## Migration Plan

1. 契约：§4.1 父行例外 + §4.5 注记 → `check_lifecycle_object_list.py` 放宽为「父行缺席仅允许 blocked-host」，`test_check_lifecycle_object_list.py` 分三层负样例（缺字段 / 父不存在且非 blocked-host / blocked-host 允许）。
2. 流程标准：`norms/flow/governance-standards.md` §五 重写会话回收口径（top-level 走工具；子会话三态处置；不单独调用归档）。
3. tidy：`skills/aind-env-tidy/SKILL.md` 会话回收义务段同步（归档动作只对 top-level；子会话按父态投影；`blocked-host` 记因并保留）。
4. 报告模板「已归档会话（可删候选）」节补「子会话随父，不单列」；`inventory-contract.md` 能力表实证注记补处置口径指针。
5. 快照重生成 + 副本同步 + 全量守卫（0 新增红）。

回滚：全部为契约 / 标准 / skill / 模板文本 + checker 一处放宽；回滚 = `git revert` 并重跑守卫。

## Open Questions

- 宿主未来若支持非 top-level 归档，是否把 `child_session_archive` 升为 `tool` 并允许子会话单独动作：留待能力出现后另立 change，本 change 只声明当前口径。
- 历史治理报告中「子会话 ×N」聚合行是否做一次性审计修正：本 change 不回改（规则前向），如需修正走迭代审计面另立。
