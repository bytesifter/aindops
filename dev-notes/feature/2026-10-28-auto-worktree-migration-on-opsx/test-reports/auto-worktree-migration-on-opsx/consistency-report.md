# change↔代码一致性核对报告：auto-worktree-migration-on-opsx

**档位（profile）**：delivery
**核对对象**：openspec-verify-change（openspec 自带核对能力，只读）
**核对时间**：2026-10-28
**结论字段**：**可复核 CRITICAL 数：0**

## Summary

| 维度 | 状态 |
|------|------|
| Completeness | 11/11 tasks；Spec Coverage Not applicable（skip_specs 声明） |
| Correctness | Not applicable（spec-dependent 检查，skip_specs；无 delta specs） |
| Coherence | Design Adherence 已核（6/6 决策遵循）；Code Pattern Consistency 已核（体例一致） |

## Findings

### CRITICAL

（无）

### WARNING

（无）

### SUGGESTION

（无）

## 判定依据

- Task Completion：`openspec instructions apply` 聚合 tasks/progress，11/11 done，无 unavailableTrackingFiles
- Spec Coverage / Requirement Implementation Mapping / Scenario Coverage：`.openspec.yaml` 声明 `skip_specs: true`，status 报 specs `skipped` → 按 verify 规则记 Not applicable，不计入 skipped-check 统计
- Design Adherence：design.md Decisions 1–6 逐条对照 `norms/AGENTS-openspec.md`（版本 2.15）修订文本——钩子表三处接线（propose/apply/update）、§六三行判定表（原地 / 迁入禁新建 / 不存在时 propose 新建+迁入、apply/update 中性拒绝）、幂等键与目录名主+分支名辅判定（含 detached HEAD 兜底）、分支兜底与产物落盘两条、动作细节全部落 §六而 §三仅指针；无矛盾
- Code Pattern Consistency：修订文本模态仅 [必须]/[禁止]/[推荐] 方括号、无 SHALL/MUST、引用为相对路径 + §锚、元数据无重复行；`skills/_shared/tests/check_norms.py` 退出码 0（9 项检查全过）
- 附注：apply 阶段已按修订后的迁移钩子自指执行（calm-lake 固化为 `feature/auto-worktree-migration-on-opsx` 分支，脱离 detached HEAD 后实施）

## 判定

零 finding（0 CRITICAL / 0 WARNING / 0 SUGGESTION）→ 按证据强度判定规则：**继续闭环，不停**。
本报告不作为 `and-feature-admit` 合并门禁（G3）输入。
