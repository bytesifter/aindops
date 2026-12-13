# 准入准出评估器

## 1. 定位与读者

- **本文**：`aind-feature-assess` 的**技术方案投影**——输入、输出、判据、与流程的边界。
- **读者**：qualify / admit 作者、评审者。
- **环位置**：实现环内部；判定器只服务实现环的准出 / 准入，不构成独立环。
- **不覆盖**：判据正文见 [`../../skills/_shared/references/gate-rubric.md`](../../../skills/_shared/references/gate-rubric.md)；skill 行为见 [`../../skills/aind-feature-assess/SKILL.md`](../../../skills/aind-feature-assess/SKILL.md)。

## 决策摘要

- **评估器与流程分离**：`assess` 只读出结论（`findings` + `recommended_disposition`），放行 / 阻断归流程 —— 判定与放行混在一处会让准出与准入各判一遍；被否替代：把 `allowed` 放进评估器（会让能力持有 gate 权限，§5）。
- **单一 rubric 单点**：qualify 与 admit 共用同一 rubric 与 findings 结构 —— 机械面已在 `worktree_merge_check.py`、语义面不应重复；被否替代：两边各自维护判据（先例即漂移，§2）。
- **不承担动作**：评估器 [禁止] 写主干 / 合并 / 归档 / 阻断 —— 能力无 `gate` 档；被否替代：评估器顺带收口（越权且不可复核，§5）。
- **消费面口径单源**：`content_face` / `waiver` / `profile` 以 `gate-rubric.md` 为唯一权威 —— 三者在 gate 与 assess 两侧都会被读，维护两份必然分叉（§5）。

上游锚：`../../architecture/system-model.md` §3「五个活动环」（评估器在实现环内、不构成独立环）、§4「环间接口」。

## 2. 为什么提取

- qualify 与 admit 原先各自做一遍 gate 语义判定，容易漂移；
- 机械面已在 `worktree_merge_check.py`，语义面重复；
- 提取为能力后，单一 rubric、单一 findings 结构、两边共用。

## 3. 输入 / 输出

```text
输入：dir / ref / base / iteration / profile / semantic findings
输出：findings[] + recommended_disposition（allow / block / needs_human）
```

- 不含 `allowed`；不含 gate 动作。
- 机械 findings 由引擎字段映射；语义 findings 由 AI 按 rubric 产出。

## 4. 调用时序

```text
qualify：取证 + 内容面审计后，推送前 -> assess -> 流程决定是否推送
admit：合并前 -> assess -> 流程决定是否合并
```

## 5. 判定与放行分离

- 评估器 = `assess`（能力，只读出结论）。
- 流程 = `gate`（放行 / 阻断，记录 allowed）。
- [禁止] 评估器写主干、合并、归档、阻断流程。
- **消费面**：`content_face`（内容面审计是否已跑且结论足够；`code` 面暂记「不适用（无 audit 面）」）、`waiver`（计划表态只豁免**证据义务**，**不**充当 T2 集成覆盖）、`profile`（只改覆盖层数，不改判据口径）。三者口径唯一权威 = `norms/core/gate-rubric.md`。

## 6. 边界

- 不替代引擎；只映射引擎字段。
- 不替代审计；只消费审计报告。
- 不另造报告；findings 作为流程报告片段。

**最后更新**：2026-12-09
**版本**：1.3.0
**相关文件**：[../../architecture/system-model.md](../../architecture/system-model.md)、[../../reference/loops.md](../../reference/loops.md)
