# change↔代码一致性核对报告：declare-priority-rules

- 核对能力：openspec verify（`openspec-verify-change` 流程，只读）
- change 列表（本步重取，口径 = `_shared/worktree_branch_changes.py`）：`declare-priority-rules`（complete 10/10）
- 档位（profile）：`delivery`
- **可复核 CRITICAL 数：0**

## Verification Report: declare-priority-rules

### Summary

| 维度 | 状态 |
|------|------|
| Completeness | 10/10 tasks；specs：Not applicable（`.openspec.yaml` 声明 `skip_specs: true`，无 delta specs） |
| Correctness | Not applicable（无 ADDED / MODIFIED requirements——specs 被显式跳过） |
| Coherence | Design Adherence：遵循（D1–D9 逐项核对，见下）；Code Pattern Consistency：通过（`check_norms.py` errors=0 / `check_skill_contracts.py` 0 命中） |

### 设计决策遵循核对（Design Adherence）

| 决策 | 实现证据 | 判定 |
|------|----------|------|
| D1 落点四处 | `norms/AGENTS-priority.md`（新建）；`norms/agents-defaults.yaml` `priority:` 段；`AGENTS.md` §二触发行 ×1；`dev-notes/issues.md` 指针 ×1（均实测存在） | 遵循 |
| D2 权重 30/25/20/15/10 | defaults `priority.weights` 实测和 = 100；正文无权重字面量（键引用 `priority.weights.*`） | 遵循 |
| D3 标签闭集 + 证据锚 | 正文 §四 五张标签表，每档带证据锚；纪律三条在 §七 | 遵循 |
| D4 成本 = 介入点 + 轮次 | 正文 §4.5 按介入点分档；§八 弃用清单（行数 / 人天 / 业务价值直定档） | 遵循 |
| D5 两条保底 | defaults `priority.floors` = 65 / 60；正文 §五 键引用 | 遵循 |
| D6 分带只读 + 取前 N | defaults `priority.bands` = 68 / 50、`pick_n.issues` = 3；正文 §六 | 遵循 |
| D7 行内记法 | 正文 §七（`总分 [D1..D5]` 记法与四条纪律） | 遵循 |
| D8 两入口 + 后续接线 | 根 `AGENTS.md` 触发行 + 台账指针已落；skill 指针与 checker 断言按设计留下游 change | 遵循 |
| D9 校准表 | change `design.md` §D9 共 29 行，脚本复算 29/29 一致 | 遵循 |

### Issues by Priority

- **CRITICAL**：无。
- **WARNING**：无。
- **SUGGESTION**：1 条——正文 §五 出现「满分 100」字面量（0–100 分制的结构性常数，非可迭代默认值；权重和 = 100 的纪律在 defaults 段注释中维护）。无位置证据之外的说明：位置 `norms/AGENTS-priority.md:90`。**记账继续**（不构成停下条件；如后续希望连该常数也外置，归 `wire-priority-contract-consumers` 一并处理）。

### Final Assessment

No critical issues found in the checks that ran. Spec Coverage / Requirement Implementation Mapping / Scenario Coverage not applicable（change 显式 `skip_specs: true`，无 delta specs）。1 suggestion（记账）。
