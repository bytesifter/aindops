# unit 测试证据 fill-design-doc-gaps / andops

- 时间：2026-10-24 23:14:44 ~ 2026-10-24 23:15:51
- 层：unit
- 应用：andops（cli node --test + 守卫套件 pytest，junit 派生）
- 分支：feature/fill-design-doc-gaps
- 档位（profile）：delivery
- 代码指纹：b7b1d3be12f8
- 标准版本：verify-standards.md v2.0

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 228 |
| 通过 | 228 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | — |
| 结论 | pass |
| 原因 | — |

## 用例数变化

- 相对上一轮：本轮为准出重跑（add-architecture-docs 轮 unit/andops 为 128，本轮并入 cli 单测 100 合计派生）

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| 规范化：BOM / CRLF / 尾随空白 / 尾部空行等价同哈希 | 通过 | andops cli（node --test） |
| legacy 判定：标题 / 仓库路径可变，额外正文或缺失正文不通过 | 通过 | andops cli（node --test） |
| render 模板无占位符且含标记 | 通过 | andops cli（node --test） |
| 分类：不存在时 create | 通过 | andops cli（node --test） |
| 分类：内容等价时 noop | 通过 | andops cli（node --test） |
| 分类：标记 + 哈希匹配时 refresh | 通过 | andops cli（node --test） |
| 分类：标记 + 哈希不匹配时 blocked 且保留旧哈希 | 通过 | andops cli（node --test） |
| 分类：标记但无哈希时 refresh | 通过 | andops cli（node --test） |
| 分类：legacy 指针 refresh，自定义内容 blocked | 通过 | andops cli（node --test） |
| 分类：--force-agents 放行 blocked | 通过 | andops cli（node --test） |
| 分类：源仓库 skip 且哈希为 null | 通过 | andops cli（node --test） |
| update all 报错并提示 --all | 通过 | andops cli（node --test） |
| init 拒绝批量 / dry-run / json / force-agents 参数 | 通过 | andops cli（node --test） |
| --include-worktrees 无 --all 报错 | 通过 | andops cli（node --test） |
| --skip-worktrees 已退役并提示替代参数 | 通过 | andops cli（node --test） |
| list / forget 拒绝 --no-register | 通过 | andops cli（node --test） |
| 未知参数与未知命令报错 | 通过 | andops cli（node --test） |
| 合法组合可用 | 通过 | andops cli（node --test） |
| -- 之后的 token 作为位置参数 | 通过 | andops cli（node --test） |
| forget 需要至少一个路径 | 通过 | andops cli（node --test） |
| 值参数缺值报错 | 通过 | andops cli（node --test） |
| 布尔参数不接受 = 值 | 通过 | andops cli（node --test） |
| 多余 positional 报错 | 通过 | andops cli（node --test） |
| help / version / 无命令 | 通过 | andops cli（node --test） |
| -y 等价 --yes | 通过 | andops cli（node --test） |
| usage 文案：--include-worktrees 与 linked worktree 语义 | 通过 | andops cli（node --test） |
| init 成功部署并登记，空源时种下全局源 | 通过 | andops cli（node --test） |
| init 用 ANDOPS_REPO 种源；--no-register 不登记也不种源 | 通过 | andops cli（node --test） |
| init 不覆盖已有全局源，并警告分歧 | 通过 | andops cli（node --test） |
| init 遇已有 AGENTS 中断且不登记 | 通过 | andops cli（node --test） |
| init 对已安装项目提示并继续；--no-register 不登记 | 通过 | andops cli（node --test） |
| init 遇损坏登记表在部署前失败 | 通过 | andops cli（node --test） |
| update 未安装报错；已装未登记自动登记；已登记保留 registeredAt | 通过 | andops cli（node --test） |
| update --no-register 不写登记表 | 通过 | andops cli（node --test） |
| update --dry-run 零写入且不创建 ANDOPS_HOME；JSON 可解析 | 通过 | andops cli（node --test） |
| update --json 非 dry-run 缺 --yes 报错；有 --yes 输出单一 JSON | 通过 | andops cli（node --test） |
| blocked AGENTS：非 strict 0 / strict 1；其他面仍更新；--force-agents 放行 | 通过 | andops cli（node --test） |
| 源解析：--repo > ANDOPS_REPO > 全局源；--repo 重钉，env / dry-run / no-register 不重钉 | 通过 | andops cli（node --test） |
| 脏源阻止 update；--allow-dirty-source 放行；源仓库自身豁免 | 通过 | andops cli（node --test） |
| update --all：只遍历登记项；missing / not-installed / linked worktree 被清理；strict 不失败 | 通过 | andops cli（node --test） |
| update --all --include-worktrees 纳入 worktree 并保留登记项 | 通过 | andops cli（node --test） |
| init / update 在 linked worktree 内拒绝且零写入 | 通过 | andops cli（node --test） |
| update --all --dry-run 默认跳过 worktree：零写入并报告候选与原因 | 通过 | andops cli（node --test） |
| update --all worktree 迁移幂等：第二次不再产生候选 | 通过 | andops cli（node --test） |
| update --all --no-register 不清理失效项 | 通过 | andops cli（node --test） |
| update --all --dry-run 不清理，只报告候选 | 通过 | andops cli（node --test） |
| update --all --repo 一次性覆盖不回写；--no-register 不写登记表 | 通过 | andops cli（node --test） |
| update --all 空登记表退出 0，且不扫描目录 | 通过 | andops cli（node --test） |
| update --all 全局源无效且未覆盖时整批报错 | 通过 | andops cli（node --test） |
| 全局源失效且未覆盖时单项目报错 | 通过 | andops cli（node --test） |
| 清理写入失败时不开始 apply 并退出 1 | 通过 | andops cli（node --test） |
| ANDOPS_HOME 不可写时在部署前失败 | 通过 | andops cli（node --test） |
| update --all 单项 apply 失败隔离，其他项继续 | 通过 | andops cli（node --test） |
| update --all 全局源脏时全部 blocked；--allow-dirty-source 放行 | 通过 | andops cli（node --test） |
| list 报告 ok / missing / not-installed，JSON 可解析且零写入 | 通过 | andops cli（node --test） |
| list 读 v1 按 v1 语义展示且不迁移 | 通过 | andops cli（node --test） |
| forget 移除登记但不删项目；重新 update 自动登记；--no-register 不登记 | 通过 | andops cli（node --test） |
| 单项目 update 取消后零写入 | 通过 | andops cli（node --test） |
| update --all 取消后零写入 | 通过 | andops cli（node --test） |
| update --all 仅清理项时也请求确认 | 通过 | andops cli（node --test） |
| init 对脏源仅警告并继续 | 通过 | andops cli（node --test） |
| 目标项目脏仅警告，不阻止 update | 通过 | andops cli（node --test） |
| list 对无效全局源给出警告 | 通过 | andops cli（node --test） |
| update all 不是正式写法；init 拒绝批量参数 | 通过 | andops cli（node --test） |
| 门禁：init 空源且源为 linked worktree 时报错，不部署不登记 | 通过 | andops cli（node --test） |
| 门禁：init --repo worktree --no-register 允许安装 | 通过 | andops cli（node --test） |
| 门禁：update --repo worktree 跳过写源但继续更新 | 通过 | andops cli（node --test） |
| unreachable：卷不可达的登记项保留且 --strict 退出 1 | 通过 | andops cli（node --test） |
| 登记表缺失 = 空登记，不创建目录，版本为 null | 通过 | andops cli（node --test） |
| v2 合法空登记与条目；未知字段被忽略 | 通过 | andops cli（node --test） |
| 非法 JSON / 非法版本 / 非法条目报错 | 通过 | andops cli（node --test） |
| v1 归一化：source 取第一条有效且非 worktree 的 repoRoot | 通过 | andops cli（node --test） |
| v1 无有效源时 source 为 null | 通过 | andops cli（node --test） |
| upsert 新增并保留 registeredAt，刷新 lastUpdatedAt / cliVersion，写 v2 | 通过 | andops cli（node --test） |
| 全局源写入三态：none / seed / pin | 通过 | andops cli（node --test） |
| touch / updateExistingOnly 只更新已有项，并支持源意图 | 通过 | andops cli（node --test） |
| remove 支持多项单次写、未匹配路径且不删项目文件 | 通过 | andops cli（node --test） |
| remove 未匹配时不创建登记表 | 通过 | andops cli（node --test） |
| 重复项按 lastUpdatedAt 保留较新者并警告 | 通过 | andops cli（node --test） |
| 路径规范化：相对路径转绝对、大小写比较键 | 通过 | andops cli（node --test） |
| ANDOPS_HOME 覆盖登记位置 | 通过 | andops cli（node --test） |
| 并发 upsert 不丢项 | 通过 | andops cli（node --test） |
| stale lock 自动回收 | 通过 | andops cli（node --test） |
| 原子写失败不留下临时文件 | 通过 | andops cli（node --test） |
| preflight 创建目录并可写 | 通过 | andops cli（node --test） |
| findInstall 按规范化路径查找 | 通过 | andops cli（node --test） |
| 已安装判定：manifest / 旧 command / 旧 skill；其余不算 | 通过 | andops cli（node --test） |
| linked worktree 检测：commondir / 普通 repo / submodule-like / 解析失败 | 通过 | andops cli（node --test） |
| init 写入标记 / 哈希 / manifest；已有 AGENTS 严格中断 | 通过 | andops cli（node --test） |
| plan 只读：前后目录树与 manifest 不变 | 通过 | andops cli（node --test） |
| apply 刷新 AGENTS / 新哈希；第二次 update 不变 | 通过 | andops cli（node --test） |
| blocked AGENTS 保留旧哈希；--force-agents 放行 | 通过 | andops cli（node --test） |
| AGENTS blocked 但其他面可写 → partial，并保留 AGENTS | 通过 | andops cli（node --test） |
| plan 后用户改 AGENTS：apply 降级 blocked | 通过 | andops cli（node --test） |
| prune 清理退役 command / skill / _shared 文件，不碰命名空间外 | 通过 | andops cli（node --test） |
| 声明面 backfill 与机器面 gitkeep | 通过 | andops cli（node --test） |
| 源仓库 init：AGENTS 跳过，manifest 哈希为 null | 通过 | andops cli（node --test） |
| 存在路径判定为 present | 通过 | andops cli（node --test） |
| 卷可达但目录不存在判定为 missing | 通过 | andops cli（node --test） |
| 卷根不存在判定为 unreachable | 通过 | andops cli（node --test） |
| test_base_definition_invariants | 通过 | andops 守卫套件（pytest） |
| test_norms_consistency | 通过 | andops 守卫套件（pytest） |
| test_clean | 通过 | andops 守卫套件（pytest） |
| test_missing_chapter_flagged | 通过 | andops 守卫套件（pytest） |
| test_frontmatter_superset_flagged | 通过 | andops 守卫套件（pytest） |
| test_frontmatter_distribute_allowed | 通过 | andops 守卫套件（pytest） |
| test_placeholder_self_declared_exempt | 通过 | andops 守卫套件（pytest） |
| test_old_name_hit | 通过 | andops 守卫套件（pytest） |
| test_allow_exempts | 通过 | andops 守卫套件（pytest） |
| test_non_pointer_spec | 通过 | andops 守卫套件（pytest） |
| test_five_surface_mismatch | 通过 | andops 守卫套件（pytest） |
| test_placeholder_skipped | 通过 | andops 守卫套件（pytest） |
| test_modality_md_hit | 通过 | andops 守卫套件（pytest） |
| test_modality_md_code_span_and_fence_exempt | 通过 | andops 守卫套件（pytest） |
| test_modality_py_hit_and_tests_exempt | 通过 | andops 守卫套件（pytest） |
| test_alignment_missing_reported | 通过 | andops 守卫套件（pytest） |
| test_alignment_equal_passes | 通过 | andops 守卫套件（pytest） |
| test_alignment_mismatch_reported | 通过 | andops 守卫套件（pytest） |
| test_pointer_spec_without_line_passes | 通过 | andops 守卫套件（pytest） |
| test_placeholder_spec_skipped | 通过 | andops 守卫套件（pytest） |
| test_clean_repo_passes | 通过 | andops 守卫套件（pytest） |
| test_hollow_skill_detected | 通过 | andops 守卫套件（pytest） |
| test_hollow_in_dot_opencode_detected | 通过 | andops 守卫套件（pytest） |
| test_shared_and_real_skill_not_flagged | 通过 | andops 守卫套件（pytest） |
| test_dangling_spec_detected | 通过 | andops 守卫套件（pytest） |
| test_non_and_spec_exempt | 通过 | andops 守卫套件（pytest） |
| test_clean_fixture_all_green | 通过 | andops 守卫套件（pytest） |
| test_root_defaults_to_repo | 通过 | andops 守卫套件（pytest） |
| test_real_repo_passes | 通过 | andops 守卫套件（pytest） |
| test_derived_path_not_flagged | 通过 | andops 守卫套件（pytest） |
| test_hardcoded_self_path_detected | 通过 | andops 守卫套件（pytest） |
| test_hardcoded_dot_opencode_form_detected | 通过 | andops 守卫套件（pytest） |
| test_hardcoded_cross_skill_detected | 通过 | andops 守卫套件（pytest） |
| test_non_test_script_exempt | 通过 | andops 守卫套件（pytest） |
| test_shared_tests_exempt | 通过 | andops 守卫套件（pytest） |
| test_non_test_suffix_exempt | 通过 | andops 守卫套件（pytest） |
| test_root_defaults_to_repo | 通过 | andops 守卫套件（pytest） |
| test_contract_structure | 通过 | andops 守卫套件（pytest） |
| test_qualify_cites_contract | 通过 | andops 守卫套件（pytest） |
| test_qualify_no_build_before_unit | 通过 | andops 守卫套件（pytest） |
| test_admit_cites_contract | 通过 | andops 守卫套件（pytest） |
| test_admit_no_old_order | 通过 | andops 守卫套件（pytest） |
| test_admit_profile_renamed | 通过 | andops 守卫套件（pytest） |
| test_deploy_layers_covered | 通过 | andops 守卫套件（pytest） |
| test_deploy_order_clause_removed | 通过 | andops 守卫套件（pytest） |
| test_norm_refs_resolve_and_declared | 通过 | andops 守卫套件（pytest） |
| test_checker_exit_zero | 通过 | andops 守卫套件（pytest） |
| test_template_exists | 通过 | andops 守卫套件（pytest） |
| test_t1_skeleton_third_state | 通过 | andops 守卫套件（pytest） |
| test_write_timing_declared | 通过 | andops 守卫套件（pytest） |
| test_t2_append_only | 通过 | andops 守卫套件（pytest） |
| test_skeleton_commit_row | 通过 | andops 守卫套件（pytest） |
| test_walk_consistent_with_checker | 通过 | andops 守卫套件（pytest） |
| test_mirror_creates_then_idempotent | 通过 | andops 守卫套件（pytest） |
| test_mirror_removes_only_dst | 通过 | andops 守卫套件（pytest） |
| test_missing_source_rejected | 通过 | andops 守卫套件（pytest） |
| test_m0_pass_when_entry_env_ready | 通过 | andops 守卫套件（pytest） |
| test_m0_fail_when_entry_env_not_ready | 通过 | andops 守卫套件（pytest） |
| test_m0_skip_when_entry_no_json_position_state | 通过 | andops 守卫套件（pytest） |
| test_position_state_does_not_leak_to_impl_face | 通过 | andops 守卫套件（pytest） |
| test_untracked_change_hit_in_detached_worktree | 通过 | andops 守卫套件（pytest） |
| test_archive_excluded | 通过 | andops 守卫套件（pytest） |
| test_dir_without_openspec_yaml_not_hit | 通过 | andops 守卫套件（pytest） |
| test_clean_tracked_change_not_counted | 通过 | andops 守卫套件（pytest） |
| test_diff_changes_parses_and_excludes_archive | 通过 | andops 守卫套件（pytest） |
| test_collect_non_feature_no_diff_is_undecidable | 通过 | andops 守卫套件（pytest） |
| test_collect_unknown_status_is_undecidable | 通过 | andops 守卫套件（pytest） |
| test_named_change | 通过 | andops 守卫套件（pytest） |
| test_verdict_empty_is_undecidable | 通过 | andops 守卫套件（pytest） |
| test_verdict_zero_total_is_undecidable | 通过 | andops 守卫套件（pytest） |
| test_verdict_incomplete_and_complete | 通过 | andops 守卫套件（pytest） |
| test_collect_merges_sources | 通过 | andops 守卫套件（pytest） |
| test_pending_merge_has_empty_reasons | 通过 | andops 守卫套件（pytest） |
| test_pending_merge_branch_without_sandbox_has_empty_reasons | 通过 | andops 守卫套件（pytest） |
| test_orphan_branch_pending_merge_has_empty_reasons | 通过 | andops 守卫套件（pytest） |
| test_in_progress_branch_not_pending_merge | 通过 | andops 守卫套件（pytest） |
| test_non_pending_objects_have_reasons_field | 通过 | andops 守卫套件（pytest） |
| test_detached_current_session_marked | 通过 | andops 守卫套件（pytest） |
| test_detached_other_session_not_marked | 通过 | andops 守卫套件（pytest） |
| test_dirty_master_owner_despite_in_progress_change | 通过 | andops 守卫套件（pytest） |
| test_dirty_master_owner_without_any_change | 通过 | andops 守卫套件（pytest） |
| test_clean_master_no_owner | 通过 | andops 守卫套件（pytest） |
| test_multi_change_branch_with_in_progress_not_pending_merge | 通过 | andops 守卫套件（pytest） |
| test_multi_change_branch_all_complete_pending_merge | 通过 | andops 守卫套件（pytest） |
| test_merged_in_progress_idle_session_recycles | 通过 | andops 守卫套件（pytest） |
| test_merged_in_progress_active_session_keeps | 通过 | andops 守卫套件（pytest） |
| test_orphan_record_empty_non_session_purges | 通过 | andops 守卫套件（pytest） |
| test_orphan_record_active_session_keeps | 通过 | andops 守卫套件（pytest） |
| test_orphan_record_nonempty_keeps | 通过 | andops 守卫套件（pytest） |
| test_orphan_record_missing_dir_purges | 通过 | andops 守卫套件（pytest） |
| test_branch_touched_changes_parses_and_excludes_archive | 通过 | andops 守卫套件（pytest） |
| test_branch_touched_changes_empty_on_git_failure | 通过 | andops 守卫套件（pytest） |
| test_correlation_multi_change_branch | 通过 | andops 守卫套件（pytest） |
| test_correlation_name_match_wins | 通过 | andops 守卫套件（pytest） |
| test_orphan_records_detects_records_without_git_worktree | 通过 | andops 守卫套件（pytest） |
| test_orphan_records_empty_when_all_covered | 通过 | andops 守卫套件（pytest） |
| test_build_inventory_empty_project_skips_opencode_side | 通过 | andops 守卫套件（pytest） |
| test_is_full_project_id | 通过 | andops 守卫套件（pytest） |
| test_resolve_project_id_matches_canonical | 通过 | andops 守卫套件（pytest） |
| test_resolve_project_id_not_found | 通过 | andops 守卫套件（pytest） |
| test_all_declared_layers_pass | 通过 | andops 守卫套件（pytest） |
| test_declared_layer_missing_evidence_blocks | 通过 | andops 守卫套件（pytest） |
| test_evidence_with_fail_blocks | 通过 | andops 守卫套件（pytest） |
| test_not_executed_evidence_blocks | 通过 | andops 守卫套件（pytest） |
| test_stale_fingerprint_blocks | 通过 | andops 守卫套件（pytest） |
| test_invalid_skips_marks_fail | 通过 | andops 守卫套件（pytest） |
| test_any_app_fail_blocks_layer | 通过 | andops 守卫套件（pytest） |
| test_malformed_summary_blocks | 通过 | andops 守卫套件（pytest） |
| test_undeclared_layer_missing_evidence_allowed | 通过 | andops 守卫套件（pytest） |
| test_missing_plan_blocks_all_layers | 通过 | andops 守卫套件（pytest） |
| test_plan_text_scoped_to_feature | 通过 | andops 守卫套件（pytest） |
| test_missing_expected_fingerprint_blocks | 通过 | andops 守卫套件（pytest） |
| test_no_code_tasks_tier1_skips_g3 | 通过 | andops 守卫套件（pytest） |
| test_code_fingerprint_ignores_evidence_dir | 通过 | andops 守卫套件（pytest） |
| test_code_fingerprint_no_repo_returns_none | 通过 | andops 守卫套件（pytest） |
| test_has_code_tasks_detects_checked_and_unchecked | 通过 | andops 守卫套件（pytest） |
| test_incomplete_tasks_reported_not_blocking | 通过 | andops 守卫套件（pytest） |
| test_all_tasks_done_pass | 通过 | andops 守卫套件（pytest） |
| test_task_completeness_missing_file | 通过 | andops 守卫套件（pytest） |
| test_completeness_verdict_missing_tasks_undecidable | 通过 | andops 守卫套件（pytest） |
| test_completeness_verdict_incomplete | 通过 | andops 守卫套件（pytest） |
| test_completeness_verdict_complete | 通过 | andops 守卫套件（pytest） |
| test_master_rejected | 通过 | andops 守卫套件（pytest） |
| test_feature_allowed | 通过 | andops 守卫套件（pytest） |
| test_detached_allowed | 通过 | andops 守卫套件（pytest） |
| test_non_git_rejected | 通过 | andops 守卫套件（pytest） |
| test_result_fields | 通过 | andops 守卫套件（pytest） |
| test_cli_rejects_non_git_dir | 通过 | andops 守卫套件（pytest） |

## 关键风险

- 无（两套件全绿；env 声明 skip，环境层不在本证据范围）
