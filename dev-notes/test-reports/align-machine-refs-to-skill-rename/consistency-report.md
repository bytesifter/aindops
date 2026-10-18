# change↔代码一致性核对报告 —— align-machine-refs-to-skill-rename

> **档位（profile）**：`delivery`
> **核对方式**：openspec 自带 change 一致性核对能力（`openspec-verify-change`），**只读**
> **结论**：**可复核 CRITICAL 数：0**
> 用途：** [禁止] 作为 `and-feature-admit` 合并门禁（G3）输入** —— G3 只消费 unit / integration / e2e 三份分层报告。

## 三维摘要

| 维度 | 结果 |
|------|------|
| Completeness | 8/8 tasks；specs 由 `skip_specs: true` 跳过 → spec 类检查 **不适用** |
| Correctness | 不适用（无 ADDED / MODIFIED requirement） |
| Coherence | design D1（自推导）/ D2（守卫射程）有落点；无矛盾 |

## findings

### CRITICAL

无。

### WARNING

无。

### SUGGESTION

无。

## 判定依据（证明非空跑）

- 任务完整性：`openspec status` → 4/4 artifacts（specs skipped）；`apply` → `state=all_done`、`8/8`。
- design D1（测试路径改为自推导）：`skills/and-machine-manage/tests/registry-ui-surface.test.sh:17` —— `SKILL="$(cd "${HERE}/.." && pwd)"`（同类改动覆盖 6 个测试）。
- design D2（守卫落点与射程）：`skills/_shared/tests/check_skill_self_ref.py`（存在；射程 `skills/and-*/tests/*.test.sh`；含负向单测 9 例）。
- 代码形态一致性：该守卫沿用 master 既有 `check_skill_residue.py` 的**自推导根路径**与"0 命中退出 0 / 否则 1"体例。

## 说明

- 本 change 设 `skip_specs: true`（纯引用收敛，不改变能力 requirement）→ spec 依赖检查记「不适用」，**不计入**跳过数。
- 核对对象为本轮前置门禁**口径重取**的携带 change 列表，由宿主逐个喂入。

**最后更新**：2026-10-18 ｜ **版本**：1.0
