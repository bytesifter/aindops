# change ↔ 代码一致性核对报告

- 迭代：2026.11.25-evidence-reclaim-chain
- 分支：feature/evidence-reclaim-chain
- 取数时刻：2026-11-26 22:1x（HEAD `cb1d005b`）
- 取数口径：`skills/_shared/worktree_branch_changes.py --dir .`（命名 ∪ diff ∪ 工作树未提交；任务三态由 `worktree_merge_check.py --completeness-only`）
- 核对结论：**0 条带 `<file>:<lines>` 证据的 CRITICAL**；不阻断准出。

## 逐 change 对照

| change | 任务态 | 实现落点（本树） | 一致性 |
|---|---|---|---|
| exclude-deploy-baseline-from-residue | complete 4/4 | `norms/flow/governance-standards.md`（执行入口排除条）、`skills/_shared/templates/governance-report.md`（残区脚注）、`norms/flow/discard-standards.md`（候选面指针） | 自洽 |
| clarify-ignored-exemption-coverage | complete 6/6 | `.gitignore`（三条缓存目录）、`norms/core/safety-redlines.md`（判据① 两档探针）、快照 `skills/_shared/references/safety-redlines.md` | 自洽 |
| audit-workspace-strays | complete 8/8 | `skills/_shared/tests/check_stray_files.py`（新增）、`norms/flow/governance-standards.md`（游离物本地侧）、`skills/and-feature-qualify/references/verify-standards.md`（白名单提交）、`skills/_shared/templates/governance-report.md` | 自洽（收口套件调用点未接，已记 follow-up） |
| retry-empty-worktree-dir | complete 8/8 | `norms/core/reclaim-contract.md`（`blocked-shell` 子因）、`norms/core/safety-redlines.md`（终态处置序列）、`skills/_shared/worktree_shell_clean.py`（新增）、`norms/flow/discard-standards.md`（调用面） | 自洽 |
| anchor-discard-result | complete 10/10 | `norms/core/report-contract.md`（结果节非空前置）、`skills/_shared/tests/check_report_schema.py`（非空断言）、两处 flow 调用点 | 自洽 |
| trace-garbled-evidence-path | complete 7/7 | `norms/core/evidence-contract.md`（EV_ROOT 三判据）、`deploy/deploy.sh`（`_assert_ev_root` / `_assert_ev_latest` + test 动词回查）、`deploy/tests/entry-contract.test.sh`（组 19）、`deploy/README.md` | 自洽 |
| extend-once-domain-reclaim | **incomplete 7/9** | `deploy/deploy.sh`（`_prune_tmp` / `--scope`）、`norms/flow/AGENTS-deploy.md` §3.2、`norms/agents-defaults.yaml`（`tmp_reclaim_age_days`）、契约测试组 20 | 实现自洽；5.2（101 `--yes`）未执行——**待机主授权** |
| recycle-pod-health-aware | **incomplete 9/11** | `deploy/deploy.sh`（JSON 分类 + `--reclaim-stale` + `say`）、`norms/flow/AGENTS-deploy.md` §3.2、`norms/agents-defaults.yaml`（`reclaim_stale_grace_seconds`）、契约测试组 21 | 实现自洽；4.1/4.2/5.1 未执行（无法按需构造 stale Running 样本），4.3 真机已验——**待人判** |

## 记账（非 CRITICAL）

1. `extend-once-domain-reclaim` 5.2：目标机 `prune --scope tmp --yes` 未执行（不可逆，待授权）；dry-run 已执行（12 项）。
2. `recycle-pod-health-aware` 4.1/4.2/5.1：目标机无法按需构造「超 deadline 仍 Running」样本（kubelet 按 deadline 终止容器）；stale 放行分支由离线假 kubectl 用例覆盖；真机已验健康 pod 双模式拒收。
3. `audit-workspace-strays` 4.1：全仓无「收口套件」脚本，检查守卫调用点待接（脚本可手工调用）。

## 结论

无「实现缺失 / 空头设计 / 越界」类 CRITICAL；两条 incomplete 均为**真机执行**缺口（非代码与 tasks 不一致），交人判是否放行。
