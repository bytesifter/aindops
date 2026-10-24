# unit 测试证据 add-architecture-docs / andops

- 时间：2026-10-24 20:14:50（完成 2026-10-24 20:15:17）
- 层：unit
- 应用：andops
- 分支：feature/add-architecture-docs
- 档位（profile）：delivery
- 代码指纹：92ea332a3d89
- 标准版本：2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 128 |
| 通过 | 128 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | — |
| 结论 | pass |
| 原因 | - |

## 用例数变化

- 相对上一轮（extract-verification-pipeline-contract，101）：+27

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `test_check_base_definition.py::test_base_definition_invariants` | 通过 | - |
| `test_check_norms.py::test_norms_consistency` | 通过 | - |
| `test_check_skill_contracts.py::test_clean` | 通过 | - |
| `test_check_skill_contracts.py::test_missing_chapter_flagged` | 通过 | - |
| `test_check_skill_contracts.py::test_frontmatter_superset_flagged` | 通过 | - |
| `test_check_skill_contracts.py::test_frontmatter_distribute_allowed` | 通过 | - |
| `test_check_skill_contracts.py::test_placeholder_self_declared_exempt` | 通过 | - |
| `test_check_skill_contracts.py::test_old_name_hit` | 通过 | - |
| `test_check_skill_contracts.py::test_allow_exempts` | 通过 | - |
| `test_check_skill_contracts.py::test_non_pointer_spec` | 通过 | - |
| `test_check_skill_contracts.py::test_five_surface_mismatch` | 通过 | - |
| `test_check_skill_contracts.py::test_placeholder_skipped` | 通过 | - |
| `test_check_skill_contracts.py::test_modality_md_hit` | 通过 | - |
| `test_check_skill_contracts.py::test_modality_md_code_span_and_fence_exempt` | 通过 | - |
| `test_check_skill_contracts.py::test_modality_py_hit_and_tests_exempt` | 通过 | - |
| `test_check_skill_contracts.py::test_alignment_missing_reported` | 通过 | - |
| `test_check_skill_contracts.py::test_alignment_equal_passes` | 通过 | - |
| `test_check_skill_contracts.py::test_alignment_mismatch_reported` | 通过 | - |
| `test_check_skill_contracts.py::test_pointer_spec_without_line_passes` | 通过 | - |
| `test_check_skill_contracts.py::test_placeholder_spec_skipped` | 通过 | - |
| `test_check_skill_residue.py::test_clean_repo_passes` | 通过 | - |
| `test_check_skill_residue.py::test_hollow_skill_detected` | 通过 | - |
| `test_check_skill_residue.py::test_hollow_in_dot_opencode_detected` | 通过 | - |
| `test_check_skill_residue.py::test_shared_and_real_skill_not_flagged` | 通过 | - |
| `test_check_skill_residue.py::test_dangling_spec_detected` | 通过 | - |
| `test_check_skill_residue.py::test_non_and_spec_exempt` | 通过 | - |
| `test_check_skill_residue.py::test_clean_fixture_all_green` | 通过 | - |
| `test_check_skill_residue.py::test_root_defaults_to_repo` | 通过 | - |
| `test_check_skill_self_ref.py::test_real_repo_passes` | 通过 | - |
| `test_check_skill_self_ref.py::test_derived_path_not_flagged` | 通过 | - |
| `test_check_skill_self_ref.py::test_hardcoded_self_path_detected` | 通过 | - |
| `test_check_skill_self_ref.py::test_hardcoded_dot_opencode_form_detected` | 通过 | - |
| `test_check_skill_self_ref.py::test_hardcoded_cross_skill_detected` | 通过 | - |
| `test_check_skill_self_ref.py::test_non_test_script_exempt` | 通过 | - |
| `test_check_skill_self_ref.py::test_shared_tests_exempt` | 通过 | - |
| `test_check_skill_self_ref.py::test_non_test_suffix_exempt` | 通过 | - |
| `test_check_skill_self_ref.py::test_root_defaults_to_repo` | 通过 | - |
| `test_check_verification_pipeline.py::test_contract_structure` | 通过 | - |
| `test_check_verification_pipeline.py::test_qualify_cites_contract` | 通过 | - |
| `test_check_verification_pipeline.py::test_qualify_no_build_before_unit` | 通过 | - |
| `test_check_verification_pipeline.py::test_admit_cites_contract` | 通过 | - |
| `test_check_verification_pipeline.py::test_admit_no_old_order` | 通过 | - |
| `test_check_verification_pipeline.py::test_admit_profile_renamed` | 通过 | - |
| `test_check_verification_pipeline.py::test_deploy_layers_covered` | 通过 | - |
| `test_check_verification_pipeline.py::test_deploy_order_clause_removed` | 通过 | - |
| `test_check_verification_pipeline.py::test_norm_refs_resolve_and_declared` | 通过 | - |
| `test_check_verification_pipeline.py::test_checker_exit_zero` | 通过 | - |
| `test_integration_report_template.py::test_template_exists` | 通过 | - |
| `test_integration_report_template.py::test_t1_skeleton_third_state` | 通过 | - |
| `test_integration_report_template.py::test_write_timing_declared` | 通过 | - |
| `test_integration_report_template.py::test_t2_append_only` | 通过 | - |
| `test_integration_report_template.py::test_skeleton_commit_row` | 通过 | - |
| `test_local_copy_sync.py::test_walk_consistent_with_checker` | 通过 | - |
| `test_local_copy_sync.py::test_mirror_creates_then_idempotent` | 通过 | - |
| `test_local_copy_sync.py::test_mirror_removes_only_dst` | 通过 | - |
| `test_local_copy_sync.py::test_missing_source_rejected` | 通过 | - |
| `test_readiness_m0.py::test_m0_pass_when_entry_env_ready` | 通过 | - |
| `test_readiness_m0.py::test_m0_fail_when_entry_env_not_ready` | 通过 | - |
| `test_readiness_m0.py::test_m0_skip_when_entry_no_json_position_state` | 通过 | - |
| `test_readiness_m0.py::test_position_state_does_not_leak_to_impl_face` | 通过 | - |
| `test_worktree_branch_changes.py::test_untracked_change_hit_in_detached_worktree` | 通过 | - |
| `test_worktree_branch_changes.py::test_archive_excluded` | 通过 | - |
| `test_worktree_branch_changes.py::test_dir_without_openspec_yaml_not_hit` | 通过 | - |
| `test_worktree_branch_changes.py::test_clean_tracked_change_not_counted` | 通过 | - |
| `test_worktree_branch_changes.py::test_diff_changes_parses_and_excludes_archive` | 通过 | - |
| `test_worktree_branch_changes.py::test_collect_non_feature_no_diff_is_undecidable` | 通过 | - |
| `test_worktree_branch_changes.py::test_collect_unknown_status_is_undecidable` | 通过 | - |
| `test_worktree_branch_changes.py::test_named_change` | 通过 | - |
| `test_worktree_branch_changes.py::test_verdict_empty_is_undecidable` | 通过 | - |
| `test_worktree_branch_changes.py::test_verdict_zero_total_is_undecidable` | 通过 | - |
| `test_worktree_branch_changes.py::test_verdict_incomplete_and_complete` | 通过 | - |
| `test_worktree_branch_changes.py::test_collect_merges_sources` | 通过 | - |
| `test_worktree_classify.py::test_pending_merge_has_empty_reasons` | 通过 | - |
| `test_worktree_classify.py::test_pending_merge_branch_without_sandbox_has_empty_reasons` | 通过 | - |
| `test_worktree_classify.py::test_orphan_branch_pending_merge_has_empty_reasons` | 通过 | - |
| `test_worktree_classify.py::test_in_progress_branch_not_pending_merge` | 通过 | - |
| `test_worktree_classify.py::test_non_pending_objects_have_reasons_field` | 通过 | - |
| `test_worktree_classify.py::test_detached_current_session_marked` | 通过 | - |
| `test_worktree_classify.py::test_detached_other_session_not_marked` | 通过 | - |
| `test_worktree_classify.py::test_dirty_master_owner_despite_in_progress_change` | 通过 | - |
| `test_worktree_classify.py::test_dirty_master_owner_without_any_change` | 通过 | - |
| `test_worktree_classify.py::test_clean_master_no_owner` | 通过 | - |
| `test_worktree_classify.py::test_multi_change_branch_with_in_progress_not_pending_merge` | 通过 | - |
| `test_worktree_classify.py::test_multi_change_branch_all_complete_pending_merge` | 通过 | - |
| `test_worktree_classify.py::test_merged_in_progress_idle_session_recycles` | 通过 | - |
| `test_worktree_classify.py::test_merged_in_progress_active_session_keeps` | 通过 | - |
| `test_worktree_classify.py::test_orphan_record_empty_non_session_purges` | 通过 | - |
| `test_worktree_classify.py::test_orphan_record_active_session_keeps` | 通过 | - |
| `test_worktree_classify.py::test_orphan_record_nonempty_keeps` | 通过 | - |
| `test_worktree_classify.py::test_orphan_record_missing_dir_purges` | 通过 | - |
| `test_worktree_inventory.py::test_branch_touched_changes_parses_and_excludes_archive` | 通过 | - |
| `test_worktree_inventory.py::test_branch_touched_changes_empty_on_git_failure` | 通过 | - |
| `test_worktree_inventory.py::test_correlation_multi_change_branch` | 通过 | - |
| `test_worktree_inventory.py::test_correlation_name_match_wins` | 通过 | - |
| `test_worktree_inventory.py::test_orphan_records_detects_records_without_git_worktree` | 通过 | - |
| `test_worktree_inventory.py::test_orphan_records_empty_when_all_covered` | 通过 | - |
| `test_worktree_inventory.py::test_build_inventory_empty_project_skips_opencode_side` | 通过 | - |
| `test_worktree_inventory.py::test_is_full_project_id` | 通过 | - |
| `test_worktree_inventory.py::test_resolve_project_id_matches_canonical` | 通过 | - |
| `test_worktree_inventory.py::test_resolve_project_id_not_found` | 通过 | - |
| `test_worktree_merge_check.py::test_all_declared_layers_pass` | 通过 | - |
| `test_worktree_merge_check.py::test_declared_layer_missing_evidence_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_evidence_with_fail_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_not_executed_evidence_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_stale_fingerprint_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_invalid_skips_marks_fail` | 通过 | - |
| `test_worktree_merge_check.py::test_any_app_fail_blocks_layer` | 通过 | - |
| `test_worktree_merge_check.py::test_malformed_summary_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_undeclared_layer_missing_evidence_allowed` | 通过 | - |
| `test_worktree_merge_check.py::test_missing_plan_blocks_all_layers` | 通过 | - |
| `test_worktree_merge_check.py::test_plan_text_scoped_to_feature` | 通过 | - |
| `test_worktree_merge_check.py::test_missing_expected_fingerprint_blocks` | 通过 | - |
| `test_worktree_merge_check.py::test_no_code_tasks_tier1_skips_g3` | 通过 | - |
| `test_worktree_merge_check.py::test_code_fingerprint_ignores_evidence_dir` | 通过 | - |
| `test_worktree_merge_check.py::test_code_fingerprint_no_repo_returns_none` | 通过 | - |
| `test_worktree_merge_check.py::test_has_code_tasks_detects_checked_and_unchecked` | 通过 | - |
| `test_worktree_merge_check.py::test_incomplete_tasks_reported_not_blocking` | 通过 | - |
| `test_worktree_merge_check.py::test_all_tasks_done_pass` | 通过 | - |
| `test_worktree_merge_check.py::test_task_completeness_missing_file` | 通过 | - |
| `test_worktree_merge_check.py::test_completeness_verdict_missing_tasks_undecidable` | 通过 | - |
| `test_worktree_merge_check.py::test_completeness_verdict_incomplete` | 通过 | - |
| `test_worktree_merge_check.py::test_completeness_verdict_complete` | 通过 | - |
| `test_worktree_ops_gate.py::test_master_rejected` | 通过 | - |
| `test_worktree_ops_gate.py::test_feature_allowed` | 通过 | - |
| `test_worktree_ops_gate.py::test_detached_allowed` | 通过 | - |
| `test_worktree_ops_gate.py::test_non_git_rejected` | 通过 | - |
| `test_worktree_ops_gate.py::test_result_fields` | 通过 | - |
| `test_worktree_ops_gate.py::test_cli_rejects_non_git_dir` | 通过 | - |

## 附加检查表（计划§三通过标准）

| 检查 | 结果 |
|------|------|
| 10 项确定性检查（源码路径 `skills/_shared/tests/check_*.py`） | 全部 exit=0（0 违规） |
| 六文件互引路径 + `§` 锚脚本核验 | 0 断链 |
| `openspec validate add-architecture-docs --strict` | valid |
| 本地镜像同步（`local_copy_sync.py`） | 不适用（本轮 diff 未命中 `skills/`） |
| 环境层 | 不适用（`.opencode/andops.yaml` 声明 `env: "skip"`） |

## 关键风险

- 本轮为纯文档变更；128 个回归用例全绿表明规范与 skill 契约的机器可判定地板未被破坏。
- 运行期副本（`.opencode/skills/`）与源码的检查器调用路径差异曾造成 3 项假阳性——已按标准从源码路径重跑排除（见附加检查表）。
