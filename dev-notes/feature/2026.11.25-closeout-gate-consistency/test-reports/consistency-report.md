# 一致性核对报告 2026.11.25-closeout-gate-consistency

- 时间：2026-11-27 09:30:00
- 分支：feature/closeout-gate-consistency
- 代码指纹：afd3f0c9a1a58ad6ea364bfeeee5e1209afd94c244afdda743f92e05be15f478（前 8 位 afd3f0c9）
- 档位（profile）：delivery

## 方法

1. `openspec validate --all --json`：6 items / 6 passed / 0 failed（change 工件 ↔ 依赖闭环：proposal / design / tasks 齐全）。
2. 变更声明的行为 ↔ 代码 / 测试证据逐条对照：6 条 change 的每个「可观察判据」在 `skills/_shared/tests/` 有对应用例；本轮 merge 后 `pytest` 全量 724 passed，目标机四层证据全 pass（指纹 afd3f0c9）。
3. 判据正文引用均带 `<file>:<lines>` 或命令；无位置证据的结论显式标注。

## 逐条对照

| change | 声明的行为 | 代码证据 | 测试证据 |
|---|---|---|---|
| fix-norms-root-arg | 传错根 → 单条用法错误 rc=2；`norms` 命令改为 `.`；门号 12/13 唯一 | `skills/_shared/tests/check_norms.py`（前置断言）；`verify-standards.md:38-39` | `test_check_norms.py::test_wrong_root_rejected`；`test_norms_consistency` |
| unify-change-list-separator | 单一 `split_change_list`；非法分隔 fail-closed；两消费方同集 | `skills/_shared/dev_notes_layout.py:70-90`；两个引擎调用点 | `test_dev_notes_layout.py`（7 例）；`test_worktree_branch_changes.py::test_footer_split_same_across_consumers` |
| check-stance-declaration | 否定声明 + 声明面覆盖 → 阻断；合法豁免 → notes | `skills/_shared/worktree_merge_check.py`（`stance_declaration_conflict` + judge 分支） | `test_worktree_merge_check.py` 三态用例 |
| wire-triad-producer | 缺件 reasons 含起草方式；齐备不含 | `worktree_merge_check.py`（`TRIAD_REMEDY_HINT`） | `test_docs_triad_missing_includes_producer_hint`；`test_docs_triad_complete_has_no_producer_hint` |
| define-session-handoff | 会话前置两支 + 两会话口径；`blocked-host` 两来源 | `integration-standards.md:83-86`；`norms/core/reclaim-contract.md:59` | 文档检索断言；合并后快照与权威对拍（`check_core_snapshot`） |
| scope-iteration-gates | binding 只判当前迭代；checker `--iteration` 过滤 | `worktree_merge_check.py`（`iteration_binding(iteration=)`）；`check_lifecycle_object_list.py`（`--iteration`） | `test_iteration_binding_scoped_to_current_iteration`；`test_iter_json_files_iteration_filter` |

## 结论

可复核 CRITICAL 数：0

## Findings

### CRITICAL

- 无。

### WARNING

- 无。

### SUGGESTION

- 无（`machine_pinning` 2 条为 advisory，见验证报告门禁区；F-170 cli 瞬态已在验证报告偏差记账区记录）。
