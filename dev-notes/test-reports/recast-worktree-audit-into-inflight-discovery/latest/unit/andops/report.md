# unit 层测试证据 recast-worktree-audit-into-inflight-discovery / andops

- 时间：2026-11-07T12:45:58+08:00
- 层：unit
- 被测单位：andops
- 分支：master（2026-11-07 用户裁决——master worktree 直接实施）
- 档位（profile）：delivery
- 代码指纹：`99d786a3`（采集于实施提交 `d52e9ac` + 工作台提交 `aeef5ac` 之后、证据提交之前；计划与试运行报告已落盘）
- 执行载体：shared-runner
- 标准版本：verify-standards.md（feature 侧随包标准，指纹时点 2026-11-07）

## 摘要

| 项 | 值 |
|----|----|
| 用例数 | 240 |
| 通过 | 240 |
| 失败 | 0 |
| 错误 | 0 |
| 跳过 | 0（无理由跳过 0） |
| 未执行 | 0 |
| 结论 | pass |

## 用例数变化

- 相对基线（本 change 实施前，230）：+10——全部来自新文件 `test_worktree_activity_fields.py`（载体感知活跃字段 + B 形态分支侧进度），既有 19 个测试文件零改动（`test_worktree_inventory.py` / `test_worktree_value_fields.py` 仅补新原语 stub 保持单元封闭性，用例数不变：10 / 12）。

## 本 change 新增用例（10，`test_worktree_activity_fields.py`）

| 用例 | 结果 | 覆盖点 |
|------|------|--------|
| `test_epoch_seconds_normalizes_ms_and_junk` | 通过 | 毫秒（≥1e11）折算秒 / 秒原样 / 垃圾与非正数 → None |
| `test_stale_days_floor_future_and_none` | 通过 | 向下取整 / 不足一天为 0 / 未来时间戳按 0 / None 存疑 |
| `test_ref_committerdate` | 通过 | %ct 解析 / git 失败 / 空输出（无提交）/ 空 ref → None |
| `test_site_last_activity_max_tie_and_none` | 通过 | max(会话, 分支) 取源标注 / 并列 session+branch / 双缺 None |
| `test_master_change_activity_states` | 通过 | master-registry / registered-uncommitted（新生 stale 0）/ 目录缺失与 git 失败存疑且不外呼 |
| `test_parse_tasks_md_counts` | 通过 | x/X + 任意间距算 done / 畸形与编号行不计 / 空文本全 0 |
| `test_branch_change_tasks_three_states` | 通过 | 有副本解析 / 分支缺文件（branch-file-missing）/ 读取失败存疑（[禁止] 臆断「无任务」）/ 无关联分支 None |
| `test_build_inventory_attaches_activity_fields` | 通过 | 装配三挂点各入位（site max 取源 / branch committerdate / changes_registry 活跃 + branch_tasks） |
| `test_build_inventory_registry_doubtful_when_dir_missing` | 通过 | change 目录缺失 → registry 行记 None 存疑，不外呼 git |
| `test_real_repo_activity_smoke` | 通过 | 真实仓库冒烟：提交后 stale 0；未提交登记 → registered-uncommitted 新生 |

## 明细：python（pytest，20 个测试文件全量）

| 测试文件 | 结果 | 备注 |
|----------|------|------|
| `test_check_base_definition.py` | 通过 | 1 用例 |
| `test_check_norms.py` | 通过 | 1 用例 |
| `test_check_norms_skill_checks.py` | 通过 | 13 用例 |
| `test_check_skill_contracts.py` | 通过 | 13 用例 |
| `test_check_skill_residue.py` | 通过 | 7 用例 |
| `test_check_skill_self_ref.py` | 通过 | 9 用例 |
| `test_check_verification_pipeline.py` | 通过 | 16 用例 |
| `test_integration_report_template.py` | 通过 | 5 用例 |
| `test_local_copy_sync.py` | 通过 | 4 用例 |
| `test_norms_resolver.py` | 通过 | 14 用例 |
| `test_readiness_m0.py` | 通过 | 4 用例 |
| `test_worktree_activity_fields.py` | 通过 | 10 用例（本 change 新增） |
| `test_worktree_archive_reconcile.py` | 通过 | 10 用例 |
| `test_worktree_branch_changes.py` | 通过 | 12 用例 |
| `test_worktree_classify.py` | 通过 | 18 用例 |
| `test_worktree_inventory.py` | 通过 | 10 用例（stub 补新原语，用例数不变） |
| `test_worktree_merge_check.py` | 通过 | 64 用例 |
| `test_worktree_mirror_check.py` | 通过 | 11 用例 |
| `test_worktree_ops_gate.py` | 通过 | 6 用例 |
| `test_worktree_value_fields.py` | 通过 | 12 用例（stub 补新原语，用例数不变） |

## 关键风险

- 无（既有键全部为可选键，tidy / gate 既有消费零回归由全量 240 锁定）
