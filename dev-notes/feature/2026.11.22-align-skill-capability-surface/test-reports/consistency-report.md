# change↔代码一致性核对报告

- 时间：2026-11-22 10:52
- 分支：feature/align-skill-capability-surface
- 档位（profile）：delivery
- 核对对象（本步重取）：`align-skill-capability-surface`（1 个 change）
- 代码指纹：`49d5ad4ce2151de3c0195ca605c2338286a6b5021c4296b6015e55dfbc4614cf`

## 结论

**可复核 CRITICAL 数：0**

核对方式：`openspec validate` 通过（skip_specs 合法）+ 逐项对照 change「What Changes」声明的 6 项改动与代码实际状态（下表）。未发现「已声明删除但代码仍在」「已声明行为变化但未落地」类可复核 CRITICAL。

## 声明 → 代码核对

| # | change 声明 | 代码证据 | 判定 |
|---|---|---|---|
| 1 | F-106 计数与示例校正 | `docs/reference/mode-matrix.md:5` = 28；`norms/AGENTS-skill.md:22` 动作段 = `provision`；`check_norms.py` 含 `check_skill_count_consistency` | 一致 |
| 2 | F-124 路径基准统一 | `skill-input-contract.md` §三 只有 `skills/...` 正例与 `../` 反例（无 `../` 作为合法示例） | 一致 |
| 3 | F-126 规则上移 | `AGENTS-skill.md` §三 含六列 + 三项闭集 + 两形态 + 解析段判据；契约文件无「表形态（六列，固定顺序）」规则节 | 一致 |
| 4 | F-127 I6d | `check_skill_contracts.py` 含 `input_note_issues()` 并在 `chapter_issues()` 中调用；28 份 `SKILL.md` 全绿 | 一致 |
| 5 | F-122 复述降指针 | `and-article-validate/SKILL.md:64` 无「改稿终审在人」，含 §3.5 指针 + 新增「引用基准」声明（`check_verification_pipeline` ⑤ 通过） | 一致 |
| 6 | 既有旧名收口 | `skill-map.md` 审计门行 = 「（机器读面 + 人读面，双文件实现）」 | 一致 |

## finding 分组

### CRITICAL

- 无。

### WARNING

- W-1（无位置证据）：首轮 unit 执行暴露 `check_verification_pipeline` ⑤ 红（`and-article-validate/SKILL.md` 引用 norms 未声明引用基准）。**已在验证闭环内修复并复跑**（commit `43bf8875`，二轮 unit 双单位 pass）。判定：不阻断，记账。

### SUGGESTION

- S-1：`check_verification_pipeline.py` 未被纳入本轮「三守卫」清单，导致本机自检漏项（由目标机 unit 才暴露）。后续可将「四守卫」写进同轮复核口径。
- S-2：首轮失效证据（指纹 `c427aa8`）随回传入库，仅作历史留痕；门禁只认 `latest/`，不影响判定。

## 判定档位说明

本报告按 `delivery` 档：带 `<file>:<lines>` 证据的 CRITICAL 才停下，其余 finding 记账继续。本轮 0 条该类 CRITICAL，故继续闭环。

**最后更新**：2026-11-22
